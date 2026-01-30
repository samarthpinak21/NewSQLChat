# Offline Text-to-SQL Chatbot

A production-ready, offline-capable chatbot that translates natural language into secure PostgreSQL queries.

## Features
- **Offline LLM**: Uses Ollama (sqlcoder-7b-2 or phi-3).
- **Secure**: Read-only DB access, strict SQL validation (no DML/DDL), and output limits.
- **RAG-enhanced**: Uses FAISS to retrieve relevant schema parts for large databases.
- **Self-Healing**: Automatically retries and corrects malformed SQL.
- **Modern UI**: Dark mode, glassmorphism design.

## Prerequisites
1.  **Python 3.10+**
2.  **PostgreSQL** (running locally or remotely)
3.  **Ollama** (running locally)
    - `ollama pull sqlcoder-7b-2` OR
    - `ollama pull phi-3-mini`

## Setup

1.  **Install Dependencies**
    ```bash
    python -m venv venv
    ./venv/Scripts/activate
    pip install -r requirements.txt
    ```

2.  **Configuration**
    Edit `backend/config.py` or set environment variables:
    - `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_NAME`
    - `OLLAMA_MODEL`

3.  **Initialize Schema & Embeddings**
    Run this once to index your database:
    ```bash
    python -m backend.schema_loader
    python -m backend.schema_embedder
    ```

## Running the App

1.  **Start the Backend**
    ```bash
    python -m backend.app
    ```

2.  **Access the UI**
    Open `http://localhost:5000` in your browser.

## Project Structure
- `backend/`: Flask API, LLM logic, SQL validation.
- `frontend/`: Static HTML/CSS/JS.
- `schema.json`: Cached database schema.
- `schema_index.faiss`: Vector store for RAG.
