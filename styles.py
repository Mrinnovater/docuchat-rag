from PIL import Image, ImageDraw


def create_dc_favicon() -> Image.Image:
    size = 128
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    grad = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    grad_draw = ImageDraw.Draw(grad)

    for y in range(size):
        ratio = y / (size - 1)
        r = int(79 + (14 - 79) * ratio)
        g = int(70 + (165 - 70) * ratio)
        b = int(229 + (233 - 229) * ratio)
        grad_draw.line([(0, y), (size, y)], fill=(r, g, b, 255))

    mask = Image.new("L", (size, size), 0)
    mask_draw = ImageDraw.Draw(mask)
    mask_draw.rounded_rectangle([4, 4, size - 4, size - 4], radius=28, fill=255)
    img.paste(grad, (0, 0), mask)

    draw = ImageDraw.Draw(img)
    white = (255, 255, 255, 255)

    draw.rectangle([22, 34, 33, 94], fill=white)
    draw.rectangle([22, 34, 43, 45], fill=white)
    draw.rectangle([22, 83, 43, 94], fill=white)
    draw.arc([22, 34, 62, 94], start=-90, end=90, fill=white, width=11)

    draw.arc([68, 34, 110, 94], start=42, end=318, fill=white, width=11)

    return img.resize((64, 64), Image.Resampling.LANCZOS)


CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
    color: #F1F5F9;
}

.stApp {
    background-color: #141B2D;
    background-image:
        radial-gradient(circle at 18% 12%, rgba(99, 102, 241, 0.20), transparent 40%),
        radial-gradient(circle at 86% 82%, rgba(14, 165, 233, 0.16), transparent 42%),
        url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='320' height='320' viewBox='0 0 320 320'%3E%3Cg fill='none' stroke='%2394A3B8' stroke-opacity='0.09' stroke-width='1'%3E%3Cpath d='M36 52 L124 98 L216 58 L286 128 M124 98 L94 214 L208 242 L286 128 M216 58 L208 242 M36 52 L94 214'/%3E%3Crect x='146' y='136' width='34' height='42' rx='5' stroke='%2338BDF8' stroke-opacity='0.14'/%3E%3Cline x1='154' y1='149' x2='172' y2='149' stroke='%2338BDF8' stroke-opacity='0.14'/%3E%3Cline x1='154' y1='157' x2='172' y2='157' stroke='%2338BDF8' stroke-opacity='0.14'/%3E%3Cline x1='154' y1='165' x2='166' y2='165' stroke='%2338BDF8' stroke-opacity='0.14'/%3E%3C/g%3E%3Cg fill='%2338BDF8' fill-opacity='0.16'%3E%3Ccircle cx='36' cy='52' r='3'/%3E%3Ccircle cx='124' cy='98' r='3.5'/%3E%3Ccircle cx='216' cy='58' r='3'/%3E%3Ccircle cx='286' cy='128' r='3'/%3E%3Ccircle cx='94' cy='214' r='3'/%3E%3Ccircle cx='208' cy='242' r='3.5'/%3E%3C/g%3E%3C/svg%3E");
    background-attachment: fixed;
    color: #F8FAFC;
}

#MainMenu, footer, .stAppDeployButton, [data-testid="stAppDeployButton"], [data-testid="stDeployButton"] {
    visibility: hidden !important;
    display: none !important;
}

header[data-testid="stHeader"] {
    background: transparent;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #1A2338 0%, #131B2E 100%);
    border-right: 1px solid rgba(148, 163, 184, 0.22);
}

[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] p {
    color: #F1F5F9 !important;
}

