import io
import os
import tempfile
import time
from pypdf import PdfReader
from langchain.chat_models import init_chat_model
from langchain_community.document_loaders import PyPDFLoader
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

MAX_FILE_SIZE_MB = 10
MAX_PAGES = 120
EMBEDDING_BATCH_SIZE = 25
EMBEDDING_MODEL = "models/gemini-embedding-001"
LLM_MODEL = "google_genai:gemini-3.5-flash-lite"

SAMPLE_DOCUMENT_PAGES = [
    (
        1,
        "Operating Systems & Concurrency Notes\n\n"
        "Process vs Thread: A Process is a program in execution with its own separate memory space "
        "(Code, Data, Heap, Stack). Context switching between processes is heavyweight. A Thread is "
        "a lightweight execution unit inside a process. Threads of the same process share Code, Data, "
        "Heap, and OS files, but each thread maintains its own private Stack and Registers (Program Counter).\n\n"
        "Deadlocks (Coffman's 4 Necessary Conditions): Deadlock occurs only when all four conditions hold "
        "simultaneously: 1. Mutual Exclusion, 2. Hold and Wait, 3. No Preemption, 4. Circular Wait. "
        "Banker's Algorithm is used for deadlock avoidance by checking safe states before allocation."
    ),
    (
        2,
        "Database Management Systems (DBMS) Notes\n\n"
        "MVCC (Multi-Version Concurrency Control): Used by PostgreSQL, Oracle, and MySQL InnoDB. "
        "Instead of locking rows during updates, MVCC maintains multiple snapshots (versions) of data. "
        "Analytical reads read an older consistent snapshot while OLTP writers create a new version. "
        "Golden Rule: Readers never block writers, and writers never block readers.\n\n"
        "ACID Properties: Atomicity (all or nothing, handled by recovery/transaction manager), "
        "Consistency (integrity constraints preserved), Isolation (concurrent transactions do not interfere, "
        "handled by concurrency control), Durability (committed changes survive crashes via Write-Ahead Logging)."
    ),
    (
        3,
        "Retrieval-Augmented Generation (RAG) Architecture\n\n"
        "RAG combines a vector retrieval system with a Large Language Model to answer questions strictly "
        "from custom documents. The Indexing pipeline has four stages: Load documents, Split into overlapping "
        "chunks, Generate semantic vector embeddings, and Store vectors in a searchable vector store like FAISS.\n\n"
        "At query time, the user's question is embedded and matched via Cosine Similarity to retrieve the "
        "top-k relevant chunks. Those chunks are injected into a grounded system prompt so the LLM generates "
        "accurate, verifiable answers with page citations and avoids hallucinations."
    ),
]


class QuotaExhaustedError(Exception):
    pass


class DocumentLimitError(Exception):
    pass


def is_quota_error(exc: Exception) -> bool:
    message = str(exc).lower()
    keywords = ["429", "resource_exhausted", "quota", "rate limit", "too many requests"]
    return any(word in message for word in keywords)


def extract_text(content) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = [
            block["text"]
            for block in content
            if isinstance(block, dict) and block.get("type") == "text"
        ]
        return "\n".join(parts) if parts else str(content)
    return str(content)


def inspect_pdf_bytes(file_bytes: bytes) -> dict:
    size_mb = round(len(file_bytes) / (1024 * 1024), 2)
    if size_mb > MAX_FILE_SIZE_MB:
        return {
            "valid": False,
            "pages": 0,
            "size_mb": size_mb,
            "error": f"File size ({size_mb:.2f} MB) exceeds the {MAX_FILE_SIZE_MB} MB limit.",
        }

    try:
        reader = PdfReader(io.BytesIO(file_bytes))
        page_count = len(reader.pages)
    except Exception:
        return {
            "valid": False,
            "pages": 0,
            "size_mb": size_mb,
            "error": "Could not read this PDF. Please ensure it is a valid, unencrypted PDF file.",
        }

    if page_count == 0:
        return {
            "valid": False,
            "pages": 0,
            "size_mb": size_mb,
            "error": "This PDF contains 0 readable pages.",
        }

    if page_count > MAX_PAGES:
        return {
            "valid": False,
            "pages": page_count,
            "size_mb": size_mb,
            "error": f"This PDF has {page_count} pages, which exceeds the {MAX_PAGES}-page limit.",
        }

    return {
        "valid": True,
        "pages": page_count,
        "size_mb": size_mb,
        "error": None,
    }


def get_embeddings(api_key: str):
    return GoogleGenerativeAIEmbeddings(
        model=EMBEDDING_MODEL,
        api_key=api_key,
    )


