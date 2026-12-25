# 🛡️ Brand Guardian AI

### LLMOps-Grade Multimodal Compliance Auditing Platform

**Brand Guardian AI** is a production-oriented, multimodal AI compliance auditing platform designed to automatically evaluate marketing content, advertisements, influencer campaigns, videos, audio, images, and PDF documents against regulatory requirements and brand governance policies.

The platform combines **Computer Vision, Optical Character Recognition (OCR), Speech-to-Text, Retrieval-Augmented Generation (RAG), and Large Language Models (LLMs)** to generate structured, evidence-backed compliance reports.

Built with an **LLMOps-first architecture**, Brand Guardian AI integrates LangGraph workflow orchestration, fine-tuned YOLO11 logo detection, FastAPI, Streamlit, Docker, Terraform, and AWS ECS Fargate infrastructure.

The system supports local development, containerized execution, automated CI/CD workflows, and cloud deployment.

---

## ✨ Key Features

### 🧠 AI-Powered Compliance Auditing

- Multimodal content analysis across videos, audio, images, and PDFs
- Regulatory compliance evaluation using RAG
- LLM-powered compliance reasoning
- Structured PASS/FAIL audit reports
- Evidence-based violation descriptions
- Severity classification for detected violations

### 🎥 Video and Audio Processing

- YouTube video ingestion using `yt-dlp`
- MP4 video processing
- Audio extraction using FFmpeg
- Speech transcription using Faster-Whisper
- Timestamped video frame extraction using OpenCV

### 🖼️ Computer Vision and OCR

- Fine-tuned YOLO11n brand logo detection
- Detection across 27 brand logo classes
- Video frame sampling and visual analysis
- Bounding box and confidence score extraction
- Timestamped visual detections
- Image and screenshot text extraction
- Scanned PDF processing using Tesseract OCR
- PDF-to-image conversion using Poppler

### 🔍 Retrieval-Augmented Generation

- Local ChromaDB vector database
- Sentence Transformer embeddings
- Regulatory PDF indexing
- Semantic similarity search
- Rule-grounded compliance reasoning

### ⚙️ LLMOps and MLOps

- LangGraph workflow orchestration
- FastAPI backend
- Streamlit frontend
- Dockerized services
- GitHub Actions CI/CD
- Terraform Infrastructure as Code
- OpenTelemetry and Logfire observability
- Environment-based configuration

### ☁️ Cloud Infrastructure

- AWS ECS Fargate
- Amazon ECR
- Amazon S3
- AWS Secrets Manager
- Application Load Balancer
- Amazon CloudWatch
- GitHub Actions OIDC authentication

---

## 📋 Table of Contents

