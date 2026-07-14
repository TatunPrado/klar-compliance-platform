"""
Klar Compliance Platform - Main Application
Streamlit entry point for the compliance management platform.
"""
import sys
from pathlib import Path

APP_DIR = Path(__file__).resolve().parent / "App"
sys.path.insert(0, str(APP_DIR))

import streamlit as st
import json
import os
from datetime import datetime
from typing import Optional

from Shared.models import (
    ComplianceContext,
    CompanyProfile,
    ComplianceMaturity,
    RiskLevel,
    DueDiligenceResult,
    RiskItem,
    PolicyDocument,
    ProcedureDocument,
    CourseModule,
    EvidenceRecord,
    MonitoringAlert,
    AgentExecution,
    AgentStatus,
    DocumentType,
)
from Config.settings import config, ai_config

# ---------------------------------------------------------------------------
# Page Config
# ---------------------------------------------------------------------------

st.set_page_config(
    page_title="Klar Compliance Platform",
    page_icon="\U0001F6E1\uFE0F",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Custom CSS
# ---------------------------------------------------------------------------

CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=Outfit:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap');

:root {
    /* Klar Analytics Brand Palette */
    --blue-900: #0A2540;
    --blue-800: #134078;
    --blue-700: #1A5A9E;
    --blue-500: #3182CE;
    --blue-400: #63B3ED;
    --blue-200: #BEE3F8;
    --blue-100: #EBF4FF;
    --blue-50: #F5FAFF;
    --teal-500: #14B8A6;
    --teal-600: #0D9488;
    --amber-400: #FBBF24;
    --green-500: #10B981;
    --red-400: #F87171;
    --white: #FFFFFF;
    --gray-50: #F8F9FA;
    --gray-100: #F1F3F5;
    --gray-200: #E2E6EA;
    --gray-400: #9CA3AF;
    --gray-600: #4B5563;
    --gray-800: #1F2937;
    --gray-900: #111827;

    /* Semantic aliases */
    --primary: #134078;
    --primary-dark: #0A2540;
    --primary-light: #1A5A9E;
    --accent: #14B8A6;
    --accent-dark: #0D9488;
    --warning: #FBBF24;
    --danger: #F87171;
    --critical: #DC2626;
    --bg-main: #F5FAFF;
    --bg-card: #FFFFFF;
    --bg-card-hover: #F8F9FA;
    --text-primary: #1F2937;
    --text-secondary: #4B5563;
    --text-muted: #9CA3AF;
    --border: #E2E6EA;
    --border-light: #F1F3F5;
    --gradient-primary: linear-gradient(135deg, #134078 0%, #1A5A9E 100%);
    --gradient-accent: linear-gradient(135deg, #14B8A6 0%, #3182CE 100%);
    --gradient-hero: linear-gradient(135deg, #0A2540 0%, #134078 50%, #1A5A9E 100%);
    --shadow-sm: 0 1px 2px rgba(10,37,64,0.06);
    --shadow-md: 0 4px 8px rgba(10,37,64,0.08);
    --shadow-lg: 0 10px 20px rgba(10,37,64,0.12);
    --radius: 12px;
    --radius-sm: 8px;
    --radius-lg: 16px;
}

.stApp {
    background-color: var(--bg-main);
    color: var(--text-primary);
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
}

section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0A2540 0%, #134078 100%);
    border-right: 1px solid rgba(255,255,255,0.1);
}

section[data-testid="stSidebar"] .stMarkdown p,
section[data-testid="stSidebar"] .stMarkdown h1,
section[data-testid="stSidebar"] .stMarkdown h2,
section[data-testid="stSidebar"] .stMarkdown h3 {
    color: #FFFFFF !important;
}

.sidebar-brand {
    text-align: center;
    padding: 24px 10px 20px;
    border-bottom: 1px solid rgba(255,255,255,0.15);
    margin-bottom: 16px;
}

.sidebar-brand h1 {
    font-family: 'Outfit', sans-serif;
    font-size: 1.5rem;
    font-weight: 800;
    color: #FFFFFF !important;
    margin: 0;
    letter-spacing: -0.02em;
}

.sidebar-brand .klar-accent {
    color: #14B8A6;
}

.sidebar-brand p {
    color: rgba(255,255,255,0.6);
    font-size: 0.7rem;
    margin: 6px 0 0 0;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    font-weight: 500;
}

.sidebar-brand .tagline {
    color: rgba(255,255,255,0.45);
    font-size: 0.65rem;
    font-style: italic;
    margin: 8px 0 0 0;
    letter-spacing: 0.02em;
    text-transform: none;
}

.metric-card {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 20px 24px;
    transition: all 0.2s ease;
    position: relative;
    overflow: hidden;
    box-shadow: var(--shadow-sm);
}

.metric-card:hover {
    border-color: var(--blue-400);
    box-shadow: var(--shadow-md);
    transform: translateY(-1px);
}

.metric-card::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 3px;
    background: var(--gradient-primary);
}

.metric-card.accent::before { background: var(--gradient-accent); }
.metric-card.warning::before { background: linear-gradient(135deg, #FBBF24 0%, #F59E0B 100%); }
.metric-card.danger::before { background: linear-gradient(135deg, #F87171 0%, #EF4444 100%); }

.metric-label {
    color: var(--gray-400);
    font-size: 0.7rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    margin-bottom: 8px;
}

.metric-value {
    font-family: 'Outfit', sans-serif;
    font-size: 2rem;
    font-weight: 700;
    color: var(--blue-800);
    line-height: 1;
    margin-bottom: 4px;
}

.metric-sub {
    color: var(--gray-600);
    font-size: 0.8rem;
}

.section-header {
    color: var(--blue-900);
    font-family: 'Outfit', sans-serif;
    font-weight: 700;
    font-size: 1.5rem;
    margin: 24px 0 16px 0;
    padding-bottom: 8px;
    border-bottom: 2px solid var(--blue-200);
}

.stButton > button {
    background: var(--gradient-primary);
    color: white;
    border: none;
    border-radius: var(--radius-sm);
    padding: 10px 24px;
    font-weight: 600;
    font-family: 'Inter', sans-serif;
    transition: all 0.2s ease;
    letter-spacing: 0.01em;
}

.stButton > button:hover {
    box-shadow: 0 4px 12px rgba(19, 64, 120, 0.35);
    transform: translateY(-1px);
}

.stButton > button:active {
    transform: translateY(0);
}

div[data-testid="stMetric"] {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 16px 20px;
    box-shadow: var(--shadow-sm);
}

div[data-testid="stMetric"] label {
    color: var(--gray-400) !important;
    font-size: 0.7rem !important;
    text-transform: uppercase !important;
    letter-spacing: 0.08em !important;
    font-weight: 600 !important;
}

div[data-testid="stMetric"] div[data-testid="stMetricValue"] {
    color: var(--blue-800) !important;
    font-family: 'Outfit', sans-serif !important;
    font-weight: 700 !important;
}

.alert-card {
    padding: 12px 16px;
    border-radius: var(--radius-sm);
    margin-bottom: 8px;
    border-left: 4px solid;
    background: var(--bg-card);
}

.alert-critica { border-color: var(--critical); background: rgba(220,38,38,0.06); }
.alert-alta { border-color: var(--red-400); background: rgba(248,113,113,0.06); }
.alert-media { border-color: var(--amber-400); background: rgba(251,191,36,0.08); }
.alert-baja { border-color: var(--green-500); background: rgba(16,185,129,0.06); }

.progress-bar {
    background: var(--gray-100);
    border-radius: 20px;
    overflow: hidden;
    height: 8px;
    margin: 8px 0;
}

.progress-fill {
    height: 100%;
    border-radius: 20px;
    transition: width 0.5s ease;
    background: var(--gradient-primary);
}

.tab-container [data-baseweb="tab-list"] {
    gap: 4px;
    background: var(--gray-100);
    border-radius: var(--radius-sm);
    padding: 4px;
}

.tab-container [data-baseweb="tab"] {
    border-radius: 6px;
    color: var(--gray-600);
    font-weight: 500;
}

.tab-container [aria-selected="true"] {
    background: var(--primary) !important;
    color: white !important;
}

.stSelectbox, .stTextInput, .stNumberInput, .stTextArea {
    border-radius: var(--radius-sm);
}

.stSelectbox > div > div,
.stTextInput > div > div > input,
.stNumberInput > div > div > input,
.stTextArea > div > div > textarea {
    background-color: var(--bg-card) !important;
    color: var(--text-primary) !important;
    border-color: var(--gray-200) !important;
    border-radius: var(--radius-sm) !important;
}

.stDataFrame {
    border-radius: var(--radius);
    overflow: hidden;
    box-shadow: var(--shadow-sm);
}

.stDownloadButton > button {
    background: linear-gradient(135deg, #14B8A6 0%, #134078 100%) !important;
}

.footer {
    text-align: center;
    padding: 24px;
    color: var(--gray-400);
    font-size: 0.75rem;
    border-top: 1px solid var(--gray-100);
    margin-top: 40px;
}

.footer strong {
    color: var(--blue-800);
}

.risk-badge {
    display: inline-block;
    padding: 3px 10px;
    border-radius: 20px;
    font-size: 0.7rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.05em;
}

.badge-critica { background: rgba(220,38,38,0.1); color: #DC2626; }
.badge-alta { background: rgba(248,113,113,0.1); color: #EF4444; }
.badge-media { background: rgba(251,191,36,0.12); color: #D97706; }
.badge-baja { background: rgba(16,185,129,0.1); color: #059669; }

.doc-card {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 16px 20px;
    margin-bottom: 12px;
    transition: all 0.2s ease;
    box-shadow: var(--shadow-sm);
}

.doc-card:hover {
    border-color: var(--blue-400);
    box-shadow: var(--shadow-md);
}

.progress-maturity {
    display: flex;
    gap: 4px;
    margin: 8px 0;
}

.maturity-dot {
    width: 20px;
    height: 20px;
    border-radius: 50%;
    background: var(--gray-200);
}

.maturity-dot.active {
    background: var(--teal-500);
    box-shadow: 0 0 8px rgba(20,184,166,0.4);
}

/* Klar Analytics brand hero section */
.hero-section {
    background: var(--gradient-hero);
    border-radius: var(--radius-lg);
    padding: 40px;
    margin-bottom: 24px;
    color: white;
}

.hero-section h1 {
    font-family: 'Outfit', sans-serif;
    font-weight: 800;
    font-size: 2rem;
    margin: 0 0 8px 0;
}

.hero-section .klar-accent {
    color: var(--teal-500);
}

.hero-section p {
    color: rgba(255,255,255,0.7);
    font-size: 0.95rem;
    margin: 0;
}

/* KPI cards specific styling */
.kpi-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
    gap: 16px;
    margin: 16px 0;
}

/* Agent status indicators */
.agent-status-running {
    color: var(--blue-500);
    font-weight: 600;
}

.agent-status-completed {
    color: var(--green-500);
    font-weight: 600;
}

.agent-status-pending {
    color: var(--gray-400);
    font-weight: 600;
}

/* Compliance score gauge */
.score-gauge {
    text-align: center;
    padding: 24px;
}

.score-gauge .score-value {
    font-family: 'Outfit', sans-serif;
    font-size: 3.5rem;
    font-weight: 800;
    color: var(--blue-800);
    line-height: 1;
}

.score-gauge .score-label {
    color: var(--gray-400);
    font-size: 0.8rem;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    margin-top: 8px;
}

/* Brand-consistent tables */
.stDataFrame table {
    border-radius: var(--radius);
    overflow: hidden;
}
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Config helpers
# ---------------------------------------------------------------------------

CONFIG_DIR = Path.home() / ".klarcompliance"
CONFIG_FILE = CONFIG_DIR / "config.json"


def load_config() -> dict:
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    if CONFIG_FILE.exists():
        try:
            return json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
        except Exception:
            return {}
    return {}


def save_config(data: dict):
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    CONFIG_FILE.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


# ---------------------------------------------------------------------------
# Lazy imports for heavy modules
# ---------------------------------------------------------------------------

@st.cache_resource
def get_database():
    from Database.database import DatabaseManager
    db = DatabaseManager()
    db.create_tables()
    return db


@st.cache_resource
def get_client_manager():
    from Clients.client_manager import ClientManager
    return ClientManager(db=get_database())


@st.cache_resource
def get_risk_engine():
    from RiskEngine import RiskCatalog, RiskCalculator, HeatMapGenerator
    return {
        "catalog": RiskCatalog(),
        "calculator": RiskCalculator(),
        "heat_map": HeatMapGenerator(),
    }


@st.cache_resource
def get_knowledge_engine():
    from Knowledge.compliance_knowledge import ComplianceKnowledgeEngine
    return ComplianceKnowledgeEngine()


@st.cache_resource
def get_document_generator():
    from Outputs.document_generator import (
        generate_policy_html, generate_code_of_ethics_html,
        generate_procedure_html, generate_training_html,
        generate_word_doc, generate_policy_word,
        generate_code_of_ethics_word, generate_procedure_word,
        generate_training_word, generate_risk_matrix_html,
        generate_compliance_report_html,
    )
    return {
        "policy_html": generate_policy_html,
        "ethics_html": generate_code_of_ethics_html,
        "procedure_html": generate_procedure_html,
        "training_html": generate_training_html,
        "word_doc": generate_word_doc,
        "policy_word": generate_policy_word,
        "ethics_word": generate_code_of_ethics_word,
        "procedure_word": generate_procedure_word,
        "training_word": generate_training_word,
        "risk_matrix_html": generate_risk_matrix_html,
        "compliance_report_html": generate_compliance_report_html,
    }


@st.cache_resource
def get_report_generator():
    from Outputs.report_generator import ReportGenerator
    return ReportGenerator


# ---------------------------------------------------------------------------
# Session state initialization
# ---------------------------------------------------------------------------

def init_session_state():
    defaults = {
        "current_client_id": None,
        "compliance_context": None,
        "app_phase": "home",
        "api_key": "",
        "gemini_configured": False,
        "agent_results": {},
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


init_session_state()

# Load saved API key
saved_config = load_config()
if saved_config.get("gemini_api_key") and not st.session_state.api_key:
    st.session_state.api_key = saved_config["gemini_api_key"]
    os.environ["GEMINI_API_KEY"] = saved_config["gemini_api_key"]
    st.session_state.gemini_configured = True


# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------

def render_sidebar():
    with st.sidebar:
        st.markdown("""
        <div class="sidebar-brand">
            <h1><span class="klar-accent">Klar</span> Compliance</h1>
            <p>Plataforma de Compliance</p>
            <p class="tagline">La vision clara que tu PYME necesita</p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("### \U0001F3E2 Cliente Actual")
        cm = get_client_manager()
        clients = cm.list_clients()

        if clients:
            client_names = {c["razon_social"]: c["id"] for c in clients}
            selected = st.selectbox(
                "Seleccionar cliente",
                options=list(client_names.keys()),
                index=0,
                key="sidebar_client_select",
                label_visibility="collapsed",
            )
            if selected:
                new_id = client_names[selected]
                if st.session_state.current_client_id != new_id:
                    st.session_state.current_client_id = new_id
                    ctx = cm.get_client_context(new_id)
                    st.session_state.compliance_context = ctx
        else:
            st.info("No hay clientes registrados")

        st.markdown("---")

        st.markdown("### \U0001F50C API Key")
        api_key = st.text_input(
            "Gemini API Key",
            value=st.session_state.api_key,
            type="password",
            placeholder="AIza...",
            help="Ingrese su API key de Google Gemini",
        )
        if api_key != st.session_state.api_key:
            st.session_state.api_key = api_key
            if api_key:
                os.environ["GEMINI_API_KEY"] = api_key
                st.session_state.gemini_configured = True
                save_config({"gemini_api_key": api_key})
                st.success("API key configurada")
            else:
                st.session_state.gemini_configured = False

        if st.session_state.gemini_configured:
            st.markdown(
                '<span style="color:#14B8A6;font-size:0.8rem;font-weight:500">● Gemini conectado</span>',
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                '<span style="color:#F87171;font-size:0.8rem;font-weight:500">● Gemini sin configurar</span>',
                unsafe_allow_html=True,
            )

        st.markdown("---")

        st.markdown("### \U0001F4CB Navegacion")
        pages = {
            "\U0001F3E0 Dashboard": "home",
            "\U0001F465 Gestion de Clientes": "clients",
            "\U0001F50D Due Diligence": "due_diligence",
            "\U0001F3AF Evaluacion Compliance": "assessment",
            "\u26A0\uFE0F Matriz de Riesgos": "risk_matrix",
            "\U0001F4C4 Documentos": "documents",
            "\U0001F393 Capacitacion": "training",
            "\U0001F4CA Evidencia y Monitoreo": "evidence_monitoring",
            "\U0001F4D1 Reportes": "reports",
        }

        for label, page_id in pages.items():
            is_active = st.session_state.app_phase == page_id
            btn_class = "active" if is_active else ""
            if st.button(
                label,
                key=f"nav_{page_id}",
                use_container_width=True,
                type="primary" if is_active else "secondary",
            ):
                st.session_state.app_phase = page_id
                st.rerun()

        st.markdown("---")

        st.markdown("""
        <div style="text-align:center;padding:12px 0">
            <p style="color:rgba(255,255,255,0.45);font-size:0.65rem;margin:0">
                <strong style="color:rgba(255,255,255,0.7)">Prisma Consulting</strong><br>
                Klar Compliance Platform v1.0.0<br>
                &copy; 2025
            </p>
        </div>
        """, unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Utility renderers
# ---------------------------------------------------------------------------

def render_metric_card(label: str, value, sub: str = "", css_class: str = ""):
    st.markdown(
        f"""<div class="metric-card {css_class}">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
            <div class="metric-sub">{sub}</div>
        </div>""",
        unsafe_allow_html=True,
    )


def render_risk_badge(priority: str) -> str:
    p_lower = priority.lower()
    if "crit" in p_lower:
        return '<span class="risk-badge badge-critica">Critica</span>'
    elif "alt" in p_lower:
        return '<span class="risk-badge badge-alta">Alta</span>'
    elif "med" in p_lower:
        return '<span class="risk-badge badge-media">Media</span>'
    return '<span class="risk-badge badge-baja">Baja</span>'


def render_maturity_dots(level: int):
    dots = ""
    for i in range(1, 6):
        active = "active" if i <= level else ""
        dots += f'<div class="maturity-dot {active}"></div>'
    st.markdown(f'<div class="progress-maturity">{dots}</div>', unsafe_allow_html=True)


def render_progress_bar(value: float, max_val: float = 100):
    pct = min(value / max_val * 100, 100)
    if pct >= 70:
        color = "#10B981"
    elif pct >= 40:
        color = "#FBBF24"
    else:
        color = "#F87171"
    st.markdown(
        f"""<div class="progress-bar">
            <div class="progress-fill" style="width:{pct}%;background:{color}"></div>
        </div>""",
        unsafe_allow_html=True,
    )


def get_context_or_warn():
    ctx = st.session_state.compliance_context
    if ctx is None:
        st.warning("Seleccione un cliente en la barra lateral para comenzar.")
        st.stop()
    return ctx


# ---------------------------------------------------------------------------
# Pages
# ---------------------------------------------------------------------------

def page_home():
    st.markdown("""
    <div class="hero-section">
        <h1><span class="klar-accent">Klar</span> Compliance Platform</h1>
        <p>Diagnostico de compliance potenciado con inteligencia artificial. <strong>Clara desde el nombre.</strong></p>
    </div>
    """, unsafe_allow_html=True)

    cm = get_client_manager()
    clients = cm.list_clients()
    total_clients = len(clients)

    ctx = st.session_state.compliance_context

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        render_metric_card("Clientes", total_clients, "registrados")
    with col2:
        if ctx:
            render_metric_card("Compliance Score", f"{ctx.compliance_score:.0f}/100", ctx.maturity_level.name, "accent")
        else:
            render_metric_card("Compliance Score", "--", "sin evaluar")
    with col3:
        if ctx:
            render_metric_card("Riesgos", len(ctx.risks), f"{sum(1 for r in ctx.risks if r.prioridad == 'Crítica')} criticos", "danger" if any(r.prioridad == "Crítica" for r in ctx.risks) else "")
        else:
            render_metric_card("Riesgos", "--", "pendientes")
    with col4:
        if ctx:
            render_metric_card("Documentos", len(ctx.policies) + len(ctx.procedures), f"{len(ctx.policies)} politicas, {len(ctx.procedures)} procedimientos", "warning")
        else:
            render_metric_card("Documentos", "--", "pendientes")

    st.markdown("")

    if ctx:
        col_a, col_b = st.columns(2)

        with col_a:
            st.markdown("### \U0001F5FA\uFE0F Mapa de Progreso")
            steps = [
                ("Due Diligence", ctx.due_diligence.dd_id != ""),
                ("Evaluacion Compliance", ctx.compliance_score > 0),
                ("Matriz de Riesgos", len(ctx.risks) > 0),
                ("Politicas", len(ctx.policies) > 0),
                ("Codigo de Etica", ctx.code_of_ethics is not None),
                ("Procedimientos", len(ctx.procedures) > 0),
                ("Capacitacion", len(ctx.courses) > 0),
                ("Evidencia", len(ctx.evidence_records) > 0),
                ("Monitoreo", len(ctx.monitoring_alerts) > 0),
            ]
            completed = sum(1 for _, done in steps if done)
            total = len(steps)
            pct = completed / total * 100

            st.markdown(f"**{completed}/{total} etapas completadas** ({pct:.0f}%)")
            render_progress_bar(pct)

            for step_name, done in steps:
                icon = "\u2705" if done else "\u23F3"
                st.markdown(f"{icon} {step_name}")

        with col_b:
            st.markdown("### \U0001F4CA Resumen Ejecutivo")
            if ctx.company.razon_social:
                st.markdown(f"**Empresa:** {ctx.company.razon_social}")
                st.markdown(f"**Industria:** {ctx.company.industria or 'No especificada'}")
                st.markdown(f"**Empleados:** {ctx.company.empleados}")
                st.markdown(f"**Jurisdiccion:** {ctx.company.jurisdiccion}")
                st.markdown("")

            if ctx.monitoring_alerts:
                st.markdown("**Alertas Recientes:**")
                for alert in ctx.monitoring_alerts[:5]:
                    css = f"alert-{alert.severidad}"
                    st.markdown(
                        f"""<div class="alert-card {css}">
                            <strong>{alert.titulo}</strong><br>
                            <small>{alert.descripcion[:120]}...</small>
                        </div>""",
                        unsafe_allow_html=True,
                    )
            else:
                st.info("Ejecute los agentes para generar alertas de monitoreo.")
    else:
        st.markdown("---")
        st.markdown("### \U0001F195 Bienvenido a Klar Compliance Platform")
        st.markdown(
            """Esta plataforma le permite gestionar el cumplimiento normativo de su empresa de forma integral.
            Para comenzar:

            1. **Configure su API Key** de Gemini en la barra lateral
            2. **Cree un cliente** en la seccion "Gestion de Clientes"
            3. **Ejecute Due Diligence** para analizar al cliente
            4. **Avance por las etapas** del proceso de compliance

            Cada etapa genera documentos, riesgos y planes de accion personalizados.
            """
        )


def page_clients():
    st.markdown('<h1 class="section-header">\U0001F465 Gestion de Clientes</h1>', unsafe_allow_html=True)

    cm = get_client_manager()
    clients = cm.list_clients()

    tab_list, tab_add, tab_detail = st.tabs(["\U0001F4CB Lista de Clientes", "\u2795 Nuevo Cliente", "\U0001F50D Detalle"])

    with tab_list:
        if not clients:
            st.info("No hay clientes registrados. Cree uno en la pestana 'Nuevo Cliente'.")
        else:
            search = st.text_input("\U0001F50E Buscar por razon social o CUIT", key="client_search")
            filtered = clients
            if search:
                s = search.lower()
                filtered = [c for c in clients if s in c.get("razon_social", "").lower() or s in c.get("cuit", "")]

            if filtered:
                rows = []
                for c in filtered:
                    ctx_check = cm.get_client_context(c["id"])
                    score = ctx_check.compliance_score if ctx_check else 0
                    risks_count = len(ctx_check.risks) if ctx_check else 0
                    rows.append({
                        "ID": c["id"][:8],
                        "Razon Social": c.get("razon_social", ""),
                        "CUIT": c.get("cuit", ""),
                        "Industria": c.get("industria", ""),
                        "Empleados": c.get("empleados", 0),
                        "Score": f"{score:.0f}",
                        "Riesgos": risks_count,
                    })
                st.dataframe(rows, use_container_width=True, hide_index=True)
            else:
                st.warning("No se encontraron clientes con ese criterio.")

    with tab_add:
        st.markdown("### \U0001F4DD Registrar Nuevo Cliente")
        with st.form("new_client_form", clear_on_submit=True):
            col1, col2 = st.columns(2)
            with col1:
                razon_social = st.text_input("Razon Social *", placeholder="Ej: Empresa S.A.")
                cuit = st.text_input("CUIT", placeholder="XX-XXXXXXXX-X")
                industria = st.selectbox(
                    "Industria",
                    ["", "Finanzas", "Bancos", "Seguros", "Salud", "Farmacia",
                     "Mineria", "Energia", "Petróleo", "Tecnologia", "Telecomunicaciones",
                     "Comercio", "Manufactura", "Construccion", "Agro", "Educacion",
                     "Servicios", "Transporte", "Alimentos", "Cripto", "Otro"],
                )
                sector = st.text_input("Sector", placeholder="Ej: Privado, Publico, Mixto")
            with col2:
                tamano = st.selectbox("Tamano", ["", "Micro", "Pequena", "Mediana", "Grande"])
                empleados = st.number_input("Empleados", min_value=0, value=0, step=1)
                facturacion = st.number_input("Facturacion Anual (ARS)", min_value=0.0, value=0.0, step=1000000.0, format="%.0f")
                jurisdiccion = st.selectbox(
                    "Jurisdiccion",
                    ["CABA", "Buenos Aires", "Cordoba", "Santa Fe", "Mendoza",
                     "Tucuman", "Salta", "Entre Rios", "Otra"],
                )

            submitted = st.form_submit_button("\U0001F4BE Guardar Cliente", use_container_width=True)
            if submitted:
                if not razon_social:
                    st.error("La razon social es obligatoria.")
                else:
                    client_data = {
                        "razon_social": razon_social,
                        "cuit": cuit,
                        "industria": industria,
                        "sector": sector,
                        "tamano": tamano,
                        "empleados": empleados,
                        "facturacion": facturacion,
                        "jurisdiccion": jurisdiccion,
                    }
                    client_id = cm.create_client(client_data)
                    st.success(f"Cliente '{razon_social}' creado correctamente (ID: {client_id[:8]})")
                    st.rerun()

    with tab_detail:
        if not clients:
            st.info("No hay clientes para mostrar.")
        else:
            client_map = {c["razon_social"]: c["id"] for c in clients}
            sel = st.selectbox("Seleccionar cliente", list(client_map.keys()), key="detail_client")
            if sel:
                cid = client_map[sel]
                client = cm.get_client(cid)
                ctx = cm.get_client_context(cid)

                if client:
                    st.markdown(f"### {client.get('razon_social', '')}")
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.markdown(f"**CUIT:** {client.get('cuit', 'N/A')}")
                        st.markdown(f"**Industria:** {client.get('industria', 'N/A')}")
                        st.markdown(f"**Sector:** {client.get('sector', 'N/A')}")
                    with col2:
                        st.markdown(f"**Tamano:** {client.get('tamano', 'N/A')}")
                        st.markdown(f"**Empleados:** {client.get('empleados', 0)}")
                        st.markdown(f"**Facturacion:** ${client.get('facturacion', 0):,.0f}")
                    with col3:
                        st.markdown(f"**Jurisdiccion:** {client.get('jurisdiccion', 'N/A')}")
                        if ctx:
                            st.markdown(f"**Compliance Score:** {ctx.compliance_score:.0f}/100")
                            st.markdown(f"**Madurez:** {ctx.maturity_level.name}")

                    if st.button("\U0001F449 Seleccionar este cliente para trabajar", use_container_width=True, type="primary"):
                        st.session_state.current_client_id = cid
                        st.session_state.compliance_context = ctx
                        st.success(f"Cliente '{sel}' seleccionado. Puede navegar a las otras secciones.")
                        st.rerun()

                    if st.button("\U0001F5D1\uFE0F Eliminar cliente", type="secondary"):
                        cm.delete_client(cid)
                        st.warning(f"Cliente '{sel}' eliminado.")
                        st.rerun()


def page_due_diligence():
    st.markdown('<h1 class="section-header">\U0001F50D Due Diligence</h1>', unsafe_allow_html=True)

    ctx = get_context_or_warn()
    company = ctx.company

    if not company.razon_social:
        st.warning("Primero registre un cliente con datos basicos.")
        return

    col1, col2 = st.columns([2, 1])

    with col2:
        st.markdown("### \U0001F4CB Datos del Cliente")
        st.markdown(f"**Razon Social:** {company.razon_social}")
        st.markdown(f"**CUIT:** {company.cuit or 'No informado'}")
        st.markdown(f"**Industria:** {company.industria or 'No informada'}")
        st.markdown(f"**Tamano:** {company.tamano or 'No informado'}")
        st.markdown(f"**Empleados:** {company.empleados}")
        st.markdown(f"**Jurisdiccion:** {company.jurisdiccion}")

        st.markdown("---")
        st.markdown("### \U0001F4E1 Fuentes de Datos")
        st.markdown("""
        - **BCRA:** Cheques rechazados, deudas en castigo
        - **ARCA (ex AFIP):** Situacion fiscal, inscripciones
        - **UIF:** Listas de sanciones
        - **Verificacion interna:** Antecedentes, solvencia
        """)

    with col1:
        if ctx.due_diligence.dd_id and ctx.due_diligence.puntuacion_total > 0:
            st.markdown("### \u2705 Resultados del Due Diligence")
            dd = ctx.due_diligence

            st.markdown(f"**ID:** {dd.dd_id} | **Fecha:** {dd.fecha_ejecucion[:10] if dd.fecha_ejecucion else 'N/A'}")

            col_a, col_b, col_c = st.columns(3)
            with col_a:
                render_metric_card("Score Total", f"{dd.puntuacion_total:.1f}", f"Nivel: {dd.nivel_riesgo}")
            with col_b:
                render_metric_card("Hallazgos", len(dd.hallazgos), "encontrados", "warning")
            with col_c:
                render_metric_card("Recomendaciones", len(dd.recomendaciones), "generadas", "accent")

            st.markdown("#### Scores por Dimension")
            scores = {
                "Financiera": dd.puntuacion_financiera,
                "Fiscal": dd.puntuacion_fiscal,
                "Legal": dd.puntuacion_legal,
                "AML": dd.puntuacion_aml,
                "Reputacional": dd.puntuacion_reputacional,
                "Operacional": dd.puntuacion_operacional,
                "Compliance": dd.puntuacion_compliance,
            }
            for label, score in scores.items():
                st.markdown(f"**{label}:** {score:.1f}/100")
                render_progress_bar(score)

            if dd.hallazgos:
                st.markdown("#### \U0001F41B Hallazgos")
                for h in dd.hallazgos:
                    sev = h.get("severidad", "media")
                    css = f"alert-{sev}"
                    st.markdown(
                        f"""<div class="alert-card {css}">
                            <strong>[{h.get('tipo', '').upper()}] {h.get('descripcion', '')}</strong><br>
                            <small>{h.get('evidencia', '')}</small>
                        </div>""",
                        unsafe_allow_html=True,
                    )

            if dd.recomendaciones:
                st.markdown("#### \U0001F4A1 Recomendaciones")
                for r in dd.recomendaciones:
                    st.markdown(
                        f"- **{r.get('prioridad', '').upper()}:** {r.get('accion', '')} "
                        f"(Plazo: {r.get('plazo', 'N/A')}, Responsable: {r.get('responsable', 'N/A')})"
                    )
        else:
            st.markdown("### \U0001F50E Ejecutar Due Diligence")
            st.info("El agente de Due Diligence analizara al cliente usando datos de BCRA, ARCA y verificaciones internas.")

            if st.button("\u25B6\uFE0F Ejecutar Due Diligence", type="primary", use_container_width=True):
                with st.status("\U0001F50D Ejecutando Due Diligence...", expanded=True) as status:
                    st.write("\U0001F4E6 Cargando datos del cliente...")
                    from Agents.due_diligence_agent import DueDiligenceAgent

                    agent = DueDiligenceAgent()
                    st.write("\U0001F50D Analizando perfil de riesgo...")
                    ctx = agent.run(ctx)
                    st.session_state.compliance_context = ctx

                    st.write("\u2705 Due Diligence completado")
                    status.update(label="\u2705 Due Diligence completado", state="complete", expanded=False)

                st.rerun()

        st.markdown("---")
        if ctx.due_diligence.dd_id:
            st.markdown("#### Datos BCRA / ARCA")
            col_x, col_y = st.columns(2)
            with col_x:
                st.json(ctx.due_diligence.bcra_cheques)
            with col_y:
                st.json(ctx.due_diligence.datos_fiscales)


def page_assessment():
    st.markdown('<h1 class="section-header">\U0001F3AF Evaluacion de Compliance</h1>', unsafe_allow_html=True)

    ctx = get_context_or_warn()

    if not ctx.due_diligence.dd_id:
        st.warning("Primero ejecute el Due Diligence en la seccion anterior.")
        return

    col1, col2 = st.columns([2, 1])

    with col2:
        st.markdown("### \U0001F4CA Estado Actual")
        st.markdown(f"**Compliance Score:** {ctx.compliance_score:.0f}/100")
        render_progress_bar(ctx.compliance_score)
        st.markdown(f"**Nivel de Madurez:** {ctx.maturity_level.value} - {ctx.maturity_level.name}")
        render_maturity_dots(ctx.maturity_level.value)
        st.markdown(f"*{ctx.maturity_description[:200]}...*" if ctx.maturity_description else "")

    with col1:
        if ctx.compliance_score > 0:
            st.markdown("### \u2705 Evaluacion Completada")
            st.markdown(f"**Score:** {ctx.compliance_score:.0f}/100")
            st.markdown(f"**Madurez:** Nivel {ctx.maturity_level.value} - {ctx.maturity_level.name}")

            if ctx.gap_analysis:
                st.markdown("### \U0001F4CA Analisis de Brechas")
                for area, data in ctx.gap_analysis.items():
                    pct = data.get("porcentaje_cumplimiento", 0)
                    brechas = data.get("brechas", [])
                    label = area.replace("_", " ").title()
                    st.markdown(f"**{label}:** {pct:.0f}% cumplimiento")
                    render_progress_bar(pct)
                    for b in brechas[:3]:
                        st.markdown(f"  - {b}")
        else:
            st.markdown("### \U0001F3AF Ejecutar Evaluacion de Compliance")
            st.info("El agente analizara los resultados del Due Diligence y calculara el nivel de madurez y Compliance Score.")

            if st.button("\u25B6\uFE0F Ejecutar Evaluacion", type="primary", use_container_width=True):
                with st.status("\U0001F3AF Ejecutando evaluacion de compliance...", expanded=True) as status:
                    st.write("\U0001F50D Analizando resultados del DD...")
                    from Agents.compliance_assessment_agent import ComplianceAssessmentAgent

                    agent = ComplianceAssessmentAgent()
                    st.write("\U0001F4CA Calculando nivel de madurez...")
                    ctx = agent.run(ctx)
                    st.session_state.compliance_context = ctx

                    st.write("\u2705 Evaluacion completada")
                    status.update(label="\u2705 Evaluacion completada", state="complete", expanded=False)

                st.rerun()


def page_risk_matrix():
    st.markdown('<h1 class="section-header">\u26A0\uFE0F Matriz de Riesgos</h1>', unsafe_allow_html=True)

    ctx = get_context_or_warn()

    if not ctx.due_diligence.dd_id:
        st.warning("Primero ejecute el Due Diligence.")
        return

    if not ctx.risks:
        st.markdown("### \u26A0\uFE0F No hay riesgos identificados")
        st.info("Ejecute el agente de Matriz de Riesgos para identificar y evaluar riesgos.")

        if st.button("\u25B6\uFE0F Generar Matriz de Riesgos", type="primary", use_container_width=True):
            with st.status("\u26A0\uFE0F Generando matriz de riesgos...", expanded=True) as status:
                from Agents.risk_matrix_agent import RiskMatrixAgent

                agent = RiskMatrixAgent()
                st.write("\U0001F50D Analizando catalogo de riesgos...")
                st.write("\U0001F4CA Calculando scores y prioridades...")
                ctx = agent.run(ctx)
                st.session_state.compliance_context = ctx

                st.write("\u2705 Matriz de riesgos generada")
                status.update(label="\u2705 Matriz generada", state="complete", expanded=False)
            st.rerun()
        return

    tabs = st.tabs(["\U0001F4CA Resumen", "\U0001F5FA\uFE0F Mapa de Calor", "\U0001F4DD Lista de Riesgos", "\U0001F4C2 Catalogo"])

    with tabs[0]:
        st.markdown("### \U0001F4CA Resumen de Riesgos")
        rm = ctx.risk_matrix
        priors = rm.get("por_prioridad", {})
        cats = rm.get("por_categoria", {})

        col1, col2, col3, col4 = st.columns(4)
        with col1:
            render_metric_card("Criticos", priors.get("Crítica", 0), "", "danger")
        with col2:
            render_metric_card("Altos", priors.get("Alta", 0), "", "warning")
        with col3:
            render_metric_card("Medios", priors.get("Media", 0), "")
        with col4:
            render_metric_card("Bajos", priors.get("Baja", 0), "", "accent")

        st.markdown(f"**Resumen:** {rm.get('resumen', '')}")
        st.markdown(f"**Riesgo Residual Promedio:** {rm.get('riesgo_residual_promedio', 0)}")

        if cats:
            st.markdown("#### Por Categoria")
            for cat, count in sorted(cats.items(), key=lambda x: x[1], reverse=True):
                st.markdown(f"- **{cat}:** {count} riesgos")

        top = rm.get("top_10_riesgos", [])
        if top:
            st.markdown("#### Top 10 Riesgos")
            for i, r in enumerate(top, 1):
                st.markdown(
                    f"{i}. **{r['risk_id']}** - {r['descripcion'][:80]}... "
                    f"| Residual: {r['riesgo_residual']} | {render_risk_badge(r['prioridad'])}",
                    unsafe_allow_html=True,
                )

    with tabs[1]:
        st.markdown("### \U0001F5FA\uFE0F Mapa de Calor")
        hm = ctx.heat_map_data
        if isinstance(hm, dict) and "html" in hm:
            st.markdown(hm["html"], unsafe_allow_html=True)
        else:
            st.info("Mapa de calor no disponible. Regenere la matriz de riesgos.")

        cat_summary = hm.get("category_summary", []) if isinstance(hm, dict) else []
        if cat_summary:
            st.markdown("#### Resumen por Categoria")
            rows = []
            for cs in cat_summary:
                rows.append({
                    "Categoria": cs["categoria"],
                    "Total": cs["total"],
                    "Criticos": cs["criticos"],
                    "Altos": cs["altos"],
                    "Medios": cs["medios"],
                    "Bajos": cs["bajos"],
                })
            st.dataframe(rows, use_container_width=True, hide_index=True)

    with tabs[2]:
        st.markdown("### \U0001F4DD Lista Completa de Riesgos")
        if ctx.risks:
            rows = []
            for r in ctx.risks:
                rows.append({
                    "ID": r.risk_id,
                    "Categoria": r.categoria,
                    "Descripcion": r.descripcion[:100],
                    "Prob.": f"{r.probabilidad:.2f}",
                    "Impacto": f"{r.impacto:.2f}",
                    "Inherente": f"{r.riesgo_inherente:.2f}",
                    "Residual": f"{r.riesgo_residual:.2f}",
                    "Prioridad": r.prioridad,
                })
            st.dataframe(rows, use_container_width=True, hide_index=True)
        else:
            st.info("No hay riesgos registrados.")

    with tabs[3]:
        st.markdown("### \U0001F4C2 Catalogo de Riesgos (150+)")
        re = get_risk_engine()
        catalog = re["catalog"]

        cats = catalog.get_categories()
        selected_cat = st.selectbox("Filtrar por categoria", ["Todas"] + cats, key="catalog_filter")
        search = st.text_input("\U0001F50E Buscar en catalogo", key="catalog_search")

        if selected_cat != "Todas":
            risks = catalog.get_by_categoria(selected_cat)
        elif search:
            risks = catalog.search(search)
        else:
            risks = catalog.get_all()

        st.markdown(f"**{len(risks)} riesgos encontrados**")
        rows = []
        for r in risks:
            rows.append({
                "ID": r.risk_id,
                "Categoria": r.categoria,
                "Proceso": r.proceso,
                "Area": r.area,
                "Industria": r.industria,
                "Tipo": r.tipo,
                "Frecuencia": r.frecuencia_base,
                "Impacto": r.impacto_base,
            })
        if rows:
            st.dataframe(rows, use_container_width=True, hide_index=True)


def page_documents():
    st.markdown('<h1 class="section-header">\U0001F4C4 Documentos de Compliance</h1>', unsafe_allow_html=True)

    ctx = get_context_or_warn()
    dg = get_document_generator()

    if not ctx.risks:
        st.warning("Primero ejecute la Matriz de Riesgos antes de generar documentos.")
        return

    company_data = {
        "razon_social": ctx.company.razon_social or "",
        "cuit": ctx.company.cuit or "",
        "industria": ctx.company.industria or "",
    }

    tabs = st.tabs(["\U0001F4DC Politicas", "\U0001F3F7\uFE0F Codigo de Etica", "\U0001F4CB Procedimientos", "\U0001F4E6 Generar"])

    with tabs[0]:
        st.markdown("### \U0001F4DC Politicas de Compliance")
        if ctx.policies:
            for policy in ctx.policies:
                with st.expander(f"\U0001F4C4 {policy.titulo} (v{policy.version})"):
                    st.markdown(f"**Tipo:** {policy.tipo}")
                    st.markdown(f"**Empresa:** {policy.empresa_aplicable}")
                    st.markdown(f"**Fecha:** {policy.fecha_generacion[:10] if policy.fecha_generacion else 'N/A'}")
                    st.markdown("**Contenido:**")
                    st.markdown(policy.contenido[:3000])
                    if len(policy.contenido) > 3000:
                        st.markdown("... (contenido truncado para vista previa)")

                    col1, col2 = st.columns(2)
                    with col1:
                        html_content = dg["policy_html"](policy.titulo, policy.contenido, company_data, policy.tipo)
                        st.download_button(
                            "\U0001F4E5 Descargar HTML",
                            data=html_content,
                            file_name=f"{policy.tipo}_{ctx.company.razon_social.replace(' ', '_')}.html",
                            mime="text/html",
                            key=f"dl_html_{policy.policy_id}",
                        )
                    with col2:
                        word_content = dg["policy_word"](policy.titulo, policy.contenido, company_data)
                        st.download_button(
                            "\U0001F4E5 Descargar Word",
                            data=word_content,
                            file_name=f"{policy.tipo}_{ctx.company.razon_social.replace(' ', '_')}.docx",
                            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                            key=f"dl_word_{policy.policy_id}",
                        )
        else:
            st.info("No hay politicas generadas todavia. Use la pestana 'Generar'.")

    with tabs[1]:
        st.markdown("### \U0001F3F7\uFE0F Codigo de Etica")
        if ctx.code_of_ethics:
            st.markdown(f"**{ctx.code_of_ethics.titulo}** (v{ctx.code_of_ethics.version})")
            st.markdown(f"**Fecha:** {ctx.code_of_ethics.fecha_generacion[:10] if ctx.code_of_ethics.fecha_generacion else 'N/A'}")
            st.markdown(ctx.code_of_ethics.contenido[:5000])
            if len(ctx.code_of_ethics.contenido) > 5000:
                st.markdown("... (contenido truncado)")

            col1, col2 = st.columns(2)
            with col1:
                html_content = dg["ethics_html"](ctx.code_of_ethics.contenido, company_data)
                st.download_button(
                    "\U0001F4E5 Descargar HTML",
                    data=html_content,
                    file_name=f"codigo_etica_{ctx.company.razon_social.replace(' ', '_')}.html",
                    mime="text/html",
                    key="dl_ethics_html",
                )
            with col2:
                word_content = dg["ethics_word"](ctx.code_of_ethics.contenido, company_data)
                st.download_button(
                    "\U0001F4E5 Descargar Word",
                    data=word_content,
                    file_name=f"codigo_etica_{ctx.company.razon_social.replace(' ', '_')}.docx",
                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    key="dl_ethics_word",
                )
        else:
            st.info("Codigo de Etica no generado todavia.")

    with tabs[2]:
        st.markdown("### \U0001F4CB Procedimientos")
        if ctx.procedures:
            for proc in ctx.procedures:
                with st.expander(f"\U0001F4CB {proc.titulo} (v{proc.version})"):
                    st.markdown(f"**Tipo:** {proc.tipo}")
                    st.markdown(f"**Fecha:** {proc.fecha_generacion[:10] if proc.fecha_generacion else 'N/A'}")
                    if proc.pasos:
                        st.markdown("**Pasos:**")
                        for p in proc.pasos[:10]:
                            st.markdown(f"  - {p}")
                    st.markdown("**Contenido:**")
                    st.markdown(proc.contenido[:3000])

                    col1, col2 = st.columns(2)
                    with col1:
                        html_content = dg["procedure_html"](proc.titulo, proc.contenido, company_data)
                        st.download_button(
                            "\U0001F4E5 Descargar HTML",
                            data=html_content,
                            file_name=f"{proc.tipo}_{ctx.company.razon_social.replace(' ', '_')}.html",
                            mime="text/html",
                            key=f"dl_html_{proc.procedure_id}",
                        )
                    with col2:
                        word_content = dg["procedure_word"](proc.titulo, proc.contenido, company_data)
                        st.download_button(
                            "\U0001F4E5 Descargar Word",
                            data=word_content,
                            file_name=f"{proc.tipo}_{ctx.company.razon_social.replace(' ', '_')}.docx",
                            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                            key=f"dl_word_{proc.procedure_id}",
                        )
        else:
            st.info("No hay procedimientos generados todavia.")

    with tabs[3]:
        st.markdown("### \U0001F4E6 Generar Nuevos Documentos")

        st.markdown("#### Seleccionar que generar:")

        gen_options = st.multiselect(
            "Componentes a generar",
            [
                "Politicas de Compliance (8 documentos)",
                "Codigo de Etica Corporativo",
                "Procedimientos Operativos (7 documentos)",
            ],
            default=[],
        )

        if st.button("\u25B6\uFE0F Generar Documentos Seleccionados", type="primary", use_container_width=True):
            if not gen_options:
                st.warning("Seleccione al menos un tipo de documento.")
            else:
                with st.status("\U0001F4E6 Generando documentos...", expanded=True) as status:
                    if "Codigo de Etica Corporativo" in gen_options and not ctx.code_of_ethics:
                        st.write("\U0001F3F7\uFE0F Generando Codigo de Etica...")
                        from Agents.code_of_ethics_agent import CodeOfEthicsAgent
                        agent = CodeOfEthicsAgent()
                        ctx = agent.run(ctx)
                        st.session_state.compliance_context = ctx
                        st.write("\u2705 Codigo de Etica generado")

                    if "Politicas de Compliance (8 documentos)" in gen_options:
                        st.write("\U0001F4DC Generando 8 politicas de compliance...")
                        from Agents.policy_generator_agent import PolicyGeneratorAgent
                        agent = PolicyGeneratorAgent()
                        ctx = agent.run(ctx)
                        st.session_state.compliance_context = ctx
                        st.write(f"\u2705 {len(ctx.policies)} politicas generadas")

                    if "Procedimientos Operativos (7 documentos)" in gen_options:
                        st.write("\U0001F4CB Generando 7 procedimientos...")
                        from Agents.procedure_generator_agent import ProcedureGeneratorAgent
                        agent = ProcedureGeneratorAgent()
                        ctx = agent.run(ctx)
                        st.session_state.compliance_context = ctx
                        st.write(f"\u2705 {len(ctx.procedures)} procedimientos generados")

                    status.update(label="\u2705 Documentos generados", state="complete", expanded=False)
                st.rerun()


def page_training():
    st.markdown('<h1 class="section-header">\U0001F393 Capacitacion</h1>', unsafe_allow_html=True)

    ctx = get_context_or_warn()
    dg = get_document_generator()

    if not ctx.policies and not ctx.code_of_ethics:
        st.warning("Primero genere las politicas y el Codigo de Etica en la seccion Documentos.")
        return

    company_data = {
        "razon_social": ctx.company.razon_social or "",
        "cuit": ctx.company.cuit or "",
        "industria": ctx.company.industria or "",
    }

    tabs = st.tabs(["\U0001F4DA Cursos", "\U0001F4DD Evaluaciones", "\U0001F4E6 Generar"])

    with tabs[0]:
        st.markdown("### \U0001F4DA Cursos de Capacitacion")
        if ctx.courses:
            for course in ctx.courses:
                with st.expander(f"\U0001F393 {course.titulo} ({course.duracion_minutos} min)"):
                    st.markdown(f"**Descripcion:** {course.descripcion}")
                    st.markdown(f"**Duracion:** {course.duracion_minutos} minutos")
                    if course.objetivos:
                        st.markdown("**Objetivos:**")
                        for obj in course.objetivos:
                            st.markdown(f"  - {obj}")
                    st.markdown("**Contenido del Curso:**")
                    st.markdown(course.contenido[:4000])
                    if len(course.contenido) > 4000:
                        st.markdown("... (contenido truncado)")

                    col1, col2 = st.columns(2)
                    with col1:
                        html_content = dg["training_html"](course.titulo, course.contenido, company_data, course.evaluacion)
                        st.download_button(
                            "\U0001F4E5 Descargar HTML",
                            data=html_content,
                            file_name=f"curso_{course.course_id}.html",
                            mime="text/html",
                            key=f"dl_html_{course.course_id}",
                        )
                    with col2:
                        word_content = dg["training_word"](course.titulo, course.contenido, company_data)
                        st.download_button(
                            "\U0001F4E5 Descargar Word",
                            data=word_content,
                            file_name=f"curso_{course.course_id}.docx",
                            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                            key=f"dl_word_{course.course_id}",
                        )
        else:
            st.info("No hay cursos generados todavia.")

    with tabs[1]:
        st.markdown("### \U0001F4DD Evaluaciones")
        if ctx.courses:
            for course in ctx.courses:
                if course.evaluacion:
                    with st.expander(f"\U0001F4DD Evaluacion: {course.titulo}"):
                        eval_data = course.evaluacion
                        st.markdown(f"**Tipo:** {eval_data.get('tipo', 'N/A')}")
                        st.markdown(f"**Puntaje Minimo:** {eval_data.get('puntaje_minimo', 70)}%")
                        st.markdown(f"**Intentos Maximos:** {eval_data.get('intentos_maximos', 3)}")
                        st.markdown(f"**Tiempo Limite:** {eval_data.get('tiempo_limite_minutos', 15)} minutos")

                        preguntas = eval_data.get("preguntas", [])
                        if preguntas:
                            st.markdown(f"**{len(preguntas)} Preguntas:**")
                            for i, p in enumerate(preguntas, 1):
                                st.markdown(f"**{i}. {p.get('pregunta', '')}**")
                                opciones = p.get("opciones", [])
                                for j, opt in enumerate(opciones):
                                    prefix = "\u2705" if j == p.get("respuesta_correcta") else "\u25CB"
                                    st.markdown(f"  {prefix} {opt}")
                                st.markdown("")

                        st.download_button(
                            "\U0001F4E5 Descargar Evaluacion (JSON)",
                            data=json.dumps(eval_data, ensure_ascii=False, indent=2),
                            file_name=f"eval_{course.course_id}.json",
                            mime="application/json",
                            key=f"dl_eval_{course.course_id}",
                        )
        else:
            st.info("No hay evaluaciones disponibles.")

    with tabs[2]:
        st.markdown("### \U0001F4E6 Generar Capacitaciones")

        from Agents.training_generator_agent import TRAINING_MODULES

        options = [f"{title} ({audience})" for _, title, audience in TRAINING_MODULES]
        selected = st.multiselect("Seleccione modulos a generar", options, default=options[:3])

        if st.button("\u25B6\uFE0F Generar Capacitaciones", type="primary", use_container_width=True):
            if not selected:
                st.warning("Seleccione al menos un modulo.")
            else:
                with st.status("\U0001F393 Generando capacitaciones...", expanded=True) as status:
                    from Agents.training_generator_agent import TrainingGeneratorAgent
                    agent = TrainingGeneratorAgent()
                    st.write(f"\U0001F4DA Generando {len(selected)} modulos de capacitacion...")
                    ctx = agent.run(ctx)
                    st.session_state.compliance_context = ctx

                    st.write(f"\u2705 {len(ctx.courses)} cursos generados")
                    status.update(label=f"\u2705 {len(ctx.courses)} cursos generados", state="complete", expanded=False)
                st.rerun()


def page_evidence_monitoring():
    st.markdown('<h1 class="section-header">\U0001F4CA Evidencia y Monitoreo</h1>', unsafe_allow_html=True)

    ctx = get_context_or_warn()

    tabs = st.tabs(["\U0001F4CB Checklist de Evidencia", "\U0001F6A8 Alertas de Monitoreo", "\U0001F4D1 Cambios Regulatorios"])

    with tabs[0]:
        st.markdown("### \U0001F4CB Checklist de Evidencia de Compliance")

        if ctx.evidence_records:
            st.markdown(f"**{len(ctx.evidence_records)} registros de evidencia**")

            tipos = {}
            for ev in ctx.evidence_records:
                if ev.tipo not in tipos:
                    tipos[ev.tipo] = []
                tipos[ev.tipo].append(ev)

            for tipo, records in tipos.items():
                with st.expander(f"\U0001F4E6 {tipo.replace('_', ' ').title()} ({len(records)} registros)"):
                    for rec in records:
                        estado_icon = "\u2705" if rec.estado == "activo" else "\u23F3"
                        st.markdown(
                            f"{estado_icon} **{rec.descripcion}** | "
                            f"Responsable: {rec.responsable} | v{rec.version}"
                        )
        else:
            st.info("No hay registros de evidencia. Ejecute el agente de Evidencia.")

        if not ctx.evidence_records and ctx.policies:
            if st.button("\u25B6\uFE0F Generar Plan de Evidencia", type="primary", use_container_width=True):
                with st.status("\U0001F4CB Generando plan de evidencia...", expanded=True) as status:
                    from Agents.evidence_manager_agent import EvidenceManagerAgent
                    agent = EvidenceManagerAgent()
                    ctx = agent.run(ctx)
                    st.session_state.compliance_context = ctx
                    st.write(f"\u2705 {len(ctx.evidence_records)} registros de evidencia generados")
                    status.update(label="\u2705 Evidencia generada", state="complete", expanded=False)
                st.rerun()

    with tabs[1]:
        st.markdown("### \U0001F6A8 Alertas de Monitoreo")
        if ctx.monitoring_alerts:
            severity_order = {"critica": 0, "alta": 1, "media": 2, "baja": 3}
            sorted_alerts = sorted(
                ctx.monitoring_alerts,
                key=lambda a: severity_order.get(a.severidad, 4),
            )

            for alert in sorted_alerts:
                css = f"alert-{alert.severidad}"
                st.markdown(
                    f"""<div class="alert-card {css}">
                        <strong>{alert.titulo}</strong> {render_risk_badge(alert.severidad)}<br>
                        <small>{alert.descripcion[:200]}</small><br>
                        <small style="color:#64748B">
                            Fuente: {alert.fuente} | Accion: {alert.accion_requerida[:100]}
                        </small>
                    </div>""",
                    unsafe_allow_html=True,
                )
        else:
            st.info("No hay alertas de monitoreo.")

    with tabs[2]:
        st.markdown("### \U0001F4D1 Cambios Regulatorios")
        if ctx.regulatory_changes:
            for change in ctx.regulatory_changes:
                impacto = change.get("impacto_estimado", "medio")
                css = f"alert-{impacto}"
                st.markdown(
                    f"""<div class="alert-card {css}">
                        <strong>{change.get('regulation_name', 'N/A')}</strong> {render_risk_badge(impacto)}<br>
                        <small>{change.get('resumen', '')}</small><br>
                        <small>Cobertura politicas: {change.get('cobertura_politicas', {}).get('porcentaje', 0)}%</small>
                    </div>""",
                    unsafe_allow_html=True,
                )
                if change.get("acciones_requeridas"):
                    for acc in change["acciones_requeridas"][:2]:
                        st.markdown(f"  - {acc}")
        else:
            st.info("No hay cambios regulatorios registrados. El agente de Inteligencia Regulatoria los generara automaticamente.")


def page_reports():
    st.markdown('<h1 class="section-header">\U0001F4D1 Reportes</h1>', unsafe_allow_html=True)

    ctx = get_context_or_warn()
    ReportGenerator = get_report_generator()
    rg = ReportGenerator(ctx)

    report_tabs = st.tabs([
        "\U0001F4C8 Ejecutivo",
        "\U0001F4CB Tecnico",
        "\u26A0\uFE0F Riesgos",
        "\U0001F4CA Dashboard",
        "\U0001F3AF Plan de Accion",
        "\U0001F50D Gap Analysis",
    ])

    with report_tabs[0]:
        st.markdown("### \U0001F4C8 Reporte Ejecutivo")
        st.markdown("Resumen para la direccion: compliance score, madurez, riesgos criticos y recomendaciones.")

        if st.button("\U0001F4E6 Generar Reporte Ejecutivo", type="primary", key="gen_exec_report", use_container_width=True):
            report_html = rg.generate_executive_report()
            st.session_state["exec_report"] = report_html
            st.success("Reporte ejecutivo generado")

        if "exec_report" in st.session_state and st.session_state["exec_report"]:
            report = st.session_state["exec_report"]
            with st.expander("\U0001F440 Vista Previa", expanded=False):
                st.components.v1.html(report, height=600, scrolling=True)
            st.download_button(
                "\U0001F4E5 Descargar Reporte Ejecutivo (HTML)",
                data=report,
                file_name=f"reporte_ejecutivo_{ctx.company.razon_social.replace(' ', '_')}.html",
                mime="text/html",
                key="dl_exec_report",
            )

    with report_tabs[1]:
        st.markdown("### \U0001F4CB Reporte Tecnico")
        st.markdown("Detalle completo: todos los agentes, scores, riesgos, politicas, evidencia.")

        if st.button("\U0001F4E6 Generar Reporte Tecnico", type="primary", key="gen_tech_report", use_container_width=True):
            report_html = rg.generate_technical_report()
            st.session_state["tech_report"] = report_html
            st.success("Reporte tecnico generado")

        if "tech_report" in st.session_state and st.session_state["tech_report"]:
            report = st.session_state["tech_report"]
            with st.expander("\U0001F440 Vista Previa", expanded=False):
                st.components.v1.html(report, height=600, scrolling=True)
            st.download_button(
                "\U0001F4E5 Descargar Reporte Tecnico (HTML)",
                data=report,
                file_name=f"reporte_tecnico_{ctx.company.razon_social.replace(' ', '_')}.html",
                mime="text/html",
                key="dl_tech_report",
            )

    with report_tabs[2]:
        st.markdown("### \u26A0\uFE0F Reporte de Riesgos")
        st.markdown("Mapa de calor, distribucion por categoria, top 10 criticos y planes de mitigacion.")

        if st.button("\U0001F4E6 Generar Reporte de Riesgos", type="primary", key="gen_risk_report", use_container_width=True):
            report_html = rg.generate_risk_report()
            st.session_state["risk_report"] = report_html
            st.success("Reporte de riesgos generado")

        if "risk_report" in st.session_state and st.session_state["risk_report"]:
            report = st.session_state["risk_report"]
            with st.expander("\U0001F440 Vista Previa", expanded=False):
                st.components.v1.html(report, height=600, scrolling=True)
            st.download_button(
                "\U0001F4E5 Descargar Reporte de Riesgos (HTML)",
                data=report,
                file_name=f"reporte_riesgos_{ctx.company.razon_social.replace(' ', '_')}.html",
                mime="text/html",
                key="dl_risk_report",
            )

    with report_tabs[3]:
        st.markdown("### \U0001F4CA Dashboard de Compliance")
        st.markdown("Indicadores clave, gauges de progreso, distribucion de riesgos y timeline de accion.")

        if st.button("\U0001F4E6 Generar Dashboard", type="primary", key="gen_dashboard", use_container_width=True):
            report_html = rg.generate_compliance_dashboard()
            st.session_state["dashboard_report"] = report_html
            st.success("Dashboard generado")

        if "dashboard_report" in st.session_state and st.session_state["dashboard_report"]:
            report = st.session_state["dashboard_report"]
            with st.expander("\U0001F440 Vista Previa", expanded=False):
                st.components.v1.html(report, height=600, scrolling=True)
            st.download_button(
                "\U0001F4E5 Descargar Dashboard (HTML)",
                data=report,
                file_name=f"dashboard_compliance_{ctx.company.razon_social.replace(' ', '_')}.html",
                mime="text/html",
                key="dl_dashboard",
            )

    with report_tabs[4]:
        st.markdown("### \U0001F3AF Plan de Accion")
        st.markdown("Iniciativas por prioridad, cronograma trimestral, KPIs y estimacion presupuestaria.")

        if st.button("\U0001F4E6 Generar Plan de Accion", type="primary", key="gen_action_plan", use_container_width=True):
            report_html = rg.generate_action_plan_report()
            st.session_state["action_plan_report"] = report_html
            st.success("Plan de accion generado")

        if "action_plan_report" in st.session_state and st.session_state["action_plan_report"]:
            report = st.session_state["action_plan_report"]
            with st.expander("\U0001F440 Vista Previa", expanded=False):
                st.components.v1.html(report, height=600, scrolling=True)
            st.download_button(
                "\U0001F4E5 Descargar Plan de Accion (HTML)",
                data=report,
                file_name=f"plan_accion_{ctx.company.razon_social.replace(' ', '_')}.html",
                mime="text/html",
                key="dl_action_plan",
            )

    with report_tabs[5]:
        st.markdown("### \U0001F50D Analisis de Brechas")
        st.markdown("Estado actual vs deseado, brechas por framework (COSO, ISO 37301) y plan de remediacion.")

        if st.button("\U0001F4E6 Generar Gap Analysis", type="primary", key="gen_gap", use_container_width=True):
            report_html = rg.generate_gap_analysis_report()
            st.session_state["gap_report"] = report_html
            st.success("Gap analysis generado")

        if "gap_report" in st.session_state and st.session_state["gap_report"]:
            report = st.session_state["gap_report"]
            with st.expander("\U0001F440 Vista Previa", expanded=False):
                st.components.v1.html(report, height=600, scrolling=True)
            st.download_button(
                "\U0001F4E5 Descargar Gap Analysis (HTML)",
                data=report,
                file_name=f"gap_analysis_{ctx.company.razon_social.replace(' ', '_')}.html",
                mime="text/html",
                key="dl_gap",
            )

    st.markdown("---")
    st.markdown("### \U0001F4DA Exportar Datos del Cliente")

    col_a, col_b = st.columns(2)
    with col_a:
        cm = get_client_manager()
        json_data = cm.export_client_json(ctx.context_id)
        st.download_button(
            "\U0001F4E5 Exportar TODO (JSON)",
            data=json_data,
            file_name=f"cliente_completo_{ctx.company.razon_social.replace(' ', '_')}.json",
            mime="application/json",
            key="dl_full_json",
        )

    with col_b:
        if ctx.reports:
            st.markdown("**Reportes anteriores:**")
            for tipo, report_info in ctx.reports.items():
                st.markdown(f"- {tipo}: {report_info.get('titulo', 'N/A')} ({report_info.get('fecha_generacion', 'N/A')[:10]})")
        else:
            st.info("No hay reportes guardados previamente.")


# ---------------------------------------------------------------------------
# Main Router
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# Main Router
# ---------------------------------------------------------------------------

def main():
    render_sidebar()

    page = st.session_state.app_phase

    pages = {
        "home": page_home,
        "clients": page_clients,
        "due_diligence": page_due_diligence,
        "assessment": page_assessment,
        "risk_matrix": page_risk_matrix,
        "documents": page_documents,
        "training": page_training,
        "evidence_monitoring": page_evidence_monitoring,
        "reports": page_reports,
    }

    page_func = pages.get(page, page_home)
    page_func()

    st.markdown("""
    <div class="footer">
        <strong>Klar Compliance Platform</strong> by Prisma Consulting<br>
        Sistema Integral de Gestion de Cumplimiento Normativo
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
