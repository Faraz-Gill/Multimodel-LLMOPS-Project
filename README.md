# Azure Multimodal Compliance Injection Engine

An automated **Video Compliance QA Pipeline** built with **LangGraph**, **Azure OpenAI**, and **Azure AI Search**. The system audits video content against regulatory standards using a Retrieval-Augmented Generation (RAG) architecture and multimodal video analysis.

---

## 🚀 Project Overview

The Azure Multimodal Compliance Injection Engine is designed to automate compliance verification for video content. It combines multimodal data extraction, vector-based retrieval, and LLM-powered reasoning to identify violations against regulatory guidelines.

The pipeline ingests video content, extracts transcripts and visual text, retrieves relevant compliance rules from indexed regulatory documents, and generates structured audit reports highlighting potential violations.

### Key Capabilities

- Automated video compliance auditing
- Multimodal analysis using transcript and OCR extraction
- Retrieval-Augmented Generation (RAG)
- Agentic workflow orchestration with LangGraph
- Production-grade observability and tracing
- Structured compliance reporting

---

## 🛠️ Technology Stack

### Orchestration
- LangGraph

### LLM & Compliance Reasoning
- Azure OpenAI GPT-4o

### Knowledge Retrieval
- Azure AI Search
- Azure OpenAI Embeddings

### Multimodal Ingestion
- Azure Video Indexer

### Observability
- LangSmith
- Azure Application Insights

### Backend API
- FastAPI

---

## 🏗️ Architecture

```text
                    ┌──────────────────────┐
                    │ Regulatory PDFs      │
                    └──────────┬───────────┘
                               │
                               ▼
                    ┌──────────────────────┐
                    │ Document Indexing    │
                    │ Chunk + Embeddings   │
                    └──────────┬───────────┘
                               │
                               ▼
                    ┌──────────────────────┐
                    │ Azure AI Search      │
                    │ Vector Database      │
                    └──────────┬───────────┘
                               │
                               ▼
┌──────────────────────────────────────────────────────┐
│                  LangGraph Workflow                  │
│                                                      │
│  Indexer Node                                        │
│  • Transcript Extraction                             │
│  • OCR Extraction                                    │
│                                                      │
│                   ▼                                  │
│                                                      │
│  Auditor Node                                        │
│  • Retrieve Relevant Rules                           │
│  • Analyze Compliance Issues                         │
│  • Generate Structured Report                        │
└──────────────────────────────────────────────────────┘
                               │
                               ▼
                    ┌──────────────────────┐
                    │ Structured JSON      │
                    │ Compliance Report    │
                    └──────────────────────┘
```

---

## 📋 Project Structure

```text
ComplianceQAPI/
│
├── .venv/
│
├── backend/
│   │
│   ├── data/
│   │   ├── 1001a-influencer-guide-508_....pdf
│   │   └── youtube-ad-specs.pdf
│   │
│   ├── scripts/
│   │   └── index_documents.py
│   │
│   ├── src/
│   │   │
│   │   ├── api/
│   │   │   ├── server.py
│   │   │   └── telemetry.py
│   │   │
│   │   ├── graph/
│   │   │   ├── nodes.py
│   │   │   ├── state.py
│   │   │   └── workflow.py
│   │   │
│   │   └── services/
│   │       ├── __init__.py
│   │       └── video_indexer.py
│   │
│   └── tests/
│
├── .env
├── .gitignore
├── .python-version
├── libraries.txt
├── main.py
├── pyproject.toml
├── README.md
└── uv.lock
```

---

## 📂 Module Description

### api/

Contains the FastAPI backend and telemetry integration.

| File | Description |
|--------|------------|
| server.py | FastAPI application and API endpoints |
| telemetry.py | Azure Application Insights integration |

---

### graph/

Contains the LangGraph-based agent workflow.

| File | Description |
|--------|------------|
| nodes.py | Indexer and Auditor agent nodes |
| state.py | Graph state schema |
| workflow.py | Workflow orchestration |

---

### services/