def build_faiss_in_batches(chunks: list, embeddings, progress_callback=None):
    total_chunks = len(chunks)
    total_batches = (total_chunks + EMBEDDING_BATCH_SIZE - 1) // EMBEDDING_BATCH_SIZE
    vector_store = None

    for batch_idx in range(total_batches):
        start = batch_idx * EMBEDDING_BATCH_SIZE
        end = min(start + EMBEDDING_BATCH_SIZE, total_chunks)
        batch = chunks[start:end]

        if progress_callback:
            progress_callback(
                batch_idx / total_batches,
                f"Embedding batch {batch_idx + 1} of {total_batches} ({end}/{total_chunks} chunks)...",
            )

        retries = 0
        while True:
            try:
                if vector_store is None:
                    vector_store = FAISS.from_documents(batch, embeddings)
                else:
                    vector_store.add_documents(batch)
                break
            except Exception as exc:
                if is_quota_error(exc) and retries < 2:
                    retries += 1
                    wait_seconds = 35
                    for sec_left in range(wait_seconds, 0, -1):
                        if progress_callback:
                            progress_callback(
                                batch_idx / total_batches,
                                f"Google free-tier cooldown — auto-resuming batch {batch_idx + 1}/{total_batches} in {sec_left}s...",
                            )
                        time.sleep(1)
                else:
                    raise

        if batch_idx < total_batches - 1:
            time.sleep(1.5)

    if progress_callback:
        progress_callback(1.0, "Vector index ready!")

    return vector_store

def index_pdf_bytes(file_bytes: bytes, file_name: str, api_key: str, progress_callback=None):
    check = inspect_pdf_bytes(file_bytes)
    if not check["valid"]:
        raise DocumentLimitError(check["error"])

    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
            tmp_file.write(file_bytes)
            tmp_path = tmp_file.name

        if progress_callback:
            progress_callback(0.05, "Extracting text from PDF pages...")

        loader = PyPDFLoader(tmp_path)
        docs = loader.load()

        non_empty_docs = [d for d in docs if d.page_content and d.page_content.strip()]
        if not non_empty_docs:
            raise DocumentLimitError(
                "No selectable text found. Scanned image-only PDFs are not supported in this demo."
            )

        for d in non_empty_docs:
            d.metadata["source_name"] = file_name

        splitter = RecursiveCharacterTextSplitter(
            chunk_size=1600,
            chunk_overlap=150,
        )
        chunks = splitter.split_documents(non_empty_docs)

        embeddings = get_embeddings(api_key)
        vector_store = build_faiss_in_batches(chunks, embeddings, progress_callback=progress_callback)

        stats = {
            "file_name": file_name,
            "pages": len(docs),
            "chunks": len(chunks),
            "size_mb": check["size_mb"],
        }
        return vector_store, stats

    except DocumentLimitError:
        raise
    except Exception as exc:
        if is_quota_error(exc):
            raise QuotaExhaustedError(
                "Google Gemini Embedding API free-tier quota (per-minute or daily limit) was reached while indexing."
            ) from exc
        raise
    finally:
        if tmp_path and os.path.exists(tmp_path):
            os.remove(tmp_path)


def index_sample_document(api_key: str):
    try:
        docs = [
            Document(
                page_content=text,
                metadata={"page": page_num - 1, "source_name": "CS_Fundamentals_and_RAG_Sample.pdf"},
            )
            for page_num, text in SAMPLE_DOCUMENT_PAGES
        ]

        splitter = RecursiveCharacterTextSplitter(
            chunk_size=1600,
            chunk_overlap=150,
        )
        chunks = splitter.split_documents(docs)

        embeddings = get_embeddings(api_key)
        vector_store = FAISS.from_documents(chunks, embeddings)

        stats = {
            "file_name": "CS_Fundamentals_and_RAG_Sample.pdf",
            "pages": len(docs),
            "chunks": len(chunks),
            "size_mb": 0.05,
        }
        return vector_store, stats
    except Exception as exc:
        if is_quota_error(exc):
            raise QuotaExhaustedError("API free-tier quota exceeded while indexing sample.") from exc
        raise


def ask_docuchat(vector_store, user_query: str, api_key: str, k: int = 5):
    try:
        retrieved_docs = vector_store.similarity_search(user_query, k=k)

        context_blocks = []
        sources = []
        for idx, doc in enumerate(retrieved_docs, start=1):
            page_num = int(doc.metadata.get("page", 0)) + 1
            snippet = doc.page_content.strip()
            context_blocks.append(f"[Chunk {idx} | Page {page_num}]\n{snippet}")
            sources.append(
                {
                    "chunk": idx,
                    "page": page_num,
                    "snippet": snippet,
                }
            )

        context_text = "\n\n".join(context_blocks)
        system_message = (
            "You are DocuChat, a precise AI document assistant. "
            "Answer the user's question strictly using ONLY the provided context below. "
            "Always write your entire response in clear, professional English, even if the "
            "uploaded document contains Telugu, Tenglish (Telugu written in English script), "
            "or any other language. Translate and explain the relevant concepts naturally in English. "
            "Format your response cleanly with concise headings or bullet points where helpful. "
            "If the answer is not present in the provided context, clearly say: "
            "'I could not find this information in the uploaded document.' "
            "Never fabricate facts outside the context.\n\n"
            f"Context:\n{context_text}"
        )

        model = init_chat_model(LLM_MODEL, api_key=api_key)
        messages = [
            {"role": "system", "content": system_message},
            {"role": "user", "content": user_query},
        ]
        response = model.invoke(messages)
        answer = extract_text(response.content)

        return {
            "answer": answer,
            "sources": sources,
        }
    except Exception as exc:
        if is_quota_error(exc):
            raise QuotaExhaustedError("API free-tier quota exceeded during answer generation.") from exc
        raise