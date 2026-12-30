import streamlit as st

NAVY = "#0C4A6E"
ACCENT = "#0284C7"
SKY_LIGHT = "#E0F2FE"
SOFT_BLUE = "#F0F9FF"


def _theme_tokens(theme: str) -> dict:
    if theme == "Dark":
        return {
            "app_bg": "linear-gradient(135deg, #0F172A 0%, #0C2540 50%, #0F172A 100%)",
            "surface": "#1E293B",
            "surface_grad": "linear-gradient(135deg, #1E293B 0%, #172554 100%)",
            "sidebar_bg": "linear-gradient(180deg, #0C4A6E 0%, #0F172A 100%)",
            "sidebar_text": "#F8FAFC",
            "sidebar_muted": "#CBD5E1",
            "text": "#F1F5F9",
            "heading": "#E0F2FE",
            "muted": "#94A3B8",
            "border": "#334155",
            "card_shadow": "0 4px 14px rgba(0, 0, 0, 0.28)",
            "accent_soft": "#0C4A6E",
            "accent_text": "#7DD3FC",
            "sec_btn_bg": "#1E293B",
            "sec_btn_text": "#7DD3FC",
            "sec_btn_border": "#0284C7",
            "sec_btn_hover": "#0C4A6E",
            "input_bg": "#1E293B",
            "input_text": "#F8FAFC",
        }
    # Light (default) & System — Sky Blue ↔ White Gradient
    return {
        "app_bg": "linear-gradient(135deg, #E0F2FE 0%, #F0F9FF 40%, #FFFFFF 100%)",
        "surface": "#FFFFFF",
        "surface_grad": "linear-gradient(135deg, #FFFFFF 0%, #E0F2FE 100%)",
        "sidebar_bg": "linear-gradient(180deg, #0369A1 0%, #0284C7 55%, #38BDF8 100%)",
        "sidebar_text": "#FFFFFF",
        "sidebar_muted": "#E0F2FE",
        "text": "#0F172A",
        "heading": "#0C4A6E",
        "muted": "#475569",
        "border": "#BAE6FD",
        "card_shadow": "0 4px 14px rgba(2, 132, 199, 0.08)",
        "accent_soft": "#E0F2FE",
        "accent_text": "#0369A1",
        "sec_btn_bg": "#FFFFFF",
        "sec_btn_text": "#0369A1",
        "sec_btn_border": "#7DD3FC",
        "sec_btn_hover": "#E0F2FE",
        "input_bg": "#FFFFFF",
        "input_text": "#0F172A",
    }


