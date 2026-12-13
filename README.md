# Multimodel-LLMOPS-Project

Azure Multimodal Compliance Injection Engine
This project implements an automated Video Compliance QA Pipeline using LangGraph. It audits video content against regulatory standards by leveraging a RAG (Retrieval-Augmented Generation) architecture.

🚀 Project Overview
The system ingests unstructured video data, processes it through multimodal analysis, and detects regulatory violations using state-of-the-art LLMs. It is designed for production-grade observability and orchestration.

🛠️ Key Technical Stack
Orchestration: LangGraph for stateful, agentic workflows.
LLM & Reasoning: Azure OpenAI (GPT-4o) for synthesis and compliance auditing.
Knowledge Retrieval: Azure AI Search with Azure OpenAI Embeddings to retrieve compliance rules from PDF documentation.
Multimodal Ingestion: Azure Video Indexer.
Observability: LangSmith for granular workflow tracing and Azure Application Insights for real-time performance monitoring.
API Layer: FastAPI for high-performance backend serving.
🏗️ Architecture Components
Data Ingestion: Storage of video files in Azure Storage Accounts.
Indexing: Chunking and vectorizing PDF compliance documents to enable context-aware auditing.
Agentic Workflow:
Indexer Node: Extracts transcript and OCR text from the video.
Auditor Node: Compares extracted data against retrieved compliance rules to flag violations.
📋 Project Directory Structure
api/: FastAPI server and telemetry configurations.
graph/: Orchestration logic including nodes, state management, and workflow definitions.
services/: Specialized services like the Video Indexer.
data/: Compliance PDF rulebooks for RAG indexing.
📖 How it Works
Input: The user submits a video URL.
Multimodal Analysis: The system extracts audio and visual text data.
Deterministic Audit: LangGraph orchestrates the search for relevant rules and passes them to the LLM for violation detection.
Reporting: The system returns a structured JSON report containing categories, severity levels, and descriptions of any identified issues.


Project structure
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