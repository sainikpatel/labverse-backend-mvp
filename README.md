<div align="center">

# 🔬 LabVerse
### AI-Powered Scientific Research Workspace & Literature Intelligence Platform

Transform unstructured research papers into structured scientific knowledge, automated literature reviews, and interactive research roadmaps.

[![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi)](https://fastapi.tiangolo.com)
[![React 19](https://img.shields.io/badge/React_19-20232A?style=for-the-badge&logo=react&logoColor=61DAFB)](https://react.dev)
[![Vite](https://img.shields.io/badge/Vite-646CFF?style=for-the-badge&logo=vite&logoColor=white)](https://vitejs.dev)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL_15-316192?style=for-the-badge&logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![pgvector](https://img.shields.io/badge/pgvector-Vector_Search-4169E1?style=for-the-badge)](https://github.com/pgvector/pgvector)
[![PyTorch](https://img.shields.io/badge/PyTorch-EE4C2C?style=for-the-badge&logo=pytorch&logoColor=white)](https://pytorch.org/)
[![Groq](https://img.shields.io/badge/Groq-LLaMA_3.1-F55036?style=for-the-badge)](https://groq.com/)
[![TailwindCSS](https://img.shields.io/badge/Tailwind_CSS-38B2AC?style=for-the-badge&logo=tailwind-css&logoColor=white)](https://tailwindcss.com/)
[![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://www.docker.com/)

<br/>

![LabVerse Interactive Demo](docs/screenshots/labverse-demo.gif)

*Live dynamic preview of LabVerse: Unified Project Workspaces, Command Palette, Semantic RAG Assistant, and Paper Ingestion.*

</div>

---

## 📑 Table of Contents

- [Overview](#-overview)
- [Key Features](#-key-features)
- [Keyboard Shortcuts](#-keyboard-shortcuts)
- [Visual Tour & Screenshots](#-visual-tour--screenshots)
- [System Architecture](#-system-architecture)
- [How It Was Built (Engineering Deep Dive)](#-how-it-was-built-engineering-deep-dive)
- [Database Schema](#-database-schema)
- [Tech Stack](#-tech-stack)
- [Local Setup & Quickstart](#-local-setup--quickstart)
  - [Prerequisites](#prerequisites)
  - [1. Clone & Services Setup](#1-clone--services-setup)
  - [2. Backend Setup](#2-backend-setup)
  - [3. Frontend Setup](#3-frontend-setup)
- [API Endpoints](#-api-endpoints)
- [License & Authors](#-license--authors)

---

## 🌟 Overview

Academic and scientific researchers routinely spend dozens of hours every week downloading hundreds of PDFs, manually parsing methodology sections, cross-referencing conflicting conclusions, and trying to discover unanswered research gaps.

**LabVerse** solves this bottleneck by building an end-to-end AI workspace that:
1. **Parses & Extracts**: Automatically ingests multi-column scientific PDFs and extracts structured methodology, hypotheses, sample sizes, and conclusions.
2. **Indexes Semantically**: Chunks documents and generates 384-dimensional dense vector embeddings stored in PostgreSQL with `pgvector`.
3. **Synthesizes & Detects Gaps**: Leverages ultra-fast LLaMA-3.1 inference via Groq to surface research themes, methodology limitations, literature reviews, and novel research proposals.
4. **Visualizes Knowledge**: Renders interactive node-link knowledge graphs of topics, papers, and open questions.

---

## ⚡ Key Features

- **📑 Multi-Source Paper Ingestion**: Drag-and-drop PDF upload with automated text extraction powered by `pdfplumber` and `GROBID`.
- **🧠 Structured Information Extraction**: AI automatically parses unstructured scientific papers into strict JSON schemas:
  - Hypotheses & Research Questions
  - Methods, Techniques & Computational Models
  - Sample Sizes & Experimental Conditions
  - Primary Findings & Limitations
- **💬 Semantic RAG Assistant**: In-context conversational AI grounded strictly in your project's uploaded papers with zero hallucination.
- **🔍 Research Gap Discovery**: Cross-analyzes papers to detect unexplored variables, conflicting experimental results, and untapped investigation areas.
- **📝 Automated Literature Reviews**: Generates cohesive, publication-style literature reviews complete with synthetic citations.
- **💡 One-Click Research Proposals**: Drafts structured research grant proposals and experimental plans based on identified gaps.
- **🗺️ Interactive Research Map**: Visual graph exploration powered by React Flow and Dagre for hierarchical knowledge clustering.
- **⌨️ Keyboard-First UX**: Universal Command Palette (`⌘ + K`) for instant navigation and actions.
- **🔐 Secure Multi-Tenant Authentication**: Complete JWT-based user authentication, password hashing with bcrypt, and isolated user workspaces.

---

## ⌨️ Keyboard Shortcuts

LabVerse is engineered for seamless, keyboard-driven productivity:

| Shortcut | Scope | Action |
| :--- | :--- | :--- |
| <kbd>⌘</kbd> + <kbd>K</kbd> *(Mac)* / <kbd>Ctrl</kbd> + <kbd>K</kbd> *(Win/Linux)* | Global | **Open Command Palette / Global Search** |
| <kbd>Escape</kbd> | Modal / Dialog | **Dismiss active modal or Command Palette** |
| <kbd>Enter</kbd> | AI Assistant | **Submit query to Research Assistant** |
| <kbd>Tab</kbd> / <kbd>Shift</kbd> + <kbd>Tab</kbd> | Forms / Inputs | **Navigate between form elements** |

---

## 📸 Visual Tour & Screenshots

### 1. Unified Research Workspace & Projects
Manage independent research initiatives, view active workspace goals, and access instant context cards.

![Projects Dashboard](docs/screenshots/01-projects.png)

---

### 2. Universal Command Palette (`⌘ + K`)
Instantly navigate between tools, search papers, trigger synthesis, or jump to settings without touching your mouse.

![Command Palette](docs/screenshots/07-command-palette.png)

---

### 3. Context-Aware AI Research Assistant
Ask complex questions about your literature base, compare experimental methodologies, and get grounded answers.

![AI Research Assistant](docs/screenshots/02-research-assistant.png)

---

### 4. Paper Library & PDF Ingestion Pipeline
Upload research papers, inspect extracted metadata, and manage vector indices for each document.

![Papers Library](docs/screenshots/03-papers-library.png)

---

### 5. Secure Authentication
JWT-based authentication with bcrypt encryption and session isolation.

![Login Page](docs/screenshots/00-login.png)

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    subgraph Client["Frontend (React 19 + Vite + TailwindCSS)"]
        UI["Modern UI / AppLayout"]
        CP["Command Palette (⌘K)"]
        RF["React Flow Graph Engine"]
        PC["ProjectContext & State"]
    end

    subgraph Gateway["API Layer (FastAPI)"]
        Auth["Auth Router (JWT / Bcrypt)"]
        Upload["Upload & Ingestion Router"]
        RAG["RAG & Chat Router (/api/ask)"]
        Proj["Project & Papers Routers"]
        Insights["Literature & Gap Routers"]
    end

    subgraph CoreServices["Backend Service Engine"]
        PDFExt["PDF Plumber / Grobid Client"]
        LLMExt["Groq LLM Structured Extractor"]
        Chunker["Sliding Window Chunker"]
        Embedder["Sentence-Transformers (all-MiniLM-L6-v2)"]
    end

    subgraph DataStore["Data & Vector Storage"]
        PG[(PostgreSQL 15)]
        PGV[("pgvector Extension (384d Vectors)")]
        Disk[("Local Storage /storage")]
    end

    UI --> Gateway
    Gateway --> CoreServices
    CoreServices --> DataStore
    CoreServices -->|"Prompt & Context"| Groq["Groq Cloud (LLaMA 3.1 8B Instant)"]
```

---

## 🔬 How It Was Built (Engineering Deep Dive)

### 1. Why FastAPI for the Backend?
Scientific PDF processing and LLM pipelines require high concurrency. FastAPI's native `asyncio` loop allows non-blocking execution while waiting on external LLM inferences (Groq API) and vector searches (`asyncpg`), guaranteeing high throughput without thread starvation.

### 2. Vector Search with `pgvector` vs. Separate Vector DB
Instead of introducing unnecessary operational complexity with a separate vector database (e.g. Pinecone or Milvus), LabVerse uses **`pgvector`** directly inside PostgreSQL.
- **Relational Integrity**: Vector embeddings are directly linked to foreign keys (`papers.id`, `projects.id`, `users.id`) with `ON DELETE CASCADE`.
- **Single Source of Truth**: User records, project metadata, and high-dimensional document vectors share the exact same ACID-compliant database.
- **Cosine Distance Search**:
  ```sql
  SELECT chunk_text, 1 - (embedding <=> :query_embedding) AS similarity
  FROM paper_chunks
  WHERE paper_id = :paper_id
  ORDER BY embedding <=> :query_embedding
  LIMIT 5;
  ```

### 3. Local Dense Vector Embeddings (`all-MiniLM-L6-v2`)
Chunk embeddings are generated locally using PyTorch and `sentence-transformers/all-MiniLM-L6-v2`:
- **Speed & Privacy**: 384-dimensional dense vectors calculated directly in-process with no third-party embedding API cost or rate limits.
- **Semantic Fidelity**: Optimized for semantic sentence search and cosine distance matching across technical literature.

### 4. Fast LLM Inference with Groq & LLaMA 3.1
Literature reviews and deep paper extractions often require processing thousands of context tokens. LabVerse integrates Groq’s LPU hardware executing `llama-3.1-8b-instant`, completing structured extraction and multi-paper synthesis in sub-second latency.

---

## 🗄️ Database Schema

The relational schema is defined with SQLAlchemy and automatically synced on server boot:

```
┌──────────────┐       ┌────────────────┐       ┌───────────────┐
│    users     │───<───│    projects    │───<───│    papers     │
├──────────────┤       ├────────────────┤       ├───────────────┤
│ id (PK)      │       │ id (PK)        │       │ id (PK)       │
│ email (UQ)   │       │ user_id (FK)   │       │ project_id(FK)│
│ password_hash│       │ title          │       │ title, authors│
│ created_at   │       │ description    │       │ embedding(384)│
└──────────────┘       │ research_goal  │       └───────┬───────┘
                       └────────────────┘               │
                                           ┌────────────┴────────────┐
                                           │                         │
                                ┌──────────▼──────────┐   ┌──────────▼──────────┐
                                │    paper_chunks     │   │   extracted_data    │
                                ├─────────────────────┤   ├─────────────────────┤
                                │ id (PK)             │   │ id (PK)             │
                                │ paper_id (FK)       │   │ paper_id (FK)       │
                                │ chunk_text (TEXT)   │   │ hypothesis (TEXT)   │
                                │ embedding (VEC 384) │   │ method_model (TEXT) │
                                │ page_start, page_end│   │ json_data (JSONB)   │
                                └─────────────────────┘   └─────────────────────┘
```

---

## 💻 Tech Stack

### Frontend
- **Framework**: React 19 + Vite
- **Styling**: TailwindCSS 3.4
- **Routing**: React Router DOM v7
- **Graph Visualization**: React Flow & Dagre
- **Data Charts**: Recharts & D3
- **Icons**: Lucide React

### Backend & AI
- **Framework**: FastAPI (Python 3.9+) & Uvicorn (ASGI)
- **ORM & Async DB**: SQLAlchemy 2.0 + asyncpg + greenlet
- **Vector Database**: PostgreSQL 15 with `pgvector`
- **Embedding Model**: `sentence-transformers` (`all-MiniLM-L6-v2`) via PyTorch
- **LLM Engine**: Groq Cloud SDK (`llama-3.1-8b-instant`)
- **PDF Extraction**: `pdfplumber`, `GROBID`, `pypdfium2`
- **Security**: Python-Jose (JWT), Passlib (Bcrypt)

---

## 🚀 Local Setup & Quickstart

### Prerequisites
- **Git**
- **Docker Desktop** (running)
- **Node.js 18+** & **npm**
- **Python 3.9+**

---

### 1. Clone & Services Setup

Clone both repositories side-by-side:
```bash
# Clone repositories
git clone https://github.com/sainikpatel/labverse-backend-mvp.git
git clone https://github.com/sainikpatel/labverse-frontend.git
```

Start the containerized PostgreSQL (with pgvector) and Grobid services:
```bash
cd labverse-backend-mvp
docker compose up -d
```

Verify containers are running:
```bash
docker compose ps
# Expected: labverse-backend-mvp-postgres-1 (port 5432) & grobid (port 8070)
```

---

### 2. Backend Setup

1. **Configure Environment**: Create `.env` inside `labverse-backend-mvp`:
   ```env
   DATABASE_URL=postgresql+asyncpg://labverse:labversepw@localhost:5432/labverse_db
   GROQ_API_KEY=your_groq_api_key_here
   UPLOAD_DIR=./storage
   JWT_SECRET_KEY=generate_a_secure_random_64_character_hex_string
   JWT_ALGORITHM=HS256
   ```

2. **Create Virtual Environment & Install Dependencies**:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

3. **Start Backend Server**:
   ```bash
   uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload --reload-dir app
   ```
   - Health Check: [http://localhost:8000/api/health](http://localhost:8000/api/health)
   - Interactive Swagger Docs: [http://localhost:8000/docs](http://localhost:8000/docs)

---

### 3. Frontend Setup

1. **Configure Environment**: Create `.env.local` inside `labverse-frontend`:
   ```env
   VITE_API_URL=http://localhost:8000
   ```

2. **Install & Run Dev Server**:
   ```bash
   cd ../labverse-frontend
   npm install
   npm run dev
   ```

Open your browser at **[http://localhost:5173](http://localhost:5173)** to start researching!

---

## 📡 API Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/api/auth/register` | Register a new researcher account |
| `POST` | `/api/auth/login` | Authenticate and retrieve JWT Bearer token |
| `GET` | `/api/projects/` | List projects for the authenticated user |
| `POST` | `/api/projects/` | Create a new research workspace project |
| `POST` | `/api/upload` | Upload PDF and trigger extraction pipeline |
| `GET` | `/api/papers` | Retrieve indexed papers and summaries |
| `POST` | `/api/ask` | Contextual RAG question answering |
| `GET` | `/api/semantic-search` | Cosine similarity vector search across chunks |
| `GET` | `/api/insights/` | Extract high-level themes, methods, and limitations |
| `POST` | `/api/literature-review/` | Synthesize multi-paper literature reviews |
| `POST` | `/api/research-gaps/` | Surface unanswered questions and research gaps |
| `POST` | `/api/research-proposal/`| Generate grant-ready research proposals |
| `GET` | `/api/health` | Service health status check |

---

## 📄 License & Authors

Crafted with dedication by **[Sainik Patel](https://github.com/sainikpatel)**.

Released under the **MIT License**. Free for research, personal, and commercial usage.