def apply_theme(theme: str = "Light") -> None:
    """Inject a crisp Sky Blue & White gradient healthcare theme with high contrast."""
    t = _theme_tokens(theme)

    st.markdown(
        f"""
        <style>
            /* App background gradient & base text */
            .stApp {{
                background: {t["app_bg"]};
                color: {t["text"]};
            }}
            header[data-testid="stHeader"] {{
                background: transparent;
            }}
            .stApp h1, .stApp h2, .stApp h3, .stApp h4 {{
                color: {t["heading"]};
            }}
            .stApp p, .stApp li, .stApp label {{
                color: {t["text"]};
            }}

            /* Sidebar gradient */
            section[data-testid="stSidebar"] {{
                background: {t["sidebar_bg"]};
                border-right: none;
                box-shadow: 2px 0 12px rgba(2, 132, 199, 0.12);
            }}
            section[data-testid="stSidebar"] h1,
            section[data-testid="stSidebar"] h2,
            section[data-testid="stSidebar"] h3,
            section[data-testid="stSidebar"] p,
            section[data-testid="stSidebar"] label,
            section[data-testid="stSidebar"] span,
            section[data-testid="stSidebar"] div[role="radiogroup"] label p {{
                color: {t["sidebar_text"]} !important;
            }}
            section[data-testid="stSidebar"] .sidebar-subtitle {{
                color: {t["sidebar_muted"]} !important;
                font-size: 0.85rem;
                margin-top: -0.5rem;
                margin-bottom: 1rem;
            }}

            /* Header banner card */
            .hq-header {{
                background: {t["surface_grad"]};
                border: 1px solid {t["border"]};
                border-left: 5px solid {ACCENT};
                border-radius: 14px;
                padding: 1.35rem 1.6rem;
                margin-bottom: 1.25rem;
                box-shadow: {t["card_shadow"]};
            }}
            .hq-header h1 {{
                margin: 0;
                font-size: 1.7rem;
                font-weight: 700;
                color: {t["heading"]} !important;
            }}
            .hq-header p {{
                margin: 0.35rem 0 0 0;
                color: {t["muted"]} !important;
                font-size: 0.95rem;
            }}

            /* KPI & content cards */
            .hq-card {{
                background: {t["surface"]};
                border: 1px solid {t["border"]};
                border-radius: 12px;
                padding: 1.05rem 1.2rem;
                margin-bottom: 0.9rem;
                box-shadow: {t["card_shadow"]};
                color: {t["text"]};
            }}
            .hq-kpi-label {{
                font-size: 0.78rem;
                font-weight: 700;
                text-transform: uppercase;
                letter-spacing: 0.05em;
                color: {t["muted"]};
                margin-bottom: 0.28rem;
            }}
            .hq-kpi-value {{
                font-size: 1.65rem;
                font-weight: 700;
                color: {t["accent_text"]};
                line-height: 1.2;
            }}
            .hq-kpi-sub {{
                font-size: 0.78rem;
                color: {t["muted"]};
                margin-top: 0.22rem;
            }}

            /* Status badge */
            .hq-status-badge {{
                display: inline-block;
                background: {t["accent_soft"]};
                color: {t["accent_text"]};
                border: 1px solid {t["border"]};
                border-radius: 999px;
                padding: 0.28rem 0.85rem;
                font-size: 0.8rem;
                font-weight: 600;
            }}

            /* Sidebar dataset status box */
            .hq-sidebar-status {{
                background: rgba(255, 255, 255, 0.16);
                border: 1px solid rgba(255, 255, 255, 0.30);
                border-radius: 10px;
                padding: 0.75rem 0.9rem;
                margin-top: 1.1rem;
                font-size: 0.82rem;
                color: {t["sidebar_text"]};
            }}
            .hq-sidebar-status strong {{
                color: #FFFFFF;
            }}
            .hq-sidebar-status small {{
                color: {t["sidebar_muted"]};
                display: block;
                margin-top: 0.2rem;
            }}

            /* Secondary buttons (white + sky border + sky-blue text) */
            div.stButton > button,
            button[data-testid="stBaseButton-secondary"] {{
                background: {t["sec_btn_bg"]} !important;
                color: {t["sec_btn_text"]} !important;
                border: 1.5px solid {t["sec_btn_border"]} !important;
                border-radius: 10px !important;
                font-weight: 600 !important;
                transition: all 0.15s ease;
            }}
            div.stButton > button p,
            button[data-testid="stBaseButton-secondary"] p {{
                color: {t["sec_btn_text"]} !important;
            }}
            div.stButton > button:hover,
            button[data-testid="stBaseButton-secondary"]:hover {{
                background: {t["sec_btn_hover"]} !important;
                border-color: {ACCENT} !important;
                color: {t["accent_text"]} !important;
            }}

            /* Primary buttons & Download buttons (sky-blue gradient + crisp white text) */
            div.stButton > button[kind="primary"],
            button[data-testid="stBaseButton-primary"],
            div.stDownloadButton > button {{
                background: linear-gradient(135deg, #0284C7 0%, #0EA5E9 100%) !important;
                color: #FFFFFF !important;
                border: none !important;
                border-radius: 10px !important;
                font-weight: 600 !important;
                box-shadow: 0 3px 10px rgba(2, 132, 199, 0.28) !important;
            }}
            div.stButton > button[kind="primary"] p,
            button[data-testid="stBaseButton-primary"] p,
            div.stDownloadButton > button p {{
                color: #FFFFFF !important;
            }}
            div.stButton > button[kind="primary"]:hover,
            button[data-testid="stBaseButton-primary"]:hover,
            div.stDownloadButton > button:hover {{
                background: linear-gradient(135deg, #0369A1 0%, #0284C7 100%) !important;
                box-shadow: 0 5px 14px rgba(2, 132, 199, 0.36) !important;
            }}

            /* File uploader dropzone */
            section[data-testid="stFileUploaderDropzone"] {{
                background: {t["surface"]} !important;
                border: 2px dashed {t["sec_btn_border"]} !important;
                border-radius: 12px !important;
                color: {t["text"]} !important;
            }}
            section[data-testid="stFileUploaderDropzone"] button {{
                background: {t["accent_soft"]} !important;
                color: {t["accent_text"]} !important;
                border: 1px solid {t["sec_btn_border"]} !important;
                border-radius: 8px !important;
                font-weight: 600 !important;
            }}

            /* Metric labels & values */
            div[data-testid="stMetric"] {{
                background: {t["surface"]};
                border: 1px solid {t["border"]};
                border-radius: 12px;
                padding: 0.75rem 1rem;
                box-shadow: {t["card_shadow"]};
            }}
            div[data-testid="stMetricLabel"] p {{
                color: {t["muted"]} !important;
                font-weight: 600;
            }}
            div[data-testid="stMetricValue"] {{
                color: {t["accent_text"]} !important;
            }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_page_header(title: str, subtitle: str) -> None:
    st.markdown(
        f"""
        <div class="hq-header">
            <h1>{title}</h1>
            <p>{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_card(label: str, value: str, sub: str = "") -> None:
    sub_html = f'<div class="hq-kpi-sub">{sub}</div>' if sub else ""
    st.markdown(
        f"""
        <div class="hq-card">
            <div class="hq-kpi-label">{label}</div>
            <div class="hq-kpi-value">{value}</div>
            {sub_html}
        </div>
        """,
        unsafe_allow_html=True,
    )
