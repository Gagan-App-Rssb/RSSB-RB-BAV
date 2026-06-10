"""
styles.py — Centralized HTML/CSS/JS design injection for Streamlit UI.
Uses a professional light-blue accent theme.
"""

CUSTOM_CSS = """
<style>
/* ── Google Fonts ── */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

/* ── Root Variables ── */
:root {
    --bg-main:      #F8FAFC;
    --bg-card:      #FFFFFF;
    --bg-sidebar:   #1E293B;
    --accent:       #3B82F6;
    --accent-light: #DBEAFE;
    --accent-dark:  #1D4ED8;
    --success:      #10B981;
    --warning:      #F59E0B;
    --danger:       #EF4444;
    --text-primary: #1E293B;
    --text-secondary:#64748B;
    --border:       #E2E8F0;
    --shadow:       0 1px 3px rgba(0,0,0,0.08), 0 1px 2px rgba(0,0,0,0.04);
    --shadow-md:    0 4px 6px rgba(0,0,0,0.07), 0 2px 4px rgba(0,0,0,0.05);
    --radius:       10px;
    --font-main:    'Inter', sans-serif;
    --font-mono:    'JetBrains Mono', monospace;
}

/* ── Global Reset ── */
*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

html, body, [class*="css"] {
    font-family: var(--font-main) !important;
    background-color: var(--bg-main) !important;
    color: var(--text-primary) !important;
}

/* ── Hide Streamlit Branding ── */
#MainMenu, footer, header { visibility: hidden; }
.stDeployButton { display: none; }

/* ── Sidebar ── */
section[data-testid="stSidebar"] {
    background: var(--bg-sidebar) !important;
    border-right: none !important;
    padding-top: 0 !important;
}
section[data-testid="stSidebar"] * {
    color: #CBD5E1 !important;
}
section[data-testid="stSidebar"] .stRadio label {
    font-size: 0.88rem !important;
    font-weight: 500 !important;
    padding: 0.5rem 0.75rem !important;
    border-radius: 6px !important;
    transition: all 0.15s ease !important;
    cursor: pointer !important;
}
section[data-testid="stSidebar"] .stRadio label:hover {
    background: rgba(59,130,246,0.2) !important;
    color: #93C5FD !important;
}

/* ── Main Content Area ── */
.main .block-container {
    padding: 1.5rem 2rem 2rem !important;
    max-width: 1400px !important;
}

/* ── Page Header ── */
.page-header {
    background: linear-gradient(135deg, #1E293B 0%, #334155 100%);
    border-radius: var(--radius);
    padding: 1.25rem 1.75rem;
    margin-bottom: 1.5rem;
    display: flex;
    align-items: center;
    gap: 0.75rem;
}
.page-header h1 {
    color: #F1F5F9 !important;
    font-size: 1.35rem !important;
    font-weight: 600 !important;
    margin: 0 !important;
}
.page-header .subtitle {
    color: #94A3B8 !important;
    font-size: 0.8rem !important;
    margin-top: 0.2rem !important;
}
.page-header .icon {
    font-size: 1.6rem;
    line-height: 1;
}

/* ── KPI Cards ── */
.kpi-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 1rem;
    margin-bottom: 1.5rem;
}
.kpi-card {
    background: var(--bg-card);
    border-radius: var(--radius);
    padding: 1.25rem 1.5rem;
    border: 1px solid var(--border);
    box-shadow: var(--shadow);
    position: relative;
    overflow: hidden;
    transition: box-shadow 0.2s ease;
}
.kpi-card:hover { box-shadow: var(--shadow-md); }
.kpi-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0;
    width: 4px; height: 100%;
    background: var(--accent);
    border-radius: 4px 0 0 4px;
}
.kpi-card.success::before { background: var(--success); }
.kpi-card.warning::before { background: var(--warning); }
.kpi-card.danger::before  { background: var(--danger);  }
.kpi-label {
    font-size: 0.72rem;
    font-weight: 600;
    color: var(--text-secondary);
    text-transform: uppercase;
    letter-spacing: 0.06em;
    margin-bottom: 0.4rem;
}
.kpi-value {
    font-size: 1.9rem;
    font-weight: 700;
    color: var(--text-primary);
    line-height: 1.1;
    font-variant-numeric: tabular-nums;
}
.kpi-sub {
    font-size: 0.75rem;
    color: var(--text-secondary);
    margin-top: 0.3rem;
}
.kpi-icon {
    position: absolute;
    right: 1.25rem;
    top: 50%;
    transform: translateY(-50%);
    font-size: 2rem;
    opacity: 0.12;
}

/* ── Section Card ── */
.section-card {
    background: var(--bg-card);
    border-radius: var(--radius);
    border: 1px solid var(--border);
    box-shadow: var(--shadow);
    padding: 1.25rem 1.5rem;
    margin-bottom: 1.25rem;
}
.section-card h3 {
    font-size: 0.95rem !important;
    font-weight: 600 !important;
    color: var(--text-primary) !important;
    margin-bottom: 1rem !important;
    padding-bottom: 0.5rem !important;
    border-bottom: 1px solid var(--border) !important;
}

/* ── Badges ── */
.badge {
    display: inline-block;
    padding: 0.2rem 0.6rem;
    border-radius: 100px;
    font-size: 0.7rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.04em;
}
.badge-blue    { background: #DBEAFE; color: #1D4ED8; }
.badge-green   { background: #D1FAE5; color: #065F46; }
.badge-yellow  { background: #FEF3C7; color: #92400E; }
.badge-red     { background: #FEE2E2; color: #991B1B; }
.badge-gray    { background: #F1F5F9; color: #475569; }

/* ── Data Table ── */
.stDataFrame {
    border: 1px solid var(--border) !important;
    border-radius: var(--radius) !important;
    overflow: hidden !important;
}
.stDataFrame thead th {
    background: #F8FAFC !important;
    font-weight: 600 !important;
    font-size: 0.8rem !important;
    color: var(--text-secondary) !important;
    text-transform: uppercase !important;
    letter-spacing: 0.04em !important;
    border-bottom: 2px solid var(--border) !important;
}

/* ── Buttons ── */
.stButton > button {
    background: var(--accent) !important;
    color: white !important;
    border: none !important;
    border-radius: 7px !important;
    font-weight: 500 !important;
    font-size: 0.85rem !important;
    padding: 0.5rem 1.25rem !important;
    transition: all 0.15s ease !important;
    box-shadow: 0 1px 2px rgba(59,130,246,0.3) !important;
}
.stButton > button:hover {
    background: var(--accent-dark) !important;
    box-shadow: 0 4px 8px rgba(59,130,246,0.35) !important;
    transform: translateY(-1px) !important;
}
.stButton > button:active {
    transform: translateY(0) !important;
}

/* Download button */
.stDownloadButton > button {
    background: var(--success) !important;
    color: white !important;
    border: none !important;
    border-radius: 7px !important;
    font-weight: 500 !important;
}

/* ── Form Inputs ── */
.stTextInput > div > div > input,
.stNumberInput > div > div > input,
.stSelectbox > div > div > div,
.stTextArea > div > div > textarea {
    border-radius: 7px !important;
    border: 1px solid var(--border) !important;
    font-size: 0.88rem !important;
    background: var(--bg-card) !important;
    color: var(--text-primary) !important;
}
.stTextInput > div > div > input:focus,
.stNumberInput > div > div > input:focus,
.stTextArea > div > div > textarea:focus {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 3px rgba(59,130,246,0.15) !important;
}

/* ── Metric Widgets ── */
[data-testid="metric-container"] {
    background: var(--bg-card) !important;
    border: 1px solid var(--border) !important;
    border-radius: var(--radius) !important;
    padding: 1rem 1.25rem !important;
    box-shadow: var(--shadow) !important;
}
[data-testid="metric-container"] label {
    font-size: 0.72rem !important;
    font-weight: 600 !important;
    color: var(--text-secondary) !important;
    text-transform: uppercase !important;
    letter-spacing: 0.06em !important;
}
[data-testid="metric-container"] [data-testid="stMetricValue"] {
    font-size: 1.75rem !important;
    font-weight: 700 !important;
    color: var(--text-primary) !important;
}

/* ── Tabs ── */
.stTabs [data-baseweb="tab-list"] {
    background: transparent !important;
    gap: 0.25rem !important;
    border-bottom: 2px solid var(--border) !important;
}
.stTabs [data-baseweb="tab"] {
    background: transparent !important;
    border-radius: 6px 6px 0 0 !important;
    font-weight: 500 !important;
    font-size: 0.85rem !important;
    color: var(--text-secondary) !important;
    padding: 0.5rem 1rem !important;
}
.stTabs [aria-selected="true"] {
    color: var(--accent) !important;
    border-bottom: 2px solid var(--accent) !important;
    margin-bottom: -2px !important;
}

/* ── Alerts ── */
.stAlert {
    border-radius: var(--radius) !important;
    font-size: 0.87rem !important;
}

/* ── Divider ── */
hr {
    border: none !important;
    border-top: 1px solid var(--border) !important;
    margin: 1rem 0 !important;
}

/* ── Sidebar Brand Header ── */
.sidebar-brand {
    background: linear-gradient(135deg, #3B82F6 0%, #1D4ED8 100%);
    padding: 1.25rem 1rem;
    margin-bottom: 1rem;
    text-align: center;
}
.sidebar-brand .brand-name {
    font-size: 1.1rem;
    font-weight: 700;
    color: white !important;
    letter-spacing: 0.02em;
}
.sidebar-brand .brand-sub {
    font-size: 0.7rem;
    color: #BFDBFE !important;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    margin-top: 0.2rem;
}
.sidebar-brand .brand-icon {
    font-size: 2rem;
    margin-bottom: 0.25rem;
    display: block;
}

/* ── User Info Strip ── */
.user-strip {
    background: rgba(255,255,255,0.08);
    border-radius: 8px;
    padding: 0.6rem 0.9rem;
    margin: 0.5rem 1rem 1rem;
    border: 1px solid rgba(255,255,255,0.12);
}
.user-strip .user-name {
    font-size: 0.82rem;
    font-weight: 600;
    color: #F1F5F9 !important;
}
.user-strip .user-role {
    font-size: 0.7rem;
    color: #94A3B8 !important;
}

/* ── Low Stock Alert Row ── */
.low-stock-row { background: #FEF3C7 !important; }

/* ── Login Card ── */
.login-wrapper {
    display: flex;
    justify-content: center;
    align-items: center;
    min-height: 80vh;
}
.login-card {
    background: var(--bg-card);
    border-radius: 14px;
    padding: 2.5rem;
    width: 400px;
    box-shadow: 0 8px 30px rgba(0,0,0,0.1);
    border: 1px solid var(--border);
}
.login-card .logo {
    text-align: center;
    margin-bottom: 2rem;
}
.login-card .logo .icon {
    font-size: 3rem;
    display: block;
    margin-bottom: 0.5rem;
}
.login-card .logo h2 {
    font-size: 1.4rem !important;
    font-weight: 700 !important;
    color: var(--text-primary) !important;
}
.login-card .logo p {
    font-size: 0.8rem !important;
    color: var(--text-secondary) !important;
    margin-top: 0.25rem;
}

/* ── Responsive ── */
@media (max-width: 768px) {
    .kpi-grid { grid-template-columns: 1fr 1fr; }
    .main .block-container { padding: 1rem !important; }
}
@media (max-width: 480px) {
    .kpi-grid { grid-template-columns: 1fr; }
}
</style>
"""


def inject_css():
    import streamlit as st
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


def page_header(icon: str, title: str, subtitle: str = ""):
    import streamlit as st
    st.markdown(f"""
    <div class="page-header">
        <span class="icon">{icon}</span>
        <div>
            <h1>{title}</h1>
            {"<div class='subtitle'>" + subtitle + "</div>" if subtitle else ""}
        </div>
    </div>
    """, unsafe_allow_html=True)


def kpi_card(label: str, value, sub: str = "", variant: str = "", icon: str = ""):
    return f"""
    <div class="kpi-card {variant}">
        <div class="kpi-label">{label}</div>
        <div class="kpi-value">{value}</div>
        {"<div class='kpi-sub'>" + sub + "</div>" if sub else ""}
        {"<div class='kpi-icon'>" + icon + "</div>" if icon else ""}
    </div>
    """


def section_card_open(title: str = ""):
    header = f"<h3>{title}</h3>" if title else ""
    return f'<div class="section-card">{header}'


def section_card_close():
    return "</div>"


def sidebar_brand():
    import streamlit as st
    st.sidebar.markdown("""
    <div class="sidebar-brand">
        <span class="brand-icon">📦</span>
        <div class="brand-name">StockPro</div>
        <div class="brand-sub">Inventory System</div>
    </div>
    """, unsafe_allow_html=True)


def sidebar_user_strip(username: str, role: str):
    import streamlit as st
    role_display = "👑 Admin" if role == "admin" else "👤 User"
    st.sidebar.markdown(f"""
    <div class="user-strip">
        <div class="user-name">@{username}</div>
        <div class="user-role">{role_display}</div>
    </div>
    """, unsafe_allow_html=True)