[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {
    color: #CBD5E1 !important;
}

button[kind="primary"],
button[data-testid="stBaseButton-primary"] {
    background: linear-gradient(135deg, #059669 0%, #0284C7 100%) !important;
    border: 1px solid rgba(56, 189, 248, 0.5) !important;
    color: #FFFFFF !important;
    font-weight: 700 !important;
    border-radius: 10px !important;
    padding: 0.6rem 1rem !important;
    box-shadow: 0 4px 14px rgba(2, 132, 199, 0.28) !important;
    transition: all 0.2s ease !important;
}

button[kind="primary"]:hover,
button[data-testid="stBaseButton-primary"]:hover {
    background: linear-gradient(135deg, #047857 0%, #0369A1 100%) !important;
    transform: translateY(-1px);
    box-shadow: 0 6px 20px rgba(2, 132, 199, 0.4) !important;
}

button[kind="secondary"],
button[data-testid="stBaseButton-secondary"] {
    background: rgba(38, 51, 74, 0.88) !important;
    border: 1px solid rgba(148, 163, 184, 0.34) !important;
    color: #F1F5F9 !important;
    font-weight: 600 !important;
    border-radius: 10px !important;
    padding: 0.55rem 1rem !important;
    transition: all 0.2s ease !important;
}

button[kind="secondary"]:hover:not(:disabled),
button[data-testid="stBaseButton-secondary"]:hover:not(:disabled) {
    border-color: rgba(99, 102, 241, 0.75) !important;
    background: rgba(79, 70, 229, 0.32) !important;
    color: #FFFFFF !important;
    transform: translateY(-1px);
}

button:disabled {
    background: rgba(30, 41, 59, 0.65) !important;
    border: 1px solid rgba(100, 116, 139, 0.35) !important;
    color: #94A3B8 !important;
    cursor: not-allowed !important;
    box-shadow: none !important;
    opacity: 0.85 !important;
}

[data-testid="stFileUploader"] {
    background: rgba(30, 41, 59, 0.78);
    border: 1px dashed rgba(129, 140, 248, 0.55);
    border-radius: 14px;
    padding: 0.65rem;
}

[data-testid="stFileUploader"] small,
[data-testid="stFileUploader"] span {
    color: #E2E8F0 !important;
}

[data-testid="stChatInput"] {
    border: 1px solid rgba(56, 189, 248, 0.5) !important;
    border-radius: 14px !important;
    background: rgba(30, 41, 59, 0.92) !important;
}

.hero-card {
    background: linear-gradient(135deg, rgba(30, 41, 59, 0.92) 0%, rgba(39, 53, 77, 0.82) 100%);
    border: 1px solid rgba(148, 163, 184, 0.28);
    border-radius: 18px;
    padding: 1.5rem 1.8rem;
    margin-bottom: 1.25rem;
    backdrop-filter: blur(12px);
    box-shadow: 0 10px 28px rgba(0, 0, 0, 0.25);
}

.hero-badge {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    font-size: 0.74rem;
    font-weight: 700;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: #7DD3FC;
    background: rgba(14, 165, 233, 0.16);
    border: 1px solid rgba(125, 211, 252, 0.38);
    border-radius: 999px;
    padding: 0.26rem 0.8rem;
    margin-bottom: 0.65rem;
}

.hero-title {
    font-size: 2rem;
    font-weight: 800;
    margin: 0;
    color: #FFFFFF;
    letter-spacing: -0.02em;
}

.hero-subtitle {
    color: #E2E8F0;
    font-size: 0.96rem;
    line-height: 1.55;
    margin-top: 0.4rem;
    margin-bottom: 0;
}

.ready-card {
    background: linear-gradient(135deg, rgba(16, 85, 68, 0.42) 0%, rgba(30, 41, 59, 0.92) 100%);
    border: 1px solid rgba(52, 211, 153, 0.55);
    border-radius: 16px;
    padding: 1.35rem 1.55rem;
    margin-bottom: 1rem;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.2);
}

.ready-badge {
    display: inline-block;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.74rem;
    font-weight: 700;
    color: #6EE7B7;
    background: rgba(16, 185, 129, 0.2);
    border: 1px solid rgba(110, 231, 183, 0.4);
    border-radius: 999px;
    padding: 0.22rem 0.7rem;
    margin-bottom: 0.55rem;
}

.ready-title {
    font-size: 1.15rem;
    font-weight: 700;
    color: #FFFFFF;
    margin-bottom: 0.35rem;
}

.ready-desc {
    font-size: 0.94rem;
    color: #E2E8F0;
    line-height: 1.5;
    margin-bottom: 0;
}

.stats-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 0.8rem;
    margin-bottom: 1.15rem;
}

.stat-card {
    background: rgba(30, 41, 59, 0.9);
    border: 1px solid rgba(148, 163, 184, 0.26);
    border-radius: 14px;
    padding: 0.9rem 1.05rem;
}

.stat-label {
    font-size: 0.74rem;
    font-weight: 600;
    color: #CBD5E1;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    margin-bottom: 0.28rem;
}

.stat-value {
    font-size: 1.08rem;
    font-weight: 700;
    color: #FFFFFF;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}

.pipeline-row {
    display: flex;
    flex-wrap: wrap;
    gap: 0.5rem;
    margin: 0.45rem 0 1.1rem 0;
}

.pipe-pill {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.75rem;
    font-weight: 500;
    padding: 0.26rem 0.7rem;
    border-radius: 999px;
    background: rgba(16, 185, 129, 0.16);
    border: 1px solid rgba(110, 231, 183, 0.38);
    color: #A7F3D0;
}

[data-testid="stChatMessage"] {
    background: rgba(30, 41, 59, 0.88);
    border: 1px solid rgba(148, 163, 184, 0.24);
    border-radius: 16px;
    padding: 1.05rem 1.25rem;
    margin-bottom: 0.8rem;
    color: #F8FAFC;
}

.source-card {
    background: rgba(20, 27, 45, 0.92);
    border-left: 3px solid #38BDF8;
    border-radius: 8px;
    padding: 0.75rem 0.95rem;
    margin-bottom: 0.65rem;
    font-size: 0.87rem;
    line-height: 1.55;
    color: #E2E8F0;
}

.source-page {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.76rem;
    font-weight: 600;
    color: #7DD3FC;
    margin-bottom: 0.3rem;
}

.quota-card {
    background: linear-gradient(135deg, rgba(49, 46, 129, 0.6) 0%, rgba(30, 41, 59, 0.95) 100%);
    border: 1px solid rgba(251, 191, 36, 0.55);
    border-radius: 16px;
    padding: 1.4rem 1.55rem;
    margin: 1rem 0;
}

.quota-title {
    font-size: 1.1rem;
    font-weight: 700;
    color: #FDE68A;
    margin-bottom: 0.45rem;
}

.quota-body {
    font-size: 0.94rem;
    color: #F1F5F9;
    line-height: 1.6;
    margin-bottom: 1rem;
}

.quota-actions {
    display: flex;
    flex-wrap: wrap;
    gap: 0.65rem;
}

.quota-btn {
    display: inline-block;
    text-decoration: none !important;
    font-size: 0.86rem;
    font-weight: 600;
    padding: 0.52rem 1.05rem;
    border-radius: 10px;
    color: #FFFFFF !important;
    background: linear-gradient(135deg, #4F46E5 0%, #0284C7 100%);
}

.quota-btn-secondary {
    display: inline-block;
    text-decoration: none !important;
    font-size: 0.86rem;
    font-weight: 600;
    padding: 0.52rem 1.05rem;
    border-radius: 10px;
    color: #F1F5F9 !important;
    background: rgba(51, 65, 85, 0.85);
    border: 1px solid rgba(148, 163, 184, 0.4);
}

.empty-state {
    text-align: center;
    padding: 2.6rem 1.6rem;
    background: rgba(30, 41, 59, 0.84);
    border: 1px dashed rgba(148, 163, 184, 0.36);
    border-radius: 18px;
    margin-top: 0.5rem;
}

.empty-title {
    font-size: 1.24rem;
    font-weight: 700;
    color: #FFFFFF;
    margin-bottom: 0.5rem;
}

.empty-desc {
    font-size: 0.95rem;
    color: #E2E8F0;
    max-width: 580px;
    margin: 0 auto;
    line-height: 1.65;
}

@media (max-width: 768px) {
    .stats-grid {
        grid-template-columns: repeat(2, 1fr);
    }
}
.disclaimer-box {
    background: rgba(15, 23, 42, 0.78);
    border: 1px solid rgba(251, 191, 36, 0.35);
    border-left: 3px solid #F59E0B;
    border-radius: 10px;
    padding: 0.7rem 0.8rem;
    margin: 0.5rem 0 0.75rem 0;
    font-size: 0.77rem;
    line-height: 1.5;
    color: #E2E8F0;
}

.disclaimer-box strong {
    color: #FDE68A;
}

.app-footer {
    margin-top: 2rem;
    padding: 0.9rem 1.1rem;
    border-top: 1px solid rgba(148, 163, 184, 0.2);
    font-size: 0.78rem;
    line-height: 1.55;
    color: #CBD5E1;
    text-align: center;
}
</style>
"""


def render_hero_html() -> str:
    return """
    <div class="hero-card">
        <div class="hero-badge">RAG Architecture • FAISS + Gemini</div>
        <h1 class="hero-title">DocuChat AI</h1>
        <p class="hero-subtitle">
            Upload any PDF and chat strictly with your document. Powered by semantic embeddings,
            ephemeral in-memory vector search, and page-level source citations.
        </p>
    </div>
    """
def render_ready_to_index_html(file_name: str, size_mb: float, pages: int) -> str:
    return f"""
    <div class="ready-card">
        <div class="ready-badge">STEP 2 • READY TO INDEX</div>
        <div class="ready-title">{file_name} ({pages} pages • {size_mb:.2f} MB) verified!</div>
        <p class="ready-desc">
            Click the highlighted button below to split, embed, and index this PDF into memory. The chat window will unlock right after indexing finishes.
        </p>
    </div>
    """


def render_limit_error_html(file_name: str, error_msg: str) -> str:
    return f"""
    <div class="quota-card">
        <div class="quota-title">Upload Limit Exceeded — {file_name}</div>
        <div class="quota-body">
            {error_msg}<br/><br/>
            Please upload a smaller PDF within the supported limits, or click <strong>Load Built-In Sample Notes</strong> in the sidebar to test the app immediately.
        </div>
    </div>
    """


def render_stats_html(stats: dict, questions_used: int, max_questions: int) -> str:
    file_name = stats.get("file_name", "Document")
    pages = stats.get("pages", 0)
    chunks = stats.get("chunks", 0)
    remaining = max(0, max_questions - questions_used)
    return f"""
    <div class="stats-grid">
        <div class="stat-card">
            <div class="stat-label">Active Document</div>
            <div class="stat-value" title="{file_name}">{file_name}</div>
        </div>
        <div class="stat-card">
            <div class="stat-label">Pages Indexed</div>
            <div class="stat-value">{pages}</div>
        </div>
        <div class="stat-card">
            <div class="stat-label">Vector Chunks</div>
            <div class="stat-value">{chunks}</div>
        </div>
        <div class="stat-card">
            <div class="stat-label">Session Queries Left</div>
            <div class="stat-value">{remaining} / {max_questions}</div>
        </div>
    </div>
    <div class="pipeline-row">
        <span class="pipe-pill">1. PDF Loaded</span>
        <span class="pipe-pill">2. Split ({chunks} Chunks)</span>
        <span class="pipe-pill">3. Gemini Embeddings</span>
        <span class="pipe-pill">4. In-Memory FAISS Ready</span>
    </div>
    """


def render_quota_banner_html(reason: str, linkedin_url: str, portfolio_url: str) -> str:
    return f"""
    <div class="quota-card">
        <div class="quota-title">Free-Tier Demo Quota Reached</div>
        <div class="quota-body">
            {reason}<br/><br/>
            To keep this public portfolio demo fast and responsive without overloading shared storage or API limits,
            usage per session is capped. You can enter your own free Gemini API key in the sidebar to continue immediately,
            or reach out to the admin for extended access.
        </div>
        <div class="quota-actions">
            <a class="quota-btn" href="{linkedin_url}" target="_blank">Contact Admin on LinkedIn</a>
            <a class="quota-btn-secondary" href="{portfolio_url}" target="_blank">View Portfolio</a>
        </div>
    </div>
    """


def render_empty_state_html(max_mb: int, max_pages: int) -> str:
    return f"""
    <div class="empty-state">
        <div class="empty-title">Step 1: Choose a Document to Begin</div>
        <div class="empty-desc">
            Upload any PDF (up to {max_mb} MB / {max_pages} pages) from the left sidebar, or click
            <strong>Load Built-In Sample Notes</strong> to test semantic search, grounded English answers,
            and anti-hallucination guardrails right away.
        </div>
    </div>
    """

def render_byok_disclaimer_html() -> str:
    return """
    <div class="disclaimer-box">
        <strong>Use at Your Own Responsibility (BYOK Notice):</strong><br/>
        • Your API key is stored only in temporary browser session memory and is never saved, logged, or shared.<br/>
        • You must use your own authorized Google AI Studio key in full compliance with Google's API Terms of Service.<br/>
        • Do not create multiple or fake accounts to bypass provider rate limits. The app creator assumes no liability for third-party API usage, billing, or account restrictions.
    </div>
    """


def render_footer_html() -> str:
    return """
    <div class="app-footer">
        <strong>Disclaimer &amp; Privacy:</strong> DocuChat AI is an independent educational &amp; portfolio demonstration.
        Uploaded PDFs and optional user-supplied API keys exist strictly in ephemeral session RAM and are discarded when the session ends.
        Users are solely responsible for their uploaded content and compliance with third-party AI provider terms.
    </div>
    """