from transformers import pipeline
import os
 
# ✅ Match the exact folder name saved in your notebook (cell 14)
MODEL_PATH = "./roberta_claim_classifier"
 
# Labels baked into the model during training (id2label in notebook cell 3)
LABEL_MAP = {
    0: "NOT_A_CLAIM",
    1: "DISPUTED_CLAIM",
    2: "FACTUAL_CLAIM"
}
 
 
def load_claim_classifier():
    """Load the fine-tuned RoBERTa classifier from disk."""
    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError(
            f"❌ Model not found at '{MODEL_PATH}'. "
        )
        
    # Initialize the pipeline
    # We pass the path for both 'model' and 'tokenizer' because they are saved together
    print(f"📦 Loading model from '{MODEL_PATH}'...")
    classifier = pipeline(
        "text-classification",
        model=MODEL_PATH,
        tokenizer=MODEL_PATH,
        device=-1  # -1 = CPU, 0 = GPU
    )
    print("✅ Model loaded!")
    return classifier
 
 
def classify_sentences(classifier, sentences: list[str]) -> list[dict]:
    """
    Classify a list of sentences coming from segmenter.py.
 
    Since id2label was saved into the model during training, the pipeline
    directly returns label names like 'DISPUTED_CLAIM' — no conversion needed.
 
    Returns a list of dicts with: text, label_id, label_name, score.
    """
    results = []
 
    for sentence in sentences:
        raw = classifier(sentence)[0]
        label_name = raw["label"]   # e.g. "DISPUTED_CLAIM" — already a name
        score = raw["score"]
 
        # Reverse lookup: name → id  (e.g. "DISPUTED_CLAIM" → 1)
        label_id = next((k for k, v in LABEL_MAP.items() if v == label_name), -1)
 
        results.append({
            "text":       sentence,
            "label_id":   label_id,        # 0, 1, or 2
            "label_name": label_name,      # NOT_A_CLAIM / DISPUTED_CLAIM / FACTUAL_CLAIM
            "score":      round(score, 4)  # confidence
        })
 
    return results
 
 
# --- Test: plug in sentences from segmenter.py ---
if __name__ == "__main__":
    from segmenter import get_video_sentences
 
    # Step 1: Get sentences from a YouTube video
    sentences = get_video_sentences("iMtXqTmfta0")
 
    # Step 2: Load model
    classifier = load_claim_classifier()
 
    # Step 3: Classify all sentences
    results = classify_sentences(classifier, sentences)
 
    # Step 4: Print first 5 results
    print("\n--- Classification Results ---")
    for r in results[:5]:
        print(f"Text  : {r['text']}")
        print(f"Label : [{r['label_id']}] {r['label_name']}  (confidence: {r['score']})")
        print("-" * 50)