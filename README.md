# 📄 DocuChat AI — Grounded PDF RAG Assistant

[![Live App](https://img.shields.io/badge/Live%20Demo-Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://docuchat-rag-miniproject-byshiva.streamlit.app)
[![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![LangChain](https://img.shields.io/badge/LangChain-RAG-1C3C3C?style=for-the-badge)](https://www.langchain.com/)
[![Gemini](https://img.shields.io/badge/Google-Gemini%20API-4285F4?style=for-the-badge&logo=google&logoColor=white)](https://ai.google.dev/)

Upload any PDF and chat strictly with its contents — backed by semantic embeddings, ephemeral in-memory FAISS search, and page-level source citations.

🔗 **Live Demo:** [docuchat-rag-miniproject-byshiva.streamlit.app](https://docuchat-rag-miniproject-byshiva.streamlit.app)

---

## Highlights
- **Strict Grounding & Citations:** Answers exclusively from retrieved PDF chunks with expandable page-number sources and anti-hallucination refusals.
- **Privacy-First Ephemeral Indexing:** Per-session in-memory FAISS vector store — uploaded PDFs are never persisted to disk or shared across users.
- **Multilingual-to-English Support:** Understands mixed-language notes and responds in clear English.
- **Production Guardrails:** Instant size/page validation (10 MB / 120 pages), batched embedding with automatic free-tier cooldown recovery, session query limits, and optional BYOK (Bring Your Own Key) mode.
- **1-Click Instant Demo:** Includes built-in CS & RAG sample notes for immediate testing.

## Tech Stack
| Layer | Tools |
| :--- | :--- |
| **UI** | Streamlit, Custom Glassmorphism CSS, Pillow |
| **RAG Pipeline** | LangChain, PyPDFLoader, RecursiveCharacterTextSplitter |
| **Vector Store** | FAISS (In-Memory, Session-Scoped) |
| **AI Models** | `models/gemini-embedding-001` & `gemini-3.5-flash-lite` |

## Run Locally
```bash
git clone [https://github.com/Mrinnovater/docuchat-rag.git](https://github.com/Mrinnovater/docuchat-rag.git)
cd docuchat-rag
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
