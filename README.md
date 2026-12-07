# DocuChat AI — Grounded RAG Document Assistant

Upload any PDF and chat strictly with its contents using Retrieval-Augmented Generation (RAG), ephemeral in-memory FAISS vector search, and page-level source citations.

## Key Features
- **Grounded Q&A with Citations:** Answers strictly from uploaded PDF context with expandable page-number source chunks and anti-hallucination guardrails.
- **Multilingual-to-English Grounding:** Accurately interprets mixed-language/Tenglish notes and responds in clear English.
- **Ephemeral Session Storage:** Per-session in-memory FAISS indexing — uploaded PDFs are never persisted to disk or shared across users.
- **Production Guardrails:** Instant file-size (10 MB) and page-count (120 pages) validation, rate-limited batch embedding with auto-cooldown recovery, session query caps, and optional BYOK (Bring Your Own Key) support.
- **Instant Demo Mode:** Built-in sample CS & RAG notes for one-click testing without uploading a file.

## Tech Stack
- **Frontend:** Streamlit with custom dark glassmorphism CSS & dynamic state-aware controls
- **Orchestration:** LangChain (`PyPDFLoader`, `RecursiveCharacterTextSplitter`)
- **Vector Store:** FAISS (in-memory, session-scoped)
- **Models:** Google Gemini (`models/gemini-embedding-001` & `gemini-3.5-flash-lite`)

## Run Locally
```bash
git clone [https://github.com/Mrinnovater/docuchat-rag.git](https://github.com/Mrinnovater/docuchat-rag.git)
cd docuchat-rag
python -m venv venv
# Windows PowerShell:
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt