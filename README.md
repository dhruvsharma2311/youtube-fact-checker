# 🧠 YouTube Fact Checker (AI-Powered)

An end-to-end, production-grade **Agentic AI Fact-Checking System** that extracts video transcripts, filters sentences using a custom fine-tuned transformer classifier, and deploys a state-machine graph agent to research the live web and verify claims in real time.

* ⚡ **High-Speed Transcripts:** Extracts text via `youtube_transcript_api` with a seamless `yt-dlp` fallback.
* ✂️ **Sentence Segmentation:** Tokenizes and splits raw prose using **spaCy**.
* 🛡️ **Custom Triage:** Classifies sentences using a **fine-tuned RoBERTa claim-classifier** to isolate target assertions.
* 🤖 **Agentic Graph Verification:** Deploys a **LangGraph State Machine** coordinating an intelligent research loop.
* 🔍 **Live Evidence Retrieval:** Uses **Tavily Search API** to fetch real-time web references and context.
* 🚀 **Blazing-Fast Inference:** Powers reasoning using Llama 3.1 via the low-latency **Groq API**.
* 📊 **Comprehensive Output:** Generates beautiful **HTML / PDF report cards** downloadable through a slick interface.
* 🔌 **Modern Architecture:** Separated **FastAPI backend engine** + **Streamlit user dashboard**.

---

👉 Ideal for research, misinformation analysis, YouTube content analysis, and academic demos.