1. [Project Overview](#-project-overview)
2. [Why This Project Exists](#-why-this-project-exists)
3. [System Architecture](#-system-architecture)
4. [Technology Stack](#-technology-stack)
5. [Repository Structure](#-repository-structure)
6. [End-to-End Compliance Workflow](#-end-to-end-compliance-workflow)
7. [OCR and Document Processing](#-ocr-and-document-processing)
8. [RAG Compliance Engine](#-rag-compliance-engine)
9. [Computer Vision Extension](#-computer-vision-extension)
10. [YOLO11 Fine-Tuning](#-yolo11-fine-tuning)
11. [Model Evaluation](#-model-evaluation)
12. [Quick Start](#-quick-start)
13. [Docker Deployment](#-docker-deployment)
14. [API Reference](#-api-reference)
15. [Streamlit Interface](#-streamlit-interface)
16. [AWS Cloud Architecture](#-aws-cloud-architecture)
17. [CI/CD Pipeline](#-cicd-pipeline)
18. [Observability](#-observability)
19. [Engineering Highlights](#-engineering-highlights)
20. [Screenshots](#-screenshots)
21. [Future Improvements](#-future-improvements)
22. [License](#-license)

---

## 🎯 Project Overview

Brand Guardian AI provides an automated compliance auditing workflow for digital marketing and brand governance.

The system accepts multiple content formats:

| Input Type | Processing Pipeline |
|------------|---------------------|
| YouTube URLs | yt-dlp + FFmpeg + Faster-Whisper + OpenCV |
| MP4 Videos | Frame extraction + YOLO11 + audio processing |
| Audio Files | Faster-Whisper transcription |
| Images | Tesseract OCR + YOLO11 |
| Screenshots | OCR + visual analysis |
| Scanned PDFs | Poppler + Tesseract OCR |
| Regulatory PDFs | Text extraction + embeddings + ChromaDB |

Extracted information is combined with retrieved compliance rules and evaluated using an LLM.

The final output includes:

- Compliance status: PASS or FAIL
- Identified violations
- Violation categories
- Severity levels
- Supporting explanations
- Visual detection evidence, when applicable
- Final compliance report

---

## 🎯 Why This Project Exists

Compliance teams frequently review marketing assets, influencer content, advertisements, and digital campaigns against regulatory and brand governance requirements.

Traditional manual review introduces several challenges:

- Time-consuming document and media inspection
- Inconsistent compliance decisions
- Difficulty reviewing large volumes of content
- Limited automation across different media formats
- Challenges connecting compliance findings to relevant policies

Brand Guardian AI addresses these challenges by combining multimodal content extraction with rule-grounded AI reasoning.

### Project Objectives

1. Automate the extraction of information from multimedia content.
2. Retrieve relevant regulatory and brand governance rules.
3. Evaluate content against retrieved compliance requirements.
4. Identify potential violations.
5. Generate structured compliance reports.
6. Support reproducible development and cloud deployment.

> **Important:** AI-generated compliance findings are decision-support outputs and should be reviewed by qualified compliance professionals before being treated as final regulatory determinations.

---

# 🏗️ System Architecture

## Local Development Architecture

```text
                    ┌──────────────────────┐
                    │     Streamlit UI     │
                    │      Port 8501       │
                    └──────────┬───────────┘
                               │ HTTP
                               ▼
                    ┌──────────────────────┐
                    │    FastAPI Backend   │
                    │      Port 8000       │
                    └──────────┬───────────┘
                               │
                               ▼
                    ┌──────────────────────┐
                    │  LangGraph Workflow  │
                    │    Media Router      │
                    └──────────┬───────────┘
                               │
             ┌─────────────────┼─────────────────┐
             │                 │                 │
             ▼                 ▼                 ▼
     ┌──────────────┐  ┌──────────────┐  ┌──────────────┐
     │ OCR Pipeline │  │Audio Pipeline│  │Video Pipeline│
     │  Tesseract   │  │Faster-Whisper│  │    OpenCV    │
     │   Poppler    │  │    FFmpeg     │  │    YOLO11    │
     └──────┬───────┘  └──────┬────────┘  └──────┬───────┘
            │                 │                  │
            └─────────────────┼──────────────────┘
                              │
                              ▼
                    ┌──────────────────────┐
                    │ Extracted Evidence   │
                    │                      │
                    │ - OCR Text           │
                    │ - Transcript         │
                    │ - Visual Detections  │
                    │ - Timestamps         │
                    └──────────┬───────────┘
                               │
                               ▼
                    ┌──────────────────────┐
                    │   ChromaDB RAG       │
                    │ Regulatory Retrieval │
                    └──────────┬───────────┘
                               │
                               ▼
                    ┌──────────────────────┐
                    │     Groq LLM         │
                    │ Compliance Reasoning │
                    └──────────┬───────────┘
                               │
                               ▼
                    ┌──────────────────────┐
                    │ Structured Audit     │
                    │                      │
                    │ PASS / FAIL          │
                    │ Violations           │
                    │ Final Report         │
                    └──────────────────────┘
```

### Architecture Components

**Streamlit UI**

Provides an interface for submitting content, monitoring audit jobs, and reviewing results.

**FastAPI Backend**

Handles incoming requests, file uploads, job tracking, and API responses.

**LangGraph**

Coordinates media-specific processing and compliance auditing.

**OCR and Speech Processing**

Extracts textual information from documents, images, videos, and audio.

**Computer Vision**

Detects brand logos in images and sampled video frames.

**ChromaDB**

Retrieves relevant regulatory and brand governance rules.

**Groq LLM**

Evaluates extracted content against retrieved compliance requirements.

---

# 🛠️ Technology Stack

| Category | Technologies |
|----------|-------------|
| Programming Language | Python |
| Backend Framework | FastAPI |
| Frontend Framework | Streamlit |
| Workflow Orchestration | LangGraph |
| LLM Provider | Groq |
| LLM Model | openai/gpt-oss-120b |
| Optional Cloud LLM | Azure OpenAI GPT-4o |
| Vector Database | ChromaDB |
| Embedding Model | all-MiniLM-L6-v2 |
| OCR Engine | Tesseract OCR |
| PDF Processing | pdf2image + Poppler |
| Speech Recognition | Faster-Whisper |
| Audio Processing | FFmpeg |
| Video Download | yt-dlp + Deno |
| Computer Vision | OpenCV |
| Object Detection | Ultralytics YOLO11n |
| Deep Learning | PyTorch |
| Model Training | Google Colab T4 GPU |
| Containerization | Docker + Docker Compose |
| Cloud Platform | AWS |
| Container Registry | Amazon ECR |
| Container Orchestration | AWS ECS Fargate |
| Object Storage | Amazon S3 |
| Infrastructure as Code | Terraform |
| CI/CD | GitHub Actions |
| Authentication | GitHub OIDC |
| Secrets Management | AWS Secrets Manager |
| Monitoring | OpenTelemetry + Logfire |
| Cloud Logging | Amazon CloudWatch |
| Dependency Management | uv |
| Code Quality | Ruff |

---

# 📁 Repository Structure

```text
ComplianceQAPipeline/
│
├── .github/
│   └── workflows/
│       ├── deploy.yml                 # Terraform + ECR + ECS deployment
│       └── validate.yml               # Terraform validation + Ruff linting
│
├── backend/
│   │
│   ├── data/
│   │   ├── 1001a-influencer-guide-508_1.pdf
│   │   ├── youtube-ad-specs.pdf
│   │   ├── brand_visual_guidelines.pdf
│   │   ├── logo_reference/
│   │   └── banned_symbols/
│   │
│   ├── models/
│   │   └── logo_detector.pt           # Fine-tuned YOLO11n weights
│   │
│   ├── training/
│   │   ├── colab_finetune_yolo11_logo_detector.ipynb
│   │   ├── README.md
│   │   └── runs/
│   │       └── detect/
│   │           └── train/
│   │               ├── results.png
│   │               ├── confusion_matrix.png
│   │               └── val_batch0_pred.jpg
│   │
│   ├── scripts/
│   │   ├── build_local_index.py       # Build ChromaDB RAG index
│   │   └── download_models.py         # Download YOLO weights
│   │
│   └── src/
│       │
│       ├── api/
│       │   ├── server.py              # FastAPI endpoints
│       │   ├── jobs.py                # JSON-backed job management
│       │   └── telemetry.py           # Azure Monitor telemetry
│       │
│       ├── config/
│       │   ├── settings.py            # Environment configuration
│       │   └── logfire_setup.py       # Observability configuration
│       │
│       ├── graph/
│       │   ├── state.py               # LangGraph state
│       │   ├── nodes.py               # Processing nodes
│       │   └── workflow.py            # Conditional workflow
│       │
│       └── services/
│           ├── __init__.py
│           ├── video_frame_service.py # OpenCV frame extraction
│           ├── detection_service.py   # YOLO11 inference
│           ├── video_indexer.py       # Azure Video Indexer
│           ├── ocr_service.py         # Tesseract OCR
│           └── audio_service.py       # FFmpeg + Faster-Whisper
│
├── ui/
│   ├── app.py                         # Streamlit application
│   ├── api_client.py                  # FastAPI client
│   └── .streamlit/
│       └── config.toml
│
├── infra/
│   │
│   ├── bootstrap/
│   │   ├── main.tf                    # Terraform state infrastructure
│   │   └── oidc.tf                    # GitHub OIDC configuration
│   │
│   ├── terraform/
│   │   ├── main.tf
│   │   ├── variables.tf
│   │   ├── outputs.tf
│   │   ├── vpc.tf
│   │   ├── ecr.tf
│   │   ├── s3.tf
│   │   ├── iam.tf
│   │   ├── secrets.tf
│   │   ├── ecs.tf
│   │   └── alb.tf
│   │
│   └── scripts/
│       ├── build_and_push.sh
│       └── deploy.sh
│
├── docs/
│   └── screenshots/
│
├── tests/
│
├── Dockerfile.api
├── Dockerfile.ui
├── docker-compose.yml
├── docker-compose.override.yml
│
├── pyproject.toml
├── uv.lock
│
├── .env.example
├── .dockerignore
├── .gitignore
│
└── README.md
```

---

# 🔄 End-to-End Compliance Workflow

The compliance pipeline follows three major stages:

1. Content extraction
2. Regulatory rule retrieval
3. LLM-based compliance evaluation

## Step 1: Content Ingestion and Extraction

Users submit content through the Streamlit interface.

Supported inputs include:

- YouTube URLs
- Videos
- Audio files
- Images
- Screenshots
- PDF documents

LangGraph determines the media type and routes the content to the appropriate processing nodes.

### Example: Scanned PDF

```python
media_type = "pdf"
```

The OCR node executes:

```python
OCRService.extract_text_from_pdf()
```

Processing steps:

1. Poppler converts PDF pages into images.
2. `pdf2image` renders pages at 300 DPI.
3. Tesseract performs OCR on each page.
4. Extracted text is combined into a single string.
5. The resulting text is passed to the compliance auditor.

Example:

```python
ocr_text = "Disclosures 101 ..."
```

In one test, the pipeline extracted approximately 5,259 characters from an FTC disclosure document.

---

## Step 2: Regulatory Rule Retrieval

The extracted content is combined into a retrieval query.

```python
combined = transcript + ocr_text
```

The system uses the local ChromaDB index to retrieve relevant compliance rules.

```python
docs = store.similarity_search(
    combined,
    k=3
)
```

This retrieves the three most semantically similar rule chunks.

The retrieved documents are combined into a regulatory context that is provided to the LLM.

### Example Retrieved Source

```text
1001a-influencer-guide-508_1.pdf
```

The local RAG index contains regulatory information extracted from reference PDFs.

This approach grounds compliance reasoning in retrieved policy content rather than relying exclusively on the LLM's pretrained knowledge.

---

## Step 3: LLM Compliance Evaluation

The auditor sends the following information to the LLM:

- Extracted transcript
- OCR text
- Retrieved regulatory rules
- Visual detections, when available

### Example System Prompt

```text
You are a senior Brand Compliance Auditor.

OFFICIAL REGULATORY RULES:
{rules}

INSTRUCTIONS:

1. Analyze the transcript and OCR text.
2. Identify potential regulatory violations.
3. Evaluate the content against the provided rules.
4. Return structured JSON only.
```

### Example User Prompt

```text
TRANSCRIPT:
{transcript}

ON-SCREEN TEXT:
{ocr_text}

VISUAL DETECTIONS:
{detections}
```

The Groq-hosted model performs compliance reasoning using the supplied context.

Example configuration:

```python
model = "openai/gpt-oss-120b"
temperature = 0
```

---

## Step 4: Structured Compliance Verdict

The LLM returns a structured compliance report.

### Example: PASS

```json
{
  "status": "PASS",
  "compliance_results": [],
  "final_report": "No compliance violations were identified."
}
```

### Example: FAIL

```json
{
  "status": "FAIL",
  "compliance_results": [
    {
      "category": "Misleading Claims",
      "severity": "CRITICAL",
      "description": "Potentially misleading promotional claim."
    }
  ],
  "final_report": "The content contains a potentially misleading claim requiring review."
}
```

The Streamlit interface displays:

- Overall compliance status
- Number of detected violations
- Violation categories
- Severity levels
- Detailed findings
- Final compliance explanation

---

## ✅ Example Audit: FTC Disclosure Document

A sample audit was performed using an FTC influencer disclosure guidance PDF.

### Processing Summary

| Stage | Result |
|-------|--------|
| Input | FTC disclosure PDF |
| Media Type | PDF |
| Extraction | Tesseract OCR |
| Extracted Text | 5,259 characters |
| Retrieval | ChromaDB |
| Retrieved Chunks | 3 |
| LLM | Groq openai/gpt-oss-120b |
| Verdict | PASS |
| Violations | 0 |

### Why the Document Passed

The uploaded document contained regulatory guidance rather than an advertisement violating disclosure requirements.

The LLM identified the content as informational material describing FTC disclosure practices.

No violations were identified in that test.

**Final Result:**

```json
{
  "status": "PASS",
  "compliance_results": []
}
```

> This result demonstrates the pipeline's processing behavior. It does not independently establish the accuracy of the compliance evaluation.

---

# 🔍 OCR and Document Processing

The OCR pipeline extracts textual information from visual and document-based content.

## Supported Content

- Marketing images
- Screenshots
- Scanned documents
- Advertisement creatives
- Regulatory PDFs
- Compliance manuals

## OCR Pipeline

```text
PDF / Image
     │
     ▼
PDF-to-Image Conversion
     │
     ▼
Tesseract OCR
     │
     ▼
Extracted Text
     │
     ▼
Compliance Auditor
```

### Technologies

**Tesseract OCR**

Extracts machine-readable text from images.

**Poppler**

Provides PDF rendering utilities.

**pdf2image**

Converts PDF pages into images for OCR processing.

### OCR Capabilities

- Document digitization
- Image text extraction
- Scanned PDF processing
- Screenshot analysis
- PDF-to-image conversion

---

# 🧠 RAG Compliance Engine

Brand Guardian AI uses Retrieval-Augmented Generation to ground audit decisions in regulatory documentation.

## Knowledge Sources

The local knowledge base includes:

- FTC influencer disclosure guidelines
- YouTube advertising specifications
- Brand visual guidelines
- Internal compliance policies

## One-Time Index Construction

The index is generated using:

```bash
uv run python backend/scripts/build_local_index.py
```

### Indexing Workflow

```text
Regulatory PDFs
      │
      ▼
Document Loading
      │
      ▼
Text Chunking
      │
      ▼
MiniLM Embeddings
      │
      ▼
ChromaDB Vector Store
      │
      ▼
./local_index/
```

### Embedding Model

```text
all-MiniLM-L6-v2
```

The embedding model converts text chunks into numerical vector representations.

These vectors support semantic similarity search.

### Runtime Retrieval

```python
docs = store.similarity_search(
    combined,
    k=3
)
```

The three most relevant chunks are included in the LLM compliance prompt.

### Benefits

- Rule-grounded compliance reasoning
- Reusable regulatory knowledge base
- Local embedding generation
- Semantic retrieval
- Reduced dependence on LLM memory alone

---

# 🖼️ Computer Vision Extension

## Fine-Tuned YOLO11 Brand Logo Detection

The original compliance workflow focused primarily on textual information extracted from documents, images, and audio.

The system was extended with a Computer Vision pipeline to detect brand logos in images and video frames.

This enables visual evidence to be incorporated into compliance reasoning.

### Computer Vision Components

| Component | Implementation |
|-----------|----------------|
| Frame Extraction | OpenCV |
| Object Detection | YOLO11n |
| Deep Learning Framework | PyTorch |
| Training Environment | Google Colab T4 |
| Detection Classes | 27 brand logos |
| Frame Sampling | Every 2 seconds |
| Maximum Frames | 30 |
| Detection Output | Label, confidence, bounding box, timestamp |

---

## Video Frame Extraction

The video processing service samples frames at configurable intervals.

Implementation:

```text
backend/src/services/video_frame_service.py
```

Configured sampling behavior:

```text
Frame interval: 2 seconds
Maximum frames: 30
```

Each extracted frame retains its timestamp.

This allows visual detections to be associated with specific moments in a video.

---

## YOLO11 Logo Detection

The detection service loads the fine-tuned YOLO11n model.

```text
backend/models/logo_detector.pt
```

Implementation:

```text
backend/src/services/detection_service.py
```

The model detects supported brand logos and produces structured detection results.

### Example Detection

```json
{
  "label": "nike",
  "confidence": 0.94,
  "bbox": [120, 80, 260, 190],
  "timestamp": 4.0
}
```

### Detection Fields

| Field | Description |
|-------|-------------|
| label | Predicted logo class |
| confidence | Model confidence score |
| bbox | Bounding box coordinates |
| timestamp | Video timestamp |

---

## LangGraph Computer Vision Integration

The workflow includes additional nodes:

- `frame_extractor`
- `visual_detect`
- `auditor`

### Updated Workflow

```text
                    Media Router
                         │
        ┌────────────────┼────────────────┐
        │                │                │
        ▼                ▼                ▼
     YouTube            Video            Image
        │                │                │
        ▼                │                ▼
   Video Indexer         │               OCR
        │                │                │
        ▼                ▼                ▼
   Frame Extractor   Frame Extractor  Visual Detect
        │                │                │
        ▼                ▼                │
   Visual Detect     Visual Detect        │
        │                │                │
        └────────────────┼────────────────┘
                         │
                         ▼
                 Compliance Auditor
                         │
                         ▼
                  ChromaDB + LLM
                         │
                         ▼
                  PASS / FAIL
```

PDF and audio inputs follow their corresponding text extraction paths before reaching the compliance auditor.

### Visual Evidence Fusion

The auditor combines:

1. Audio transcript
2. OCR text
3. YOLO visual detections
4. Retrieved regulatory rules

The combined evidence is supplied to the LLM.

This enables compliance reports to reference both textual and visual information.

---

# 🎓 YOLO11 Fine-Tuning

## Dataset

**Dataset:** `gabvero/logo-detections`  
**Platform:** Roboflow  
**Version:** 2

The dataset contains 27 brand logo classes.

Example classes include:

- Adidas
- Apple
- BMW
- Nike
- Yahoo

### Dataset Distribution

| Split | Images |
|-------|--------|
| Training | 523 |
| Validation | 149 |
| Testing | 75 |
| **Total** | **747** |

---

## Training Configuration

The model was initialized using pretrained YOLO11n weights.

```text
Base Model: yolo11n.pt
Pretraining: COCO
Epochs: 50
Image Size: 640
Batch Size: 16
GPU: NVIDIA T4
Environment: Google Colab
```

### Training Workspace

```text
/content/runs/logo_detector_full
```

### Training Notebook

```text
backend/training/colab_finetune_yolo11_logo_detector.ipynb
```

The notebook documents the fine-tuning workflow and model evaluation.

---

# 📊 Model Evaluation

Two adaptation approaches were evaluated:

1. Full fine-tuning
2. LoRA-based adaptation

## Full Fine-Tuning vs LoRA

| Metric | Full Fine-Tuning | LoRA |
|--------|------------------|------|
| Model | YOLO11n | YOLO-Master |
| Epochs | 50 | - |
| LoRA Rank | N/A | 16 |
| mAP@0.5 | **0.667** | 0.549 |
| mAP@0.5:0.95 | **0.502** | 0.403 |
| Precision | **0.687** | 0.568 |
| Recall | **0.612** | 0.501 |
| Inference Time | **4.0 ms** | 9.4 ms |

## Evaluation Results

### Full Fine-Tuning

- mAP@0.5: **66.7%**
- mAP@0.5:0.95: **50.2%**
- Precision: **68.7%**
- Recall: **61.2%**
- Inference time: **4.0 ms**

### LoRA Adaptation

- mAP@0.5: **54.9%**
- mAP@0.5:0.95: **40.3%**
- Precision: **56.8%**
- Recall: **50.1%**
- Inference time: **9.4 ms**

## Key Findings

In the reported experiment, full fine-tuning achieved:

- **+0.118 mAP@0.5**
- **+0.099 mAP@0.5:0.95**
- **+0.119 precision**
- **+0.111 recall**
- Approximately **2.35× faster inference**

### Engineering Takeaway

Full fine-tuning outperformed the evaluated LoRA configuration in both detection accuracy and inference speed.

The experiment demonstrates the importance of evaluating parameter-efficient adaptation methods against full fine-tuning rather than assuming they will provide superior performance.

> Results are specific to the evaluated dataset, model configurations, and measurement environment. They should not be interpreted as a universal comparison between full fine-tuning and LoRA.

---

## Training Artifacts

```text
backend/training/
│
├── colab_finetune_yolo11_logo_detector.ipynb
├── README.md
│
└── runs/
    └── detect/
        └── train/
            ├── results.png
            ├── confusion_matrix.png
            └── val_batch0_pred.jpg
```

Final model weights:

```text
backend/models/logo_detector.pt
```

---

# ⚡ Quick Start

## Prerequisites

Install the following tools:

- Python
- uv
- Git
- FFmpeg
- Tesseract OCR
- Poppler
- Docker (optional)
- Deno (for supported yt-dlp workflows)

A Groq API key is required when using the Groq-hosted LLM.

---

## 1. Clone the Repository

```bash
git clone https://github.com/Faraz-Gill/Multimodel-LLMOPS-Project.git
```

```bash
cd Multimodel-LLMOPS-Project
```

---

## 2. Install Dependencies

```bash
uv sync
```

This installs the Python dependencies defined in the project configuration.

---

## 3. Configure Environment Variables

Copy the environment template:

```bash
cp .env.example .env
```

Example configuration:

```env
GROQ_API_KEY=your_groq_api_key

USE_LOCAL_MOCK=true
```

Set `USE_LOCAL_MOCK` according to the backend configuration and desired execution mode.

Additional environment variables may be required for cloud integrations.

> Never commit `.env` files or API keys to GitHub.

---

## 4. Build the Local RAG Index

```bash
uv run python backend/scripts/build_local_index.py
```

This processes the regulatory PDF documents and creates the local ChromaDB index.

---

## 5. Start the FastAPI Backend

```bash
uv run uvicorn backend.src.api.server:app --port 8000 --reload
```

API documentation:

```text
http://localhost:8000/docs
```

---

## 6. Start the Streamlit Frontend

Open another terminal:

```bash
uv run streamlit run ui/app.py
```

Streamlit interface:

```text
http://localhost:8501
```

---

# 🐳 Docker Deployment

Brand Guardian AI provides separate Docker images for the backend and frontend.

## Docker Images

### Backend Image

```text
Dockerfile.api
```

Includes the runtime dependencies required for:

- FastAPI
- FFmpeg
- Tesseract OCR
- Poppler
- OpenCV
- PyTorch CPU inference
- YOLO11
- Local RAG processing

### Frontend Image

```text
Dockerfile.ui
```

Provides the Streamlit application and its required dependencies.

---

## Docker Compose

The project includes:

```text
docker-compose.yml
docker-compose.override.yml
```

### Base Configuration

`docker-compose.yml` defines the API and UI services.

### Development Overrides

`docker-compose.override.yml` provides development-specific settings such as:

- Live code mounts
- Model mounts
- Debug configuration

### Start Services

```bash
docker compose up --build
```

### Stop Services

```bash
docker compose down
```

### View Logs

```bash
docker compose logs -f
```

---

# 🔌 API Reference

The FastAPI backend exposes endpoints for submitting audits, tracking jobs, and checking service health.

| Method | Endpoint | Purpose |
|--------|----------|---------|
| POST | `/audit` | Submit an audit request |
| POST | `/audit/file` | Upload a file for auditing |
| GET | `/jobs/{id}` | Retrieve audit job status |
| GET | `/jobs` | List audit jobs |
| GET | `/health` | Check API health |

## API Documentation

FastAPI automatically exposes interactive API documentation.

```text
http://localhost:8000/docs
```

---

## Background Job Lifecycle

Audit requests are tracked through a JSON-backed job store.

```text
queued
   │
   ▼
processing
   │
   ├──► done
   │
   └──► failed
```

The frontend can retrieve job status and display progress information.

---

# 🖥️ Streamlit Interface

The Streamlit frontend provides a user-friendly interface for interacting with the compliance pipeline.

## Application Tabs

### 1. YouTube URL

Submit a YouTube video URL for analysis.

Example:

```text
https://youtu.be/dT7S75eYhcQ
```

### 2. Upload File

Upload supported content such as:

- Videos
- Audio files
- Images
- PDFs

### 3. Audit History

Review previously submitted audit jobs and their results.

---

# ☁️ AWS Cloud Architecture

Brand Guardian AI includes infrastructure definitions for deployment on AWS ECS Fargate.

## AWS Architecture

```text
                      GitHub Repository
                              │
                              ▼
                       GitHub Actions
                              │
                              ▼
                     OIDC Authentication
                              │
                              ▼
                      Terraform Apply
                              │
                              ▼
                    Amazon ECR Registry
                              │
                              ▼
                  Application Load Balancer
                              │
                ┌─────────────┴─────────────┐
                │                           │
                ▼                           ▼
       ECS Fargate UI               ECS Fargate API
         Streamlit                      FastAPI
        Port 8501                      Port 8000
                                            │
                          ┌─────────────────┼─────────────────┐
                          │                 │                 │
                          ▼                 ▼                 ▼
                      Amazon S3       Secrets Manager     CloudWatch
                       Uploads          API Keys            Logs
```

---

## AWS Services

| AWS Service | Purpose |
|-------------|---------|
| ECS Fargate | Run containerized applications |
| ECR | Store Docker images |
| S3 | Store uploaded content |
| Secrets Manager | Manage application secrets |
| Application Load Balancer | Route incoming HTTP requests |
| IAM | Manage permissions |
| VPC | Provide network isolation |
| CloudWatch | Collect application logs |

---

## Terraform Infrastructure

Infrastructure definitions are stored in:

```text
infra/terraform/
```

### Terraform Files

| File | Purpose |
|------|---------|
| main.tf | Terraform provider and backend configuration |
| variables.tf | Infrastructure variables |
| outputs.tf | Infrastructure outputs |
| vpc.tf | VPC, subnets, and networking |
| ecr.tf | Container repositories |
| s3.tf | Upload storage |
| iam.tf | ECS IAM roles |
| secrets.tf | Secrets Manager resources |
| ecs.tf | ECS cluster, tasks, and services |
| alb.tf | Load balancer and routing |

---

## Terraform Bootstrap

Bootstrap resources are defined in:

```text
infra/bootstrap/
```

These include:

- S3 bucket for Terraform state
- DynamoDB state locking configuration
- GitHub OIDC provider
- GitHub Actions IAM role

---

# 🔄 CI/CD Pipeline

GitHub Actions automates infrastructure validation and application deployment.

## Validation Workflow

File:

```text
.github/workflows/validate.yml
```

Triggered by pull requests targeting the main branch.

Validation includes:

- Terraform formatting checks
- Terraform validation
- Ruff linting

---

## Deployment Workflow

File:

```text
.github/workflows/deploy.yml
```

Triggered by pushes to the main branch.

### Deployment Flow

```text
Push to Main
      │
      ▼
GitHub Actions
      │
      ▼
AWS Authentication (OIDC)
      │
      ▼
Terraform Infrastructure
      │
      ▼
Build Docker Images
      │
      ▼
Push Images to Amazon ECR
      │
      ▼
Update ECS Services
      │
      ▼
Deploy Updated Containers
```

### Deployment Scripts

```text
infra/scripts/build_and_push.sh
infra/scripts/deploy.sh
```

**build_and_push.sh**

Builds the API and UI Docker images and pushes them to Amazon ECR.

**deploy.sh**

Applies Terraform infrastructure changes and triggers ECS service redeployment.

---

# 📊 Observability

Brand Guardian AI includes observability components for monitoring application behavior.

## Technologies

- OpenTelemetry
- Logfire
- Azure Monitor integration
- Amazon CloudWatch

## Monitoring Areas

The observability configuration supports instrumentation and monitoring of:

- API requests
- HTTP activity
- Application errors
- Workflow execution
- Service performance

### Configuration Files

```text
backend/src/config/logfire_setup.py
backend/src/api/telemetry.py
```

### Logfire

Logfire is used for application instrumentation and observability.

### OpenTelemetry

OpenTelemetry provides a standardized framework for collecting telemetry.

### CloudWatch

CloudWatch supports centralized logging for AWS-hosted application services.

---

# ⭐ Engineering Highlights

## LLMOps Engineering

- LangGraph-based workflow orchestration
- Retrieval-Augmented Generation
- Regulatory document indexing
- Prompt engineering
- Structured LLM outputs
- Compliance reasoning
- Observability integration

## Computer Vision Engineering

- YOLO11n fine-tuning
- Multi-class logo detection
- OpenCV frame extraction
- Timestamped visual detections
- Bounding box extraction
- Visual evidence integration with LLM reasoning

## Machine Learning Engineering

- PyTorch model training
- Transfer learning
- Full fine-tuning
- LoRA experimentation
- Model evaluation
- Precision and recall analysis
- mAP benchmarking
- Inference performance comparison

## MLOps Engineering

- Docker containerization
- Reproducible dependency management
- CI/CD automation
- Infrastructure as Code
- Model artifact management
- Environment configuration

## Cloud Engineering

- AWS ECS Fargate
- Amazon ECR
- Amazon S3
- AWS IAM
- AWS Secrets Manager
- Application Load Balancer
- Terraform
- GitHub Actions OIDC

---

# 📸 Screenshots

## 1. Dataset Overview

Roboflow logo detection dataset containing 27 brand logo classes.

![Roboflow Dataset](docs/screenshots/roboflow_page.png)

---

## 2. Full Fine-Tuning Results

YOLO11n training curves showing model performance across training epochs.

![Full Fine-Tuning Results](docs/screenshots/training_results_full.png)

---

## 3. LoRA Training Results

Training curves from the LoRA-based adaptation experiment.

![LoRA Training Results](docs/screenshots/Lora_results_lora.png)

---

## 4. Video Processing Test

Sample video processing and visual detection results.

![Video Processing Test](docs/screenshots/sample_video_test.png)

---

## 5. Logo Detection Test

Fine-tuned YOLO11n model detecting logos in an image.

![Logo Detection Test](docs/screenshots/test_logo_detection.png)

---

## 6. API Terminal: Visual Detection

Backend terminal output showing visual detection results.

![API Visual Detection](docs/screenshots/visual_detections_terminal_1.png)

---

## 7. API Terminal: Compliance Audit

Backend output showing the integration of YOLO detections with Groq RAG compliance reasoning.

![API Compliance Audit](docs/screenshots/visual_detections_terminal_2.png)

---

## 8. Streamlit Visual Detection Dashboard

Streamlit interface displaying visual detections and compliance results.

![Streamlit Dashboard](docs/screenshots/visual_detections_streamlit.png)

---


# 🚀 Future Improvements

Potential enhancements include:

- [ ] Expand logo detection to additional brands
- [ ] Introduce automated compliance evaluation datasets
- [ ] Add model drift monitoring
- [ ] Improve OCR accuracy for complex document layouts
- [ ] Add confidence-based human review workflows
- [ ] Introduce policy version tracking
- [ ] Improve evidence traceability in compliance reports
- [ ] Add automated regression tests for compliance prompts
- [ ] Expand cloud monitoring dashboards
- [ ] Benchmark model performance across additional datasets
- [ ] Add production deployment verification and load testing
- [ ] Improve scalability of background audit processing

---

# 📄 License

This project is licensed under the MIT License.

---

# 👨‍💻 Author

**Faraz Gill**

GitHub: https://github.com/Faraz-Gill

Project Repository:

https://github.com/Faraz-Gill/Multimodel-LLMOPS-Project

---

## ⭐ Project Summary

Brand Guardian AI demonstrates the integration of multiple AI engineering disciplines into a unified compliance auditing platform.

The project brings together:

- **LLMOps:** LangGraph, RAG, LLM reasoning, and observability
- **Computer Vision:** Fine-tuned YOLO11n, OpenCV, and logo detection
- **Machine Learning:** PyTorch, transfer learning, and model evaluation
- **Backend Engineering:** FastAPI and asynchronous job tracking
- **Frontend Engineering:** Streamlit
- **MLOps:** Docker, dependency management, and CI/CD
- **Cloud Engineering:** AWS ECS Fargate, Terraform, ECR, S3, and IAM

The result is a modular, production-oriented multimodal compliance auditing system that combines textual, audio, and visual evidence with regulatory knowledge retrieval.

---

**Built with Python, LangGraph, Groq, ChromaDB, YOLO11, FastAPI, Streamlit, Docker, Terraform, and AWS.**