Contains specialized processing services.

| File | Description |
|--------|------------|
| video_indexer.py | Video transcript and OCR processing |

---

### data/

Stores compliance and regulatory documents used for retrieval.

Examples:

- FTC Influencer Guidelines
- YouTube Advertising Policies
- Industry-specific compliance documents

---

### scripts/

Utility scripts used for indexing documents.

| File | Description |
|--------|------------|
| index_documents.py | Chunks and indexes PDF documents into Azure AI Search |

---

## 🔄 How the System Works

### Step 1: Submit Video

The user provides a video URL for compliance auditing.

```json
{
  "video_url": "https://example.com/video.mp4"
}
```

---

### Step 2: Multimodal Analysis

Azure Video Indexer extracts:

- Audio transcripts
- OCR text from frames
- Scene metadata

---

### Step 3: Compliance Rule Retrieval

The system:

1. Searches Azure AI Search
2. Retrieves the most relevant compliance rules
3. Provides context to the LLM

---

### Step 4: Compliance Audit

The LangGraph Auditor Node:

- Reviews video content
- Compares extracted content against retrieved regulations
- Detects violations
- Assigns severity levels

---

### Step 5: Generate Report

Example response:

```json
{
  "status": "completed",
  "violations": [
    {
      "category": "Advertising Disclosure",
      "severity": "High",
      "description": "Sponsored content disclosed improperly."
    },
    {
      "category": "User Claims",
      "severity": "Medium",
      "description": "Potential misleading product claims detected."
    }
  ]
}
```

---

## 📊 Workflow Components

### Indexer Node

Responsible for:

- Video transcription
- OCR extraction
- Metadata aggregation

Output:

```text
Transcript
+ OCR Text
+ Metadata
```

---

### Auditor Node

Responsible for:

- Compliance rule retrieval
- Regulatory comparison
- Violation detection
- Report generation

Output:

```text
Compliance Findings
+ Severity Levels
+ Remediation Notes
```

---

## 🔍 Observability

### LangSmith

Used for:

- Workflow tracing
- Prompt inspection
- Agent debugging
- Execution monitoring

### Azure Application Insights

Used for:

- Request monitoring
- API performance metrics
- Error tracking
- System diagnostics

---

## ⚙️ Installation

### Clone Repository

```bash
git clone https://github.com/yourusername/ComplianceQAPI.git
cd ComplianceQAPI
```

### Create Virtual Environment

```bash
python -m venv .venv
```

### Activate Environment

#### Windows

```bash
.venv\Scripts\activate
```

#### Linux/macOS

```bash
source .venv/bin/activate
```

### Install Dependencies

```bash
pip install -r libraries.txt
```

---

## 🔑 Environment Variables

Create a `.env` file:

```env
AZURE_OPENAI_API_KEY=
AZURE_OPENAI_ENDPOINT=

AZURE_SEARCH_ENDPOINT=
AZURE_SEARCH_API_KEY=
AZURE_SEARCH_INDEX=

AZURE_VIDEO_INDEXER_KEY=
AZURE_VIDEO_INDEXER_ACCOUNT_ID=

LANGSMITH_API_KEY=
LANGCHAIN_TRACING_V2=true

APPLICATIONINSIGHTS_CONNECTION_STRING=
```

---

## ▶️ Running the Application

Start the FastAPI server:

```bash
python main.py
```

or

```bash
uvicorn backend.src.api.server:app --reload
```

API Documentation:

```text
http://localhost:8000/docs
```

---

## 🎯 Future Enhancements

- Human-in-the-Loop compliance review
- Batch video auditing
- Compliance scorecards and dashboards
- Multi-language support
- Persistent audit history
- Real-time streaming compliance checks

---

## 📜 License

This project is intended for educational, research, and enterprise compliance automation use cases.

---

## 👨‍💻 Author

Built using:

- LangGraph
- Azure OpenAI
- Azure AI Search
- Azure Video Indexer
- FastAPI
- LangSmith
- Azure Application Insights