---
### 📹 Live Video Demo 
👉 **[Watch the Video] (https://drive.google.com/file/d/1U_4ix-Zd7uIKLbgD89uWkh6Ig2XY-cf4/view?usp=sharing)**

---

## ⚡ Performance & Optimization (Why this architecture?)
Built to solve the token-bloat and latency issues common in naive RAG pipelines:
* **70% Token Cost Reduction:** By deploying a local RoBERTa model to filter out conversational noise, the system only sends verifiable claims to the LangGraph agent, slashing Groq API token consumption.
* **84% Model Accuracy:** The custom-trained NLP triage classifier achieved a robust 84% F1-score, Precision, and Recall across 26,000+ test samples.
* **<500ms Ingestion Latency:** Implemented a dual-engine scraping mechanism and a sliding-window NLP chunking algorithm to process video transcripts in under half a second.

---

## 🚀 Key Features

### ✅ 1. Dual-Engine Transcript Extraction
* Primary retrieval uses `youtube_transcript_api` to grab raw text data directly in milliseconds.
* Automated fallback to `yt-dlp` auto-caption scraping ensures continuous pipeline execution if direct API streaming is restricted.

### ✅ 2. Sentence Segmentation

* Uses **spaCy** (`en_core_web_sm`) to split transcript into clean sentences

### ✅ 3. Claim Classification

Uses a **fine-tuned RoBERTa model** to classify sentences into:

* `FACTUAL_CLAIM`
* `DISPUTED_CLAIM`
* `NOT_A_CLAIM`

### ✅ 4. LangGraph State Machine Agent

* Replaced traditional sequential LLM prompting with a cyclical **LangGraph** workflow. The agent orchestrates a secure `START ──> Web Search (Tavily) ──> Logical Reasoning (Groq) ──> END` pipeline.

### ✅ 5. Live Evidence Synthesis

* Queries live search data via Tavily, cleans the raw page payloads, and delivers structured JSON output
json
{
  "verdict": "TRUE / FALSE / PARTIALLY TRUE / UNVERIFIABLE",
  "explanation": "Detailed synthesis based on retrieved search text.",
  "evidence": [
    {
      "source": "[https://example-source-url.com](https://example-source-url.com)",
      "description": "Direct quote or fact cross-referenced by the agent."
    }
  ]
}

### ✅ 6. Decoupled UI + API

* FastAPI backend for pipeline execution
* Streamlit UI for simple user-friendly interface

---

## 📂 Project Structure

```bash
youtube-fact-checker/
│
├── roberta_claim_classifier/  # Downloaded local RoBERTa weights folder
│   ├── config.json
│   ├── model.safetensors
│   └── ...
│
├── reports/                    # (Auto-created) Output HTML & PDF records
├── yt_captions/                # (Auto-created) Fallback caption temp storage
│
├── app.py                      # FastAPI core engine API backend
├── streamlit_app.py            # Streamlit interactive user dashboard
├── pipeline.py                 # Core business logic orchestrator 
├── model_loader.py             # Infrastructure to mount RoBERTa pipeline
├── triage.py                   # Machine learning data-sorter routing
├── fact_checker.py             # LangGraph Agent state-machine (Groq + Tavily)
├── segmenter.py                # Transcript mining and spaCy processing
├── report_generator.py         # Document engine compiling HTML markup
├── .env                        # Private environment keys (Git ignored)
├── .gitignore
├── Roberta_base.ipynb          # colab notebook code of the model 
├── requirements.txt
└── README.md
```

---

## 📥 Model Download (IMPORTANT)

The trained RoBERTa model is too large for GitHub.

📌 Download the model folder from Google Drive:
👉 [Link](https://drive.google.com/drive/folders/1zevSb28E-Stl8sO8N0uhiCJEkI7XdU1c?usp=sharing)

After downloading:

```bash
roberta_claim_classifier/
│
└── model/
      ├── config.json
      ├── merges.txt
      ├── model.safetensors
      ├── special_tokens_map.json
      ├── tokenizer.json
      ├── tokenizer_config.json
      ├── training_args.bin
      ├── vocab.json
```

---

## ⚙️ Installation (No venv required)

Anyone cloning the repo can run this project by following these steps:

### 1️⃣ Install Requirements

Open terminal inside project folder:

```bash
pip install -r requirements.txt
```

### 2️⃣ Configure Environment Variables (.env)

Create a file named exactly .env in your project root folder to store your API credentials securely:

```bash
GROQ_API_KEY=gsk_your_groq_api_key_here
TAVILY_API_KEY=tvly_your_tavily_api_key_here
```
(Note: Get your free API keys directly from Groq Console and Tavily AI)

---

## ▶️ Execution Workflow

To run the complete system, launch both servers in separate, persistent terminal sessions:

### Start the FastAPI Backend

```bash
python app.py
```

### Start Streamlit UI

(Run in another terminal)

```bash
streamlit run streamlit_app.py
```

---

## 🎯 Usage

Paste a YouTube URL in Streamlit:

```bash
https://www.youtube.com/watch?v=XXXXXXX
```

---

## 🧠 Model Training (RoBERTa Claim Classifier)

The project uses a custom fine-tuned **RoBERTa-base** model trained for multi-class claim classification.

### 📌 Labels

The classifier predicts:

* `NOT_A_CLAIM`
* `DISPUTED_CLAIM`
* `FACTUAL_CLAIM`

### 🧪 Colab notebook link for reference

roberta-base-model (google colab code):
👉 [Colab Notebook Link](https://colab.research.google.com/drive/1S2T1xiRz3ThfBxvTb-7dbtoZjFktYZjC?usp=drive_link)


## 🔄 Project Workflow

```text
                        ┌──────────────────────┐
                        │  YouTube URL Input   │
                        └──────────┬───────────┘
                                   │
                                   ▼
                    ┌──────────────────────────┐
                    │ Transcript Extraction    │
                    │ (Fast API API / yt-dlp)  │
                    └──────────┬───────────────┘
                               │
                               ▼
                    ┌──────────────────────────┐
                    │  Sentence Segmentation   │
                    │       (spaCy NLP)        │
                    └──────────┬───────────────┘
                               │
                               ▼
                    ┌──────────────────────────┐
                    │   Claim Classification   │
                    │  (Custom RoBERTa Model)  │
                    └──────────┬───────────────┘
                               │
          ┌────────────────────┼────────────────────┐
          │                    │                    │
          ▼                    ▼                    ▼
 ┌────────────────┐  ┌────────────────┐  ┌────────────────┐
 │ FACTUAL_CLAIM  │  │ DISPUTED_CLAIM │  │  NOT_A_CLAIM   │
 └───────┬────────┘  └───────┬────────┘  └────────┬───────┘
         │                   │                    │
         └──────────┬────────┴────────────────────┘ Filter Out
                    │
                    ▼
 ┌─────────────────────────────────────────────────┐
 │       LANGGRAPH AGENTIC VERIFICATION LOOP       │
 │                                                 │
 │  ┌──────────────┐         ┌──────────────────┐  │
 │  │ Tavily Tool  │ ──────> │ Groq LLM Engine  │  │
 │  │ (Web Search) │         │ (Llama 3.1 8B)   │  │
 │  └──────────────┘         └────────┬─────────┘  │
 └────────────────────────────────────┼────────────┘
                                      │
                                      ▼
         ┌───────────────────────────────┐
         │ Structured Fact Verification  │
         │ TRUE / FALSE / PARTIAL / etc  │
         └──────────────┬────────────────┘
                        │
                        ▼
         ┌───────────────────────────────┐
         │ HTML / PDF Report Generation  │
         └───────────────────────────────┘
```

### ⚡ End-to-End Pipeline Summary

1. User submits a YouTube URL or transcript file.
2. `yt-dlp` extracts subtitles/transcripts.
3. spaCy breaks transcripts into meaningful sentences.
4. Each sentence is passed through the custom fine-tuned RoBERTa classifier.
5. Claims are categorized as factual, disputed, or non-claims.
6. Detected claims are verified using Groq LLM.
7. The system generates structured verdicts with explanations and evidence.
8. Final results are exported into detailed HTML/PDF reports.
9. Users interact through Streamlit UI or FastAPI endpoints.

---

## 🧩 Tech Stack

| Component             | Technology             |
| --------------------- | ---------------------- |
| Backend Layer         | FastAPI                |
| Frontend UI           | Streamlit              |
| Claim Classification  | Custom RoBERTa model   |
| Data Mining           | YouTube Transcript API |
| Fallback Scraper      | yt-dlp                 |
| Sentence Splitting    | spaCy                  |
| Agent Control         | LangGraph              |
| Tool Interface        | LangChain              |
| Web Research          | Tavily Search AI       |
| Reasoning Core        | Groq LLM               |

---

##  Future Improvisations 
1. Chunking of the transcript is random does not capture semantic meaning of the chunk
   future addition - Semantic Search 
3. This project works well for youtube shorts but takes longer time for analyzing and 
   verifying long duration videos > 4 minutes 

---

## 🤝 Contributing

Contributions are warmly welcomed!
Whether it's improving accuracy, extending the UI, or optimizing the pipeline — your help makes this project better.

1. Fork the repository
2. Create a new branch (`feature/new-feature`)
3. Commit your changes
4. Open a pull request 🚀