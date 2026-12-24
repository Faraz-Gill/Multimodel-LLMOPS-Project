# 🛡️ Brand Guardian AI

### LLMOps-Grade Multimodal Compliance Audit Pipeline

Brand Guardian AI is a production-oriented multimodal compliance auditing platform that automatically reviews videos, audio, images, and PDF documents against regulatory and brand governance policies.

LLMOps-grade multimodal compliance auditing platform that combines OCR, speech-to-text, Retrieval-Augmented Generation (RAG), and LLM reasoning to analyze videos, audio, images, screenshots, scanned PDFs, and regulatory documents.

The platform ingests content from YouTube URLs ( https://youtu.be/dT7S75eYhcQ ) or uploaded files, extracts spoken and visual information using Whisper, FFmpeg, and Tesseract OCR, retrieves relevant compliance rules through a Retrieval-Augmented Generation (RAG) pipeline powered by ChromaDB, and generates structured PASS/FAIL compliance verdicts using Groq-hosted LLMs or Azure OpenAI.

Designed with an LLMOps-first architecture, the system supports:


Here is the exact step-by-step logic of how it went from that PDF or Video Audio to PASS (0 violations):

Step 1: File → Text (Tesseract OCR) 


route_media_node set media_type = "pdf".

ocr_node ran OCRService.extract_text_from_pdf():

pdf2image converted the PDF pages into images at 300 DPI (using Poppler).

pytesseract ran Tesseract OCR on each page.

Returned a single string: ocr_text = ["Disclosures 101 ..."] (5,259 characters).

Step 2: Text → Relevant Rules (ChromaDB RAG)
In _local_audit(), the backend did not just send the text blindly to Groq. It first retrieved relevant compliance rules from ./local_index:

Combined text: combined = transcript + ocr_text.

Embedded combined locally using all-MiniLM-L6-v2.

Queried ChromaDB:


docs = store.similarity_search(combined, k=3)
Got the top 3 most similar rule chunks from  indexed PDFs (logs confirmed: Retrieved 3 chunks from ['1001a-influencer-guide-508_1.pdf']), ["youtube-ad-specs"]

Joined those 3 chunks into the string {rules}.

Step 3: Rules + Content → Verdict (Groq LLM)
It sent both the retrieved rules and  extracted text to Groq (openai/gpt-oss-120b, temperature=0) with this system prompt:


You are a senior Brand Compliance Auditor.

OFFICIAL REGULATORY RULES (from local PDFs):
{rules}

INSTRUCTIONS:
1. Analyze the transcript and OCR text below.
2. Identify violations of the regulatory rules above.
3. Return STRICT JSON ONLY...
And this user prompt:


TRANSCRIPT: 
ON-SCREEN TEXT (OCR): ['Disclosures 101 ...']
Why it specifically said PASS (0 violations)
Because the document you uploaded IS the FTC rulebook itself. Groq compared the brochure's text against the retrieved rules and wrote in the report:

"The provided transcript is an informational brochure outlining FTC disclosure requirements... It does not contain any influencer endorsement content lacking a proper disclosure. The sample disclosure included ('Thanks to Acme brand for the free product! #AcmePartner #ad') follows the guidance... No violations of the disclosed regulatory rules were identified."

So:

Status: "PASS"

Compliance Results: [] (0 issues)

Report: the explanation text above.

How it decides FAIL instead
If you upload a different file containing violating claims (e.g., a video transcript or image saying "100% guaranteed miracle cure"), Step 1 extracts that text, Step 2 retrieves the same FTC rule chunks from Chroma, and Step 3 asks Groq to check for violations. Groq will return:

json
{
  "compliance_results": [
    {
      "category": "Misleading Claims",
      "severity": "CRITICAL",
      "description": "..."
    }
  ],
  "status": "FAIL",
  "final_report": "..."
}
And Streamlit will show FAIL, count Violations: 1, and render a red violation card.

---
## Visual Flow
[ONE-TIME: build_local_index.py]
backend/data/*.pdf  ──►  chunk  ──►  MiniLM embed  ──►  local_index/ (ChromaDB)
                                                           (36 rule chunks)

[EVERY AUDIT: upload in Streamlit]
uploaded file  ──►  OCR / Whisper  ──►  text
                                          │
                                          ▼
                              similarity_search(text, k=3)
                                          │
                                          ▼
                        top 3 rule chunks from local_index/
                                          │
                                          ▼
                       Groq LLM (rules + uploaded text) ──► PASS / FAIL JSON
---


## ✨ Core Features

- 🖼️ Advanced OCR pipeline using Tesseract OCR + Poppler
- 📄 Scanned PDF compliance auditing
- 🔍 Screenshot and image text extraction
- 🎙️ Speech-to-text transcription using Faster-Whisper
- 🧠 RAG-powered compliance reasoning
- ⚖️ Evidence-backed PASS/FAIL audit reports
- 🚀 AWS ECS production deployment

- 🎥 YouTube video compliance analysis
- 🎙️ Audio transcription and auditing
- 🖼️ OCR-based image compliance review
- 📄 Scanned and digital PDF auditing
- 🔍 Local RAG with ChromaDB
- 🤖 Groq Llama 3.3 70B reasoning
- ☁️ Azure AI integration (optional)
- 🐳 Dockerized local development
- 🚀 AWS ECS Fargate deployment
- 🔄 GitHub Actions CI/CD with OIDC
- 📊 Observability via OpenTelemetry and Logfire

---

## 📋 Table of Contents

- [Why This Project Exists](#-why-this-project-exists)
- [Key Capabilities](#-key-capabilities)
- [Architecture](#-architecture)
- [Tech Stack](#-tech-stack)
- [Repository Structure](#-repository-structure)
- [End-to-End Workflow](#-end-to-end-workflow)
- [Quick Start](#-quick-start)
- [Local Setup](#-local-setup)
- [Docker Compose Setup](#-docker-compose-setup)
- [API Reference](#-api-reference)
- [Streamlit UI](#-streamlit-ui)
- [Local RAG Pipeline](#-local-rag-pipeline)
- [Cloud Architecture](#-cloud-architecture)
- [CI/CD Pipeline](#-cicd-pipeline)
- [Observability](#-observability)
- [Engineering Decisions](#-engineering-decisions)
- [Troubleshooting](#-troubleshooting)
- [Roadmap](#-roadmap)
- [License](#-license)

---

---
## 🔍 OCR Pipeline

One of the core capabilities of Brand Guardian AI is its OCR-powered document understanding pipeline.

The platform can process:

- Screenshots
- Marketing creatives
- Advertisement images
- Scanned PDFs
- Regulatory documents
- Compliance manuals

---
 
```
### Computer Vision & OCR

- Tesseract OCR
- Document digitization
- Image text extraction
- Scanned PDF processing
- OCR fallback pipelines
- PDF-to-image conversion
 ---
---

---
## 💹 Repository Structure

ComplianceQAPipeline/
├── .github/
│   └── workflows/
│       ├── deploy.yml                  # main → Terraform + ECR + ECS redeploy
│       └── validate.yml                # PR: terraform fmt/validate + ruff
├── backend/
│   ├── data/                           # rule PDFs (source for local index)
│   ├── scripts/
│   │   ├── build_local_index.py        # PDFs → ChromaDB (MiniLM embeddings)
│   │   └── index_documents.py          # (cloud) PDFs → Azure Search
│   └── src/
│       ├── api/
│       │   ├── server.py               # FastAPI endpoints
│       │   ├── jobs.py                 # JSON-backed job store
│       │   └── telemetry.py            # Azure Monitor OTEL
│       ├── config/
│       │   └── settings.py             # pydantic-settings env schema
│       ├── graph/
│       │   ├── state.py                # VideoAuditState TypedDict
│       │   ├── nodes.py                # router / indexer / ocr / audio / auditor
│       │   └── workflow.py             # StateGraph with conditional edges
│       └── services/
│           ├── __init__.py
│           ├── video_indexer.py        # Azure Video Indexer client
│           ├── ocr_service.py          # Tesseract wrapper
│           └── audio_service.py        # FFmpeg + faster-whisper
├── ui/
│   ├── app.py                          # Streamlit app (tabs: URL / File / History)
│   ├── api_client.py                   # HTTP client for FastAPI
│   └── .streamlit/
│       └── config.toml                 # theme + upload size + minimal toolbar
├── infra/
│   ├── bootstrap/
│   │   ├── main.tf                     # S3 state bucket + DynamoDB lock
│   │   └── oidc.tf                     # GitHub OIDC provider + Actions role
│   ├── terraform/
│   │   ├── main.tf                     # provider + S3 backend
│   │   ├── variables.tf
│   │   ├── outputs.tf
│   │   ├── vpc.tf                      # VPC, subnets, IGW, route tables
│   │   ├── ecr.tf                      # two ECR repos
│   │   ├── s3.tf                       # uploads bucket
│   │   ├── iam.tf                      # ECS execution + task roles
│   │   ├── secrets.tf                  # Secrets Manager (app env)
│   │   ├── ecs.tf                      # cluster + API/UI task defs + services
│   │   └── alb.tf                      # ALB + target groups + listener rules
│   └── scripts/
│       ├── build_and_push.sh
│       └── deploy.sh
├── tests/
├── Dockerfile.api
├── Dockerfile.ui
├── docker-compose.yml
├── docker-compose.override.yml         # dev live mounts
├── pyproject.toml
├── uv.lock
├── .env.example
├── .dockerignore
├── .gitignore
└── README.md
---

## 🎯 Why This Project Exists

Compliance teams manually review marketing assets, influencer content, advertisements, videos, PDFs, and social media campaigns against brand and regulatory requirements.

Manual reviews are:

- Slow
- Expensive
- Difficult to scale
- Inconsistent between reviewers

Brand Guardian AI automates this process using an AI-powered multimodal compliance pipeline.

### ✅ Multimodal Content Processing

A single workflow supports:

- YouTube videos
- MP4 videos
- Audio files
- PDF documents
- Scanned PDFs
- Images
- Screenshots

### ✅ Rule-Grounded Auditing

Rather than relying solely on LLM reasoning, every compliance verdict is grounded using retrieved regulatory content from:

- Internal policies
- Compliance documentation
- Regulatory PDFs
- Brand governance manuals

using:

- ChromaDB
- Local embeddings
- Retrieval-Augmented Generation (RAG)

### ✅ Structured Compliance Reports

The system returns machine-readable compliance findings:

```json
{
  "status": "FAIL",
  "violations": [
    {
      "category": "Disclosure",
      "severity": "CRITICAL",
      "description": "Missing sponsorship disclosure."
    }
  ]
}
```

### ✅ Local-First Development

Runs without Azure dependencies during development:

- Whisper
- ChromaDB
- Tesseract
- Groq

### ✅ Production Deployment

Deploys to AWS using:

- ECS Fargate
- ECR
- S3
- Secrets Manager
- Application Load Balancer
- Terraform
- GitHub Actions OIDC

---

## 🚀 Key Capabilities

| Capability | Implementation |
|-----------|---------------|
| YouTube Download | yt-dlp + Deno runtime |
| Audio Transcription | Faster-Whisper |
| OCR Processing | Tesseract OCR |
| PDF Extraction | pdf2image + Poppler |
| RAG Retrieval | ChromaDB |
| Embeddings | all-MiniLM-L6-v2 |
| LLM Reasoning | Groq openai/gpt-oss-120b |
| Cloud LLM | Azure OpenAI GPT-4o |
| Workflow Engine | LangGraph |
| Backend API | FastAPI |
| Frontend | Streamlit |
| Cloud Storage | Amazon S3 |
| Containerization | Docker |
| Infrastructure | Terraform |
| CI/CD | GitHub Actions |
| Monitoring | OpenTelemetry + Logfire |

---

---
## ⭐ Key Engineering Highlights

- End-to-end multimodal AI pipeline
- LangGraph workflow orchestration
- OCR + Speech + RAG integration
- AWS ECS production deployment
- GitHub Actions OIDC CI/CD
- OpenTelemetry and Logfire observability
---

## 🏗️ Architecture

### Local Development

```text
┌──────────────────┐
│   Streamlit UI   │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ FastAPI Backend  │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ LangGraph Flow   │
└────────┬─────────┘
         │
         ▼
 ┌─────────────────┐
 │ Router          │
 └───────┬─────────┘
         │
 ┌───────┼─────────┐
 │       │         │
 ▼       ▼         ▼
OCR    Audio    Video
 │       │         │
 └───────┴─────────┘
         │
         ▼
   Compliance Audit
         │
         ▼
 ChromaDB + Groq LLM
         │
         ▼
 PASS / FAIL Report
```

---

### AWS Production

```text
GitHub Actions
      │
      ▼
Terraform + OIDC
      │
      ▼
Application Load Balancer
      │
 ┌────┴─────┐
 │          │
 ▼          ▼
API       UI
(ECS)    (ECS)
 │
 ▼
S3 + Secrets Manager
 │
 ▼
CloudWatch
```

---

## ⚡ Quick Start

### Clone Repository

```bash
git clone https://github.com/Faraz-Gill/Multimodel-LLMOPS-Project.git

cd Brand-Guardian-AI
```

### Install Dependencies

```bash
uv sync
```

### Configure Environment Variables

```bash
cp .env.example .env
```

Add:

```env
GROQ_API_KEY=your_key_here
USE_LOCAL_MOCK=true
```

---

### Build Local Index

```bash
uv run python backend/scripts/build_local_index.py
```
---

### Start API

```bash
uv run uvicorn backend.src.api.server:app --port 8000 --reload
```

---

### Start Streamlit

```bash
uv run streamlit run ui/app.py
```

---

### Open Application

```text
UI:  http://localhost:8501

API: http://localhost:8000/docs
```

---

## 💡 Skills Demonstrated

### LLMOps

- LangGraph orchestration
- RAG architecture
- Prompt engineering
- Compliance reasoning
- Structured output generation

### MLOps

- Containerization
- Infrastructure as Code
- CI/CD automation
- Environment management

### AI & Machine Learning

- OCR pipelines
- Speech-to-text systems
- Embeddings
- Vector databases
- Large Language Models

### Cloud Engineering

- AWS ECS Fargate
- Amazon ECR
- Amazon S3
- Secrets Manager
- CloudWatch
- OIDC Authentication

---
# YOLO11 Logo Detector — Fine-Tuning

Dataset: `gabvero/logo-detections` v2 (Roboflow)
- 27 brand logo classes (adidas, apple, bmw, ..., yahoo)
- Train: 523 images | Val: 149 images | Test: 75 images

## Training
Base model: `yolo11n.pt` (COCO pretrained)
- Epochs: 50, imgsz: 640, batch: 16, device: T4 GPU (free Colab)
- Project: `/content/runs/logo_detector_full`

## Results — Full Fine-Tuning vs LoRA

| Method | mAP@0.5 | mAP@0.5:0.95 | Precision | Recall | Inference |
|---|---|---|---|---|---|
| Full fine-tune (YOLO11n, 50 ep) | **0.667** | **0.502** | **0.687** | **0.612** | **4.0 ms** |
| LoRA (YOLO-Master, r=16) | 0.549 | 0.403 | 0.568 | 0.501 | 9.4 ms |

**Takeaway:** Full fine-tuning outperforms LoRA on CNN-based YOLO11n (+0.118 mAP@0.5) and runs 2.3× faster at inference. LoRA on conv-heavy detectors saves memory/params but trades off accuracy.

## Artifacts
- `colab_finetune_yolo11_logo_detector.ipynb` — reproducible Colab notebook
- `../models/logo_detector.pt` — fine-tuned weights (full fine-tune)
- `docs/screenshots/training_results_full.png` — mAP/loss curves
- `docs/screenshots/training_results_lora.png` — LoRA curves
- `docs/screenshots/val_batch0_pred_full.jpg` — sample predictions

## 📄 License

MIT License.
