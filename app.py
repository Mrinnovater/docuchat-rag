import html
import os
import streamlit as st
from dotenv import load_dotenv
from rag_engine import (
    DocumentLimitError,
    MAX_FILE_SIZE_MB,
    MAX_PAGES,
    QuotaExhaustedError,
    ask_docuchat,
    index_pdf_bytes,
    index_sample_document,
    inspect_pdf_bytes,
)
from styles import (
    CUSTOM_CSS,
    create_dc_favicon,
    render_byok_disclaimer_html,
    render_empty_state_html,
    render_footer_html,
    render_hero_html,
    render_limit_error_html,
    render_quota_banner_html,
    render_ready_to_index_html,
    render_stats_html,
)

load_dotenv()

st.set_page_config(
    page_title="DocuChat AI | RAG Document Assistant",
    page_icon=create_dc_favicon(),
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

MAX_SESSION_QUESTIONS = 10
ADMIN_LINKEDIN_URL = "https://www.linkedin.com/in/ch-venkata-shiva-sri-976245296/"
ADMIN_PORTFOLIO_URL = "https://mrinnovater.github.io/chvenkatashivasri/homepage.html"


def get_default_api_key() -> str:
    try:
        secret_key = st.secrets.get("GEMINI_API_KEY", "")
        if secret_key:
            return secret_key
    except Exception:
        pass
    return os.getenv("GEMINI_API_KEY", "")


def init_session_state():
    defaults = {
        "vector_store": None,
        "doc_stats": None,
        "indexed_file_sig": None,
        "messages": [],
        "questions_used": 0,
        "quota_reason": None,
        "custom_api_key": "",
        "pending_prompt": None,
        "is_indexing": False,
        "indexing_target": None,
        "pending_file": None,
        "index_warning": None,
        "index_error": None,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def get_active_api_key():
    custom_key = st.session_state.custom_api_key.strip()
    if custom_key:
        return custom_key, True
    return get_default_api_key(), False


def queue_pdf_indexing(uploaded_file, pages: int, size_mb: float, api_key: str):
    if not api_key:
        st.session_state.index_error = (
            "API key is missing. Add GEMINI_API_KEY in .env or enter your own key in the sidebar."
        )
        return
    st.session_state.is_indexing = True
    st.session_state.indexing_target = "pdf"
    st.session_state.pending_file = {
        "name": uploaded_file.name,
        "size": uploaded_file.size,
        "bytes": uploaded_file.getvalue(),
        "pages": pages,
        "size_mb": size_mb,
    }
    st.session_state.index_warning = None
    st.session_state.index_error = None
    st.session_state.quota_reason = None
    st.rerun()


def queue_sample_indexing(api_key: str):
    if not api_key:
        st.session_state.index_error = (
            "API key is missing. Add GEMINI_API_KEY in .env or enter your own key in the sidebar."
        )
        return
    st.session_state.is_indexing = True
    st.session_state.indexing_target = "sample"
    st.session_state.pending_file = None
    st.session_state.index_warning = None
    st.session_state.index_error = None
    st.session_state.quota_reason = None
    st.rerun()


def execute_pending_indexing(api_key: str):
    target = st.session_state.indexing_target
    progress_bar = st.progress(0, text="Initializing indexing pipeline...")

    def on_progress(pct: float, msg: str):
        progress_bar.progress(min(max(pct, 0.0), 1.0), text=msg)

    try:
        if target == "pdf" and st.session_state.pending_file:
            pf = st.session_state.pending_file
            vs, stats = index_pdf_bytes(
                pf["bytes"],
                pf["name"],
                api_key,
                progress_callback=on_progress,
            )
            st.session_state.vector_store = vs
            st.session_state.doc_stats = stats
            st.session_state.indexed_file_sig = f"{pf['name']}:{pf['size']}"
            st.session_state.messages = []
        elif target == "sample":
            progress_bar.progress(0.35, text="Indexing built-in CS & RAG sample notes...")
            vs, stats = index_sample_document(api_key)
            progress_bar.progress(1.0, text="Sample notes ready!")
            st.session_state.vector_store = vs
            st.session_state.doc_stats = stats
            st.session_state.indexed_file_sig = "SAMPLE_NOTES"
            st.session_state.messages = []
    except DocumentLimitError as exc:
        st.session_state.index_warning = str(exc)
    except QuotaExhaustedError as exc:
        st.session_state.quota_reason = str(exc)
    except Exception as exc:
        st.session_state.index_error = f"Indexing failed: {exc}"
    finally:
        progress_bar.empty()
        st.session_state.is_indexing = False
        st.session_state.indexing_target = None
        st.session_state.pending_file = None

    st.rerun()


def render_sources(sources: list):
    if not sources:
        return
    with st.expander(f"View Retrieved Sources ({len(sources)} chunks)"):
        for src in sources:
            safe_snippet = html.escape(src["snippet"]).replace("\n", "<br/>")
            st.markdown(
                f"""
                <div class="source-card">
                    <div class="source-page">Chunk {src['chunk']} • Page {src['page']}</div>
                    <div>{safe_snippet}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )


def process_query(prompt: str, api_key: str, using_custom_key: bool):
    if not using_custom_key and st.session_state.questions_used >= MAX_SESSION_QUESTIONS:
        st.session_state.quota_reason = (
            f"You have reached the {MAX_SESSION_QUESTIONS}-query limit for this free demo session."
        )
        return

    st.session_state.messages.append({"role": "user", "content": prompt, "sources": []})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Searching vector index & generating grounded answer..."):
            try:
                result = ask_docuchat(st.session_state.vector_store, prompt, api_key, k=5)
                answer = result["answer"]
                sources = result["sources"]
                st.markdown(answer)
                render_sources(sources)
                st.session_state.messages.append(
                    {"role": "assistant", "content": answer, "sources": sources}
                )
                if not using_custom_key:
                    st.session_state.questions_used += 1
            except QuotaExhaustedError as exc:
                st.session_state.quota_reason = str(exc)
                st.rerun()
            except Exception as exc:
                error_msg = f"Something went wrong while generating the answer: {exc}"
                st.error(error_msg)
                st.session_state.messages.append(
                    {"role": "assistant", "content": error_msg, "sources": []}
                )


init_session_state()
active_api_key, using_custom_key = get_active_api_key()
is_indexing = st.session_state.is_indexing

with st.sidebar:
    st.markdown("### Document Workspace")
    st.caption(
        f"Ephemeral RAM Index • Limits: {MAX_FILE_SIZE_MB} MB & {MAX_PAGES} pages max (whichever is reached first)"
    )

    uploaded_file = st.file_uploader(
        "Upload a PDF document",
        type=["pdf"],
        disabled=is_indexing,
        help="Your PDF is indexed temporarily in memory for this session only.",
    )

    upload_sig = f"{uploaded_file.name}:{uploaded_file.size}" if uploaded_file is not None else None
    has_unindexed_upload = (uploaded_file is not None) and (upload_sig != st.session_state.indexed_file_sig)
    upload_check = (
        inspect_pdf_bytes(uploaded_file.getvalue())
        if (not is_indexing and has_unindexed_upload)
        else None
    )

    if is_indexing:
        st.button(
            "⏳ Indexing in Progress...",
            key="sidebar_indexing_locked",
            type="secondary",
            disabled=True,
            use_container_width=True,
        )
        st.caption("Please wait — indexing is paused briefly between batches if needed to respect API rate limits.")
    elif uploaded_file is None:
        st.button(
            "Upload a PDF First",
            key="sidebar_index_disabled",
            type="secondary",
            disabled=True,
            use_container_width=True,
        )
    elif has_unindexed_upload and not upload_check["valid"]:
        st.button(
            "✗ PDF Exceeds Limits",
            key="sidebar_index_invalid",
            type="secondary",
            disabled=True,
            use_container_width=True,
        )
    elif has_unindexed_upload:
        if st.button(
            "⚡ Index Uploaded PDF",
            key="sidebar_index_ready",
            type="primary",
            use_container_width=True,
        ):
            queue_pdf_indexing(
                uploaded_file,
                upload_check["pages"],
                upload_check["size_mb"],
                active_api_key,
            )
    else:
        st.button(
            "✓ PDF Indexed & Ready",
            key="sidebar_index_done",
            type="secondary",
            disabled=True,
            use_container_width=True,
        )

    st.markdown("---")
    st.markdown("### Instant Demo")
    sample_is_primary = (
        (not is_indexing)
        and (st.session_state.vector_store is None)
        and (not has_unindexed_upload)
    )
    if st.button(
        "⏳ Loading Sample..."
        if (is_indexing and st.session_state.indexing_target == "sample")
        else ("Load Built-In Sample Notes" if sample_is_primary else "Load Built-In Sample Notes"),
        key="sidebar_sample_btn",
        type="primary" if sample_is_primary else "secondary",
        disabled=is_indexing,
        use_container_width=True,
    ):
        queue_sample_indexing(active_api_key)

    if st.session_state.vector_store is not None:
        if st.button(
            "Clear Chat & Document",
            key="sidebar_clear_btn",
            type="secondary",
            disabled=is_indexing,
            use_container_width=True,
        ):
            st.session_state.vector_store = None
            st.session_state.doc_stats = None
            st.session_state.indexed_file_sig = None
            st.session_state.messages = []
            st.session_state.quota_reason = None
            st.session_state.index_warning = None
            st.session_state.index_error = None
            st.rerun()

    st.markdown("---")
    with st.expander("Use Your Own Gemini API Key"):
        st.markdown(render_byok_disclaimer_html(), unsafe_allow_html=True)
        user_key_draft = st.text_input(
            "Gemini API Key (Optional)",
            value=st.session_state.custom_api_key,
            type="password",
            placeholder="AIza...",
            disabled=is_indexing,
            help="Stored in ephemeral session memory only. Never saved to disk or database.",
        )
        byok_accepted = st.checkbox(
            "I confirm this is my own authorized key and I accept sole responsibility under Google's Terms of Service.",
            key="byok_terms_checkbox",
            disabled=is_indexing,
        )
        key_ready_to_apply = (
            (not is_indexing)
            and bool(user_key_draft.strip())
            and byok_accepted
            and (user_key_draft.strip() != st.session_state.custom_api_key.strip())
        )
        if st.button(
            "⚡ Apply API Key"
            if key_ready_to_apply
            else ("✓ Custom Key Active" if using_custom_key else "Enter Key & Accept Terms"),
            key="sidebar_apply_key_btn",
            type="primary" if key_ready_to_apply else "secondary",
            disabled=not key_ready_to_apply,
            use_container_width=True,
        ):
            st.session_state.custom_api_key = user_key_draft.strip()
            st.session_state.quota_reason = None
            st.rerun()

    st.markdown("---")
    st.caption("Built by **Ch Venkata Shiva Sri**")
    st.markdown(f"[LinkedIn]({ADMIN_LINKEDIN_URL}) • [Portfolio]({ADMIN_PORTFOLIO_URL})")

st.markdown(render_hero_html(), unsafe_allow_html=True)

if st.session_state.index_warning:
    st.warning(st.session_state.index_warning)

if st.session_state.index_error:
    st.error(st.session_state.index_error)

if st.session_state.quota_reason and not using_custom_key:
    st.markdown(
        render_quota_banner_html(
            st.session_state.quota_reason,
            ADMIN_LINKEDIN_URL,
            ADMIN_PORTFOLIO_URL,
        ),
        unsafe_allow_html=True,
    )

if is_indexing:
    if st.session_state.indexing_target == "pdf" and st.session_state.pending_file:
        pf = st.session_state.pending_file
        st.markdown(
            render_ready_to_index_html(
                html.escape(pf["name"]),
                pf["size_mb"],
                pf["pages"],
            ),
            unsafe_allow_html=True,
        )
    st.button(
        "⏳ Indexing Document — Please Wait...",
        key="main_indexing_locked_btn",
        type="secondary",
        disabled=True,
        use_container_width=True,
    )
    st.markdown(
        """
        <p style="font-size:0.86rem; color:#CBD5E1; text-align:center; margin-top:0.35rem; margin-bottom:0.85rem;">
            Your document is being processed in safe rate-limited batches. Larger text PDFs may briefly pause for a few seconds to protect free-tier API limits — please wait and avoid refreshing or clicking again.
        </p>
        """,
        unsafe_allow_html=True,
    )
    execute_pending_indexing(active_api_key)
elif has_unindexed_upload:
    if not upload_check["valid"]:
        st.markdown(
            render_limit_error_html(html.escape(uploaded_file.name), upload_check["error"]),
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            render_ready_to_index_html(
                html.escape(uploaded_file.name),
                upload_check["size_mb"],
                upload_check["pages"],
            ),
            unsafe_allow_html=True,
        )
        if st.button(
            f"⚡ Index '{uploaded_file.name}' & Start Chatting",
            key="main_index_ready_btn",
            type="primary",
            use_container_width=True,
        ):
            queue_pdf_indexing(
                uploaded_file,
                upload_check["pages"],
                upload_check["size_mb"],
                active_api_key,
            )
elif st.session_state.vector_store is None:
    st.markdown(render_empty_state_html(MAX_FILE_SIZE_MB, MAX_PAGES), unsafe_allow_html=True)
else:
    effective_max = 999 if using_custom_key else MAX_SESSION_QUESTIONS
    st.markdown(
        render_stats_html(
            st.session_state.doc_stats,
            st.session_state.questions_used,
            effective_max,
        ),
        unsafe_allow_html=True,
    )

    if not st.session_state.messages:
        is_sample = st.session_state.doc_stats["file_name"] == "CS_Fundamentals_and_RAG_Sample.pdf"
        suggestions = (
            [
                "What is MVCC and its golden rule?",
                "What are Coffman's 4 deadlock conditions?",
                "Who won the 2026 Cricket World Cup?",
            ]
            if is_sample
            else [
                "Summarize the main topics in this document.",
                "List the key definitions or concepts mentioned.",
                "What are the most important takeaways?",
            ]
        )
        cols = st.columns(len(suggestions))
        for idx, (col, suggestion) in enumerate(zip(cols, suggestions)):
            if col.button(suggestion, key=f"suggestion_btn_{idx}", type="secondary", use_container_width=True):
                st.session_state.pending_prompt = suggestion
                st.rerun()

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if msg["role"] == "assistant":
                render_sources(msg.get("sources", []))

    if st.session_state.pending_prompt:
        queued_prompt = st.session_state.pending_prompt
        st.session_state.pending_prompt = None
        process_query(queued_prompt, active_api_key, using_custom_key)
        st.rerun()

    quota_locked = (
        not using_custom_key
        and (
            st.session_state.questions_used >= MAX_SESSION_QUESTIONS
            or st.session_state.quota_reason is not None
        )
    )

    if not quota_locked:
        user_input = st.chat_input("Ask a question strictly based on your uploaded PDF...")
        if user_input:
            process_query(user_input, active_api_key, using_custom_key)
            st.rerun()

st.markdown(render_footer_html(), unsafe_allow_html=True)