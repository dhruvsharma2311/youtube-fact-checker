import os
import re
import json
import glob
import subprocess
import spacy
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api.formatters import TextFormatter

# --- Load spaCy model ---
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    from spacy.cli import download
    download("en_core_web_sm")
    nlp = spacy.load("en_core_web_sm")
 
CAPTION_DIR = "yt_captions"
 
 
def get_video_id(url_or_id: str) -> str:
    """Extract video ID from a URL or return the ID as-it-is."""
    if "watch?v=" in url_or_id:
        return url_or_id.split("watch?v=")[1][:11]
    if "youtu.be/" in url_or_id:
        return url_or_id.split("youtu.be/")[1][:11]
    elif "/shorts/" in url_or_id:                           # <-- ADDED THIS for yt shorts
        return url_or_id.split("/shorts/")[1][:11]          
    return url_or_id  # assume it's already a raw video ID
 
 
def get_video_sentences(url_or_id: str) -> list[str]:
    """
    Downloads transcript for a YouTube video using youtube_transcript_api.
    Falls back to yt-dlp if the API is unavailable.
    """
    video_id = get_video_id(url_or_id)
    
    full_text = ""
    print(f"📥 Downloading transcript for: {video_id}")
    # --- OPTION 1: Fast API Fetch ---
    try:
        print(f"⚡ Fetching transcript using youtube_transcript_api...")
        api = YouTubeTranscriptApi()
        transcript = api.fetch(video_id)
        
        formatter = TextFormatter()
        full_text = formatter.format_transcript(transcript)
        full_text = full_text.replace("\n", " ").strip()
        
        # --- OPTION 2: yt-dlp Fallback ---
    except Exception as api_err:
        print(f"⚠️ youtube_transcript_api unavailable ({api_err}). Falling back to yt-dlp...")
        url = f"https://www.youtube.com/watch?v={video_id}"
        os.makedirs(CAPTION_DIR, exist_ok=True)
    
        # Step 1: Download subtitles using yt-dlp
        subprocess.run([
            "yt-dlp",
            "--skip-download",       # don't download the video
            "--write-auto-subs",     # get auto-generated captions
            "--sub-lang", "en",
            "--sub-format", "json3",
            "-o", f"{CAPTION_DIR}/{video_id}.%(ext)s",
            url
        ], capture_output=True)
        # Step 2: Find the downloaded caption file
        caption_files = glob.glob(f"{CAPTION_DIR}/{video_id}*.json3")
        if not caption_files:
            print("❌ No captions found for this video.")
            return []
    
        # Step 3: Parse the json3 file into raw text
        with open(caption_files[0], "r", encoding="utf-8") as f:
            data = json.load(f)
    
        raw_lines = []
        for event in data.get("events", []):
            for seg in event.get("segs", []):
                text = seg.get("utf8", "").strip().replace("\n", " ")
                raw_lines.append(text)
        full_text = " ".join(raw_lines)
    
    # --- Shared Text Cleaning & Segmentation Logic ---
    # if full_text is empty that is "  " or "".
    if not full_text.strip():
        return []
    
    full_text = re.sub(r'\s+', ' ', full_text).strip()
 
# 1. First, try standard spaCy splitting (works great for manually uploaded captions with periods)
    doc = nlp(full_text)
    raw_sentences = [sent.text.strip() for sent in doc.sents]

    final_sentences = []
    
    # 2. Safety Net for Auto-Captions (The Sliding Window)
    MAX_WORDS = 125
    OVERLAP = 25

    for sent in raw_sentences:
        words = sent.split()
        
        # If spaCy found a normal-sized sentence, keep it
        if len(words) <= MAX_WORDS:
            if len(words) > 3:  # Still filter out tiny 2-word noises
                final_sentences.append(sent)
        else:
            # If spaCy failed and made a massive run-on sentence, chunk it manually
            for i in range(0, len(words), MAX_WORDS - OVERLAP):
                chunk = " ".join(words[i : i + MAX_WORDS])
                if len(chunk.split()) > 3:
                    final_sentences.append(chunk)

    print(f"✅ Success! Extracted {len(final_sentences)} segments.")
    return final_sentences
 
 
# --- Test ---
if __name__ == "__main__":
    test_input = "od-CBzWlVhY"  # replace with any YouTube ID or URL
 
    sentences = get_video_sentences(test_input)
 
    print("\n--- First 5 Sentences ---")
    for i, sent in enumerate(sentences[:5]):
        print(f"{i+1}: {sent}")