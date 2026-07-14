"""
Klar Compliance Platform - Document Generator
Generates professional HTML and Word documents with Klar Analytics branding.
All compliance documents (policies, code of ethics, procedures, reports) 
are generated in both formats for easy editing.
"""
from datetime import datetime
from pathlib import Path
from typing import Optional
import re
import html as html_lib

# ---------------------------------------------------------------------------
# Brand Constants (Klar Analytics Visual Identity)
# ---------------------------------------------------------------------------

BRAND = {
    "blue_900": "#0A2540",
    "blue_800": "#134078",
    "blue_700": "#1A5A9E",
    "blue_500": "#3182CE",
    "blue_400": "#63B3ED",
    "blue_200": "#BEE3F8",
    "blue_100": "#EBF4FF",
    "blue_50": "#F5FAFF",
    "teal_500": "#14B8A6",
    "teal_600": "#0D9488",
    "amber_400": "#FBBF24",
    "green_500": "#10B981",
    "red_400": "#F87171",
    "white": "#FFFFFF",
    "gray_50": "#F8F9FA",
    "gray_100": "#F1F3F5",
    "gray_200": "#E2E6EA",
    "gray_400": "#9CA3AF",
    "gray_600": "#4B5563",
    "gray_800": "#1F2937",
    "gray_900": "#111827",
}

COMPANY_NAME = "Klar Analytics"
TAGLINE = "La visión clara que tu PYME necesita"
FULL_NAME = "Klar Compliance Platform"
BRAND_BY = "Prisma Consulting"


# ---------------------------------------------------------------------------
# Shared CSS for HTML documents
# ---------------------------------------------------------------------------

def _brand_css() -> str:
    return f"""
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=Outfit:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap');

:root {{
    --blue-900: {BRAND['blue_900']};
    --blue-800: {BRAND['blue_800']};
    --blue-700: {BRAND['blue_700']};
    --blue-500: {BRAND['blue_500']};
    --blue-400: {BRAND['blue_400']};
    --blue-200: {BRAND['blue_200']};
    --blue-100: {BRAND['blue_100']};
    --blue-50: {BRAND['blue_50']};
    --teal-500: {BRAND['teal_500']};
    --teal-600: {BRAND['teal_600']};
    --amber-400: {BRAND['amber_400']};
    --green-500: {BRAND['green_500']};
    --red-400: {BRAND['red_400']};
    --gray-50: {BRAND['gray_50']};
    --gray-100: {BRAND['gray_100']};
    --gray-200: {BRAND['gray_200']};
    --gray-400: {BRAND['gray_400']};
    --gray-600: {BRAND['gray_600']};
    --gray-800: {BRAND['gray_800']};
    --gray-900: {BRAND['gray_900']};
}}

*, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
html {{ scroll-behavior: smooth; font-size: 16px; }}

body {{
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    color: var(--gray-800);
    background: {BRAND['blue_50']};
    line-height: 1.7;
    -webkit-font-smoothing: antialiased;
}}

/* COVER */
.cover {{
    background: linear-gradient(135deg, var(--blue-900) 0%, var(--blue-800) 50%, var(--blue-700) 100%);
    color: white;
    padding: 80px 60px;
    min-height: 400px;
    display: flex;
    flex-direction: column;
    justify-content: center;
    position: relative;
    overflow: hidden;
}}

.cover::before {{
    content: '';
    position: absolute;
    top: -50%; right: -50%;
    width: 100%; height: 100%;
    background: radial-gradient(circle, rgba(20,184,166,0.08) 0%, transparent 70%);
}}

.cover-brand {{
    font-family: 'Outfit', sans-serif;
    font-size: 1.1rem;
    font-weight: 500;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: var(--teal-500);
    margin-bottom: 24px;
    position: relative;
}}

.cover h1 {{
    font-family: 'Outfit', sans-serif;
    font-size: 2.5rem;
    font-weight: 800;
    line-height: 1.15;
    margin-bottom: 16px;
    letter-spacing: -0.02em;
    position: relative;
}}

.cover .subtitle {{
    font-size: 1.1rem;
    color: rgba(255,255,255,0.75);
    margin-bottom: 32px;
    position: relative;
}}

.cover-meta {{
    display: flex;
    flex-wrap: wrap;
    gap: 16px;
    position: relative;
}}

.cover-meta span {{
    background: rgba(255,255,255,0.08);
    border: 1px solid rgba(255,255,255,0.12);
    padding: 10px 18px;
    border-radius: 8px;
    font-size: 0.85rem;
    color: rgba(255,255,255,0.9);
}}

.cover-meta strong {{
    color: var(--teal-500);
}}

/* CONTENT */
.content {{
    max-width: 900px;
    margin: 0 auto;
    padding: 48px 40px;
}}

/* HEADINGS */
h2 {{
    font-family: 'Outfit', sans-serif;
    font-size: 1.5rem;
    font-weight: 700;
    color: var(--blue-800);
    margin: 40px 0 16px 0;
    padding-bottom: 8px;
    border-bottom: 2px solid var(--blue-200);
}}

h3 {{
    font-family: 'Outfit', sans-serif;
    font-size: 1.15rem;
    font-weight: 600;
    color: var(--blue-700);
    margin: 28px 0 12px 0;
}}

h4 {{
    font-weight: 600;
    color: var(--gray-800);
    margin: 20px 0 8px 0;
}}

/* PARAGRAPHS */
p {{
    margin-bottom: 12px;
    color: var(--gray-600);
    font-size: 0.95rem;
}}

/* LISTS */
ul, ol {{
    margin: 12px 0 16px 24px;
}}

li {{
    margin-bottom: 6px;
    color: var(--gray-600);
    font-size: 0.95rem;
}}

li strong {{
    color: var(--gray-800);
}}

/* TABLES */
table {{
    width: 100%;
    border-collapse: collapse;
    margin: 16px 0 24px 0;
    font-size: 0.875rem;
    background: {BRAND['white']};
    border-radius: 12px;
    overflow: hidden;
    box-shadow: 0 1px 3px rgba(10,37,64,0.06);
}}

thead {{
    background: var(--blue-800);
    color: white;
}}

th {{
    padding: 14px 16px;
    text-align: left;
    font-weight: 600;
    font-size: 0.75rem;
    text-transform: uppercase;
    letter-spacing: 0.05em;
}}

td {{
    padding: 12px 16px;
    border-bottom: 1px solid var(--gray-100);
    color: var(--gray-600);
}}

tr:last-child td {{
    border-bottom: none;
}}

tr:hover td {{
    background: var(--blue-50);
}}

/* CARDS */
.card {{
    background: {BRAND['white']};
    border: 1px solid var(--gray-200);
    border-radius: 12px;
    padding: 20px 24px;
    margin-bottom: 16px;
    box-shadow: 0 1px 3px rgba(10,37,64,0.06);
}}

.card-header {{
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 12px;
}}

.card-icon {{
    width: 40px;
    height: 40px;
    border-radius: 10px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1.2rem;
    flex-shrink: 0;
}}

.card-icon.blue {{ background: var(--blue-100); color: var(--blue-700); }}
.card-icon.teal {{ background: rgba(20,184,166,0.1); color: var(--teal-500); }}
.card-icon.amber {{ background: rgba(251,191,36,0.1); color: var(--amber-400); }}
.card-icon.green {{ background: rgba(16,185,129,0.1); color: var(--green-500); }}
.card-icon.red {{ background: rgba(248,113,113,0.1); color: var(--red-400); }}

/* BADGES */
.badge {{
    display: inline-block;
    padding: 3px 10px;
    border-radius: 20px;
    font-size: 0.7rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.05em;
}}

.badge-blue {{ background: var(--blue-100); color: var(--blue-700); }}
.badge-teal {{ background: rgba(20,184,166,0.1); color: var(--teal-600); }}
.badge-green {{ background: rgba(16,185,129,0.1); color: #059669; }}
.badge-amber {{ background: rgba(251,191,36,0.1); color: #D97706; }}
.badge-red {{ background: rgba(248,113,113,0.1); color: #DC2626; }}

/* BLOCKQUOTE */
blockquote {{
    border-left: 4px solid var(--teal-500);
    background: var(--blue-50);
    padding: 16px 20px;
    margin: 16px 0;
    border-radius: 0 8px 8px 0;
    font-style: italic;
    color: var(--gray-600);
}}

/* HORIZONTAL RULE */
hr {{
    border: none;
    border-top: 1px solid var(--gray-200);
    margin: 32px 0;
}}

/* FOOTER */
.doc-footer {{
    text-align: center;
    padding: 32px;
    color: var(--gray-400);
    font-size: 0.75rem;
    border-top: 1px solid var(--gray-200);
    margin-top: 48px;
}}

.doc-footer strong {{
    color: var(--blue-800);
}}

.doc-footer .brand {{
    font-family: 'Outfit', sans-serif;
    font-weight: 700;
    color: var(--blue-800);
    font-size: 0.85rem;
}}

.doc-footer .brand .accent {{
    color: var(--teal-500);
}}

/* PRINT STYLES */
@media print {{
    body {{ background: white; }}
    .cover {{ min-height: auto; page-break-after: always; }}
    .content {{ padding: 20px; max-width: 100%; }}
    .card {{ break-inside: avoid; }}
    table {{ break-inside: avoid; }}
}}

/* RESPONSIVE */
@media (max-width: 768px) {{
    .cover {{ padding: 48px 24px; }}
    .cover h1 {{ font-size: 1.8rem; }}
    .content {{ padding: 24px 16px; }}
    .cover-meta {{ flex-direction: column; }}
}}
"""


def _html_wrapper(title: str, body_content: str, doc_type: str = "") -> str:
    """Wrap content in a full HTML document with Klar branding."""
    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="classification" content="CONFIDENCIAL">
<title>{title} — {COMPANY_NAME}</title>
<style>
{_brand_css()}
</style>
</head>
<body>
{body_content}
<div class="doc-footer">
    <p class="brand"><span class="accent">Klar</span> Compliance Platform</p>
    <p>{FULL_NAME} by {BRAND_BY}</p>
    <p>Generado: {datetime.now().strftime('%d/%m/%Y %H:%M')}</p>
</div>
</body>
</html>"""


# ---------------------------------------------------------------------------
# Markdown to HTML helper
# ---------------------------------------------------------------------------

def _md_to_html(text: str) -> str:
    """Convert markdown to HTML with proper styling."""
    if not text:
        return ""
    text = html_lib.escape(text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"\*(.+?)\*", r"<em>\1</em>", text)
    text = re.sub(r"^### (.+)$", r"<h3>\1</h3>", text, flags=re.MULTILINE)
    text = re.sub(r"^## (.+)$", r"<h2>\1</h2>", text, flags=re.MULTILINE)
    text = re.sub(r"^# (.+)$", r"<h1>\1</h1>", text, flags=re.MULTILINE)
    text = re.sub(r"^---+$", "<hr>", text, flags=re.MULTILINE)
    lines = text.split("\n")
    in_list = False
    result = []
    for line in lines:
        s = line.strip()
        if s.startswith("- ") or s.startswith("* "):
            if not in_list:
                result.append("<ul>")
                in_list = True
            result.append(f"<li>{s[2:]}</li>")
        else:
            if in_list:
                result.append("</ul>")
                in_list = False
            result.append(line)
    if in_list:
        result.append("</ul>")
    text = "\n".join(result)
    text = re.sub(r"\n\n+", "</p><p>", text)
    text = f"<p>{text}</p>"
    return text


# ---------------------------------------------------------------------------
# HTML Document Generators
# ---------------------------------------------------------------------------

def generate_policy_html(titulo: str, contenido: str, company: dict,
                         policy_type: str = "Política") -> str:
    """Generate a branded HTML policy document."""
    company_name = company.get("razon_social", "Empresa")
    cuit = company.get("cuit", "")
    industria = company.get("industria", "")

    body = f"""
<div class="cover">
    <div class="cover-brand">{COMPANY_NAME} — Compliance</div>
    <h1>{titulo}</h1>
    <p class="subtitle">{policy_type} corporativa personalizada para {company_name}</p>
    <div class="cover-meta">
        <span><strong>Empresa:</strong> {company_name}</span>
        <span><strong>CUIT:</strong> {cuit}</span>
        <span><strong>Industria:</strong> {industria}</span>
        <span><strong>Fecha:</strong> {datetime.now().strftime('%d/%m/%Y')}</span>
        <span><strong>Versión:</strong> 1.0</span>
    </div>
</div>
<div class="content">
{_md_to_html(contenido)}
</div>
"""
    return _html_wrapper(titulo, body, policy_type)


def generate_code_of_ethics_html(contenido: str, company: dict) -> str:
    """Generate a branded HTML Code of Ethics."""
    company_name = company.get("razon_social", "Empresa")
    body = f"""
<div class="cover">
    <div class="cover-brand">{COMPANY_NAME} — Compliance</div>
    <h1>Código de Ética</h1>
    <p class="subtitle">Compromiso con la integridad y el cumplimiento — {company_name}</p>
    <div class="cover-meta">
        <span><strong>Empresa:</strong> {company_name}</span>
        <span><strong>CUIT:</strong> {company.get('cuit', '')}</span>
        <span><strong>Fecha:</strong> {datetime.now().strftime('%d/%m/%Y')}</span>
        <span><strong>Versión:</strong> 1.0</span>
    </div>
</div>
<div class="content">
{_md_to_html(contenido)}
</div>
"""
    return _html_wrapper("Código de Ética", body, "Código de Ética")


def generate_procedure_html(titulo: str, contenido: str, company: dict) -> str:
    """Generate a branded HTML procedure document."""
    company_name = company.get("razon_social", "Empresa")
    body = f"""
<div class="cover">
    <div class="cover-brand">{COMPANY_NAME} — Compliance</div>
    <h1>{titulo}</h1>
    <p class="subtitle">Procedimiento interno — {company_name}</p>
    <div class="cover-meta">
        <span><strong>Empresa:</strong> {company_name}</span>
        <span><strong>Fecha:</strong> {datetime.now().strftime('%d/%m/%Y')}</span>
        <span><strong>Versión:</strong> 1.0</span>
    </div>
</div>
<div class="content">
{_md_to_html(contenido)}
</div>
"""
    return _html_wrapper(titulo, body, "Procedimiento")


def generate_risk_matrix_html(risks: list, heat_map_html: str,
                               company: dict, summary: dict) -> str:
    """Generate a branded HTML risk matrix report."""
    company_name = company.get("razon_social", "Empresa")

    risk_rows = ""
    for r in risks:
        priority_class = {
            "Crítica": "badge-red", "Alta": "badge-amber",
            "Media": "badge-blue", "Baja": "badge-green"
        }.get(r.prioridad, "badge-blue")
        risk_rows += f"""<tr>
            <td><strong>{r.risk_id}</strong></td>
            <td>{r.categoria}</td>
            <td>{r.descripcion[:60]}{'...' if len(r.descripcion) > 60 else ''}</td>
            <td>{r.probabilidad:.2f}</td>
            <td>{r.impacto:.2f}</td>
            <td><strong>{r.riesgo_inherente:.2f}</strong></td>
            <td><strong>{r.riesgo_residual:.2f}</strong></td>
            <td><span class="badge {priority_class}">{r.prioridad}</span></td>
        </tr>"""

    body = f"""
<div class="cover">
    <div class="cover-brand">{COMPANY_NAME} — Compliance</div>
    <h1>Matriz Integral de Riesgos</h1>
    <p class="subtitle">Análisis de riesgos corporativos — {company_name}</p>
    <div class="cover-meta">
        <span><strong>Empresa:</strong> {company_name}</span>
        <span><strong>Total Riesgos:</strong> {summary.get('total', 0)}</span>
        <span><strong>Críticos:</strong> {summary.get('criticos', 0)}</span>
        <span><strong>Fecha:</strong> {datetime.now().strftime('%d/%m/%Y')}</span>
    </div>
</div>
<div class="content">
<h2>1. Resumen Ejecutivo</h2>
<div class="card">
    <div class="card-header">
        <div class="card-icon blue">⚠</div>
        <h3 style="margin:0">Resumen de Riesgos</h3>
    </div>
    <p>Total de riesgos identificados: <strong>{summary.get('total', 0)}</strong></p>
    <p>Riesgo residual promedio: <strong>{summary.get('riesgo_residual_promedio', 0):.2f}</strong></p>
    <p>Nivel general: <span class="badge badge-{'red' if summary.get('nivel_general') == 'critico' else 'amber' if summary.get('nivel_general') == 'alto' else 'blue'}">{summary.get('nivel_general', 'N/A').upper()}</span></p>
</div>

<h2>2. Mapa de Calor</h2>
{heat_map_html}

<h2>3. Matriz de Riesgos Detallada</h2>
<table>
    <thead>
        <tr>
            <th>ID</th><th>Categoría</th><th>Descripción</th>
            <th>Prob.</th><th>Impacto</th><th>Inherente</th>
            <th>Residual</th><th>Prioridad</th>
        </tr>
    </thead>
    <tbody>
        {risk_rows}
    </tbody>
</table>

<h2>4. Distribución por Categoría</h2>
<table>
    <thead><tr><th>Categoría</th><th>Total</th><th>Críticos</th><th>Altos</th><th>Medios</th><th>Bajos</th></tr></thead>
    <tbody>
"""
    categories = {}
    for r in risks:
        cat = r.categoria
        if cat not in categories:
            categories[cat] = {"total": 0, "criticos": 0, "altos": 0, "medios": 0, "bajos": 0}
        categories[cat]["total"] += 1
        if r.prioridad == "Crítica": categories[cat]["criticos"] += 1
        elif r.prioridad == "Alta": categories[cat]["altos"] += 1
        elif r.prioridad == "Media": categories[cat]["medios"] += 1
        else: categories[cat]["bajos"] += 1

    for cat, data in sorted(categories.items(), key=lambda x: x[1]["criticos"] + x[1]["altos"], reverse=True):
        body += f"""<tr>
            <td><strong>{cat}</strong></td><td>{data['total']}</td>
            <td><span class="badge badge-red">{data['criticos']}</span></td>
            <td><span class="badge badge-amber">{data['altos']}</span></td>
            <td><span class="badge badge-blue">{data['medios']}</span></td>
            <td><span class="badge badge-green">{data['bajos']}</span></td>
        </tr>"""

    body += """</tbody></table>
</div>
"""
    return _html_wrapper("Matriz de Riesgos", body, "Matriz de Riesgos")


def generate_compliance_report_html(ctx, reports: dict = None) -> str:
    """Generate a branded HTML compliance executive report."""
    company = ctx.company
    company_name = company.razon_social or "Empresa"

    score_color = BRAND['green_500'] if ctx.compliance_score >= 70 else BRAND['amber_400'] if ctx.compliance_score >= 40 else BRAND['red_400']

    body = f"""
<div class="cover">
    <div class="cover-brand">{COMPANY_NAME} — Compliance</div>
    <h1>Informe Ejecutivo de Compliance</h1>
    <p class="subtitle">Diagnóstico integral de cumplimiento normativo — {company_name}</p>
    <div class="cover-meta">
        <span><strong>Empresa:</strong> {company_name}</span>
        <span><strong>CUIT:</strong> {company.cuit}</span>
        <span><strong>Industria:</strong> {company.industria}</span>
        <span><strong>Fecha:</strong> {datetime.now().strftime('%d/%m/%Y')}</span>
    </div>
</div>
<div class="content">

<h2>1. Resumen Ejecutivo</h2>
<div class="card">
    <div class="card-header">
        <div class="card-icon teal">📊</div>
        <h3 style="margin:0">Compliance Score</h3>
    </div>
    <p style="font-size:2.5rem;font-weight:800;color:{score_color};font-family:'Outfit',sans-serif">
        {ctx.compliance_score:.0f}<span style="font-size:1rem;color:var(--gray-400)">/100</span>
    </p>
    <p>Nivel de madurez: <span class="badge badge-{'green' if ctx.maturity_level.value >= 4 else 'blue' if ctx.maturity_level.value >= 3 else 'amber'}">
        Nivel {ctx.maturity_level.value} — {ctx.maturity_description or ctx.maturity_level.name}</span></p>
</div>

<h2>2. Análisis de Due Diligence</h2>
<div class="card">
    <table>
        <thead><tr><th>Dimensión</th><th>Puntuación</th><th>Estado</th></tr></thead>
        <tbody>
            <tr><td>Financiera</td><td>{ctx.due_diligence.puntuacion_financiera:.0f}/100</td>
                <td><span class="badge badge-{'green' if ctx.due_diligence.puntuacion_financiera >= 60 else 'amber' if ctx.due_diligence.puntuacion_financiera >= 40 else 'red'}">{'Bueno' if ctx.due_diligence.puntuacion_financiera >= 60 else 'Atención' if ctx.due_diligence.puntuacion_financiera >= 40 else 'Riesgo'}</span></td></tr>
            <tr><td>Fiscal</td><td>{ctx.due_diligence.puntuacion_fiscal:.0f}/100</td>
                <td><span class="badge badge-{'green' if ctx.due_diligence.puntuacion_fiscal >= 60 else 'amber' if ctx.due_diligence.puntuacion_fiscal >= 40 else 'red'}">{'Bueno' if ctx.due_diligence.puntuacion_fiscal >= 60 else 'Atención' if ctx.due_diligence.puntuacion_fiscal >= 40 else 'Riesgo'}</span></td></tr>
            <tr><td>Legal</td><td>{ctx.due_diligence.puntuacion_legal:.0f}/100</td>
                <td><span class="badge badge-{'green' if ctx.due_diligence.puntuacion_legal >= 60 else 'amber' if ctx.due_diligence.puntuacion_legal >= 40 else 'red'}">{'Bueno' if ctx.due_diligence.puntuacion_legal >= 60 else 'Atención' if ctx.due_diligence.puntuacion_legal >= 40 else 'Riesgo'}</span></td></tr>
            <tr><td>AML/Sanctions</td><td>{ctx.due_diligence.puntuacion_aml:.0f}/100</td>
                <td><span class="badge badge-{'green' if ctx.due_diligence.puntuacion_aml >= 60 else 'amber' if ctx.due_diligence.puntuacion_aml >= 40 else 'red'}">{'Bueno' if ctx.due_diligence.puntuacion_aml >= 60 else 'Atención' if ctx.due_diligence.puntuacion_aml >= 40 else 'Riesgo'}</span></td></tr>
            <tr><td>Reputacional</td><td>{ctx.due_diligence.puntuacion_reputacional:.0f}/100</td>
                <td><span class="badge badge-{'green' if ctx.due_diligence.puntuacion_reputacional >= 60 else 'amber' if ctx.due_diligence.puntuacion_reputacional >= 40 else 'red'}">{'Bueno' if ctx.due_diligence.puntuacion_reputacional >= 60 else 'Atención' if ctx.due_diligence.puntuacion_reputacional >= 40 else 'Riesgo'}</span></td></tr>
            <tr><td>Operacional</td><td>{ctx.due_diligence.puntuacion_operacional:.0f}/100</td>
                <td><span class="badge badge-{'green' if ctx.due_diligence.puntuacion_operacional >= 60 else 'amber' if ctx.due_diligence.puntuacion_operacional >= 40 else 'red'}">{'Bueno' if ctx.due_diligence.puntuacion_operacional >= 60 else 'Atención' if ctx.due_diligence.puntuacion_operacional >= 40 else 'Riesgo'}</span></td></tr>
            <tr><td>Compliance</td><td>{ctx.due_diligence.puntuacion_compliance:.0f}/100</td>
                <td><span class="badge badge-{'green' if ctx.due_diligence.puntuacion_compliance >= 60 else 'amber' if ctx.due_diligence.puntuacion_compliance >= 40 else 'red'}">{'Bueno' if ctx.due_diligence.puntuacion_compliance >= 60 else 'Atención' if ctx.due_diligence.puntuacion_compliance >= 40 else 'Riesgo'}</span></td></tr>
        </tbody>
    </table>
</div>

<h2>3. Riesgos Identificados ({len(ctx.risks)})</h2>
<table>
    <thead><tr><th>ID</th><th>Categoría</th><th>Descripción</th><th>Inherente</th><th>Residual</th><th>Prioridad</th></tr></thead>
    <tbody>
"""
    for r in ctx.risks[:20]:
        priority_class = {"Crítica": "badge-red", "Alta": "badge-amber", "Media": "badge-blue", "Baja": "badge-green"}.get(r.prioridad, "badge-blue")
        body += f"""<tr>
            <td><strong>{r.risk_id}</strong></td><td>{r.categoria}</td>
            <td>{r.descripcion[:50]}{'...' if len(r.descripcion) > 50 else ''}</td>
            <td>{r.riesgo_inherente:.2f}</td><td>{r.riesgo_residual:.2f}</td>
            <td><span class="badge {priority_class}">{r.prioridad}</span></td>
        </tr>"""

    body += f"""</tbody></table>

<h2>4. Documentos Generados</h2>
<div class="card">
    <p><strong>Políticas:</strong> {len(ctx.policies)} documentos</p>
    <p><strong>Código de Ética:</strong> {'Generado' if ctx.code_of_ethics else 'Pendiente'}</p>
    <p><strong>Procedimientos:</strong> {len(ctx.procedures)} documentos</p>
    <p><strong>Capacitaciones:</strong> {len(ctx.courses)} cursos</p>
    <p><strong>Evidencia:</strong> {len(ctx.evidence_records)} registros</p>
    <p><strong>Alertas de Monitoreo:</strong> {len(ctx.monitoring_alerts)}</p>
</div>

<h2>5. Próximos Pasos</h2>
<div class="card">
    <div class="card-header">
        <div class="card-icon green">✓</div>
        <h3 style="margin:0">Plan de Acción</h3>
    </div>
    <ol>
        <li>Revisar y aprobar las políticas generadas</li>
        <li>Implementar el Código de Ética</li>
        <li>Capacitar al personal en nuevas políticas</li>
        <li>Establecer canal de denuncias</li>
        <li>Iniciar monitoreo continuo</li>
    </ol>
</div>

</div>
"""
    return _html_wrapper("Informe Ejecutivo de Compliance", body, "Informe")


def generate_training_html(course_title: str, course_content: str,
                           company: dict, evaluation: dict = None) -> str:
    """Generate a branded HTML training course."""
    company_name = company.get("razon_social", "Empresa")
    eval_html = ""
    if evaluation and evaluation.get("preguntas"):
        eval_html = "<h2>Evaluación</h2>"
        for i, q in enumerate(evaluation["preguntas"], 1):
            eval_html += f"""<div class="card">
<p><strong>Pregunta {i}:</strong> {q.get('pregunta', '')}</p>
<ul>
"""
            for opt in q.get("opciones", []):
                eval_html += f"<li>{opt}</li>\n"
            eval_html += f"""</ul>
<p><em>Respuesta correcta: <strong>{q.get('respuesta_correcta', '')}</strong></em></p>
</div>
"""

    body = f"""
<div class="cover">
    <div class="cover-brand">{COMPANY_NAME} — Capacitación</div>
    <h1>{course_title}</h1>
    <p class="subtitle">Módulo de capacitación en compliance — {company_name}</p>
    <div class="cover-meta">
        <span><strong>Empresa:</strong> {company_name}</span>
        <span><strong>Fecha:</strong> {datetime.now().strftime('%d/%m/%Y')}</span>
    </div>
</div>
<div class="content">
{_md_to_html(course_content)}
{eval_html}
</div>
"""
    return _html_wrapper(course_title, body, "Capacitación")


# ---------------------------------------------------------------------------
# Word Document Generator (python-docx)
# ---------------------------------------------------------------------------

def generate_word_doc(titulo: str, contenido: str, company: dict,
                      doc_type: str = "Documento") -> bytes:
    """Generate a branded Word document."""
    try:
        from docx import Document
        from docx.shared import Inches, Pt, RGBColor, Cm
        from docx.enum.text import WD_ALIGN_PARAGRAPH
        from docx.enum.table import WD_TABLE_ALIGNMENT
        from docx.oxml.ns import qn
    except ImportError:
        return b"Error: python-docx no instalado"

    doc = Document()

    style = doc.styles['Normal']
    font = style.font
    font.name = 'Calibri'
    font.size = Pt(11)
    font.color.rgb = RGBColor(0x4B, 0x55, 0x63)

    _add_brand_heading(doc, titulo, company, doc_type)

    _add_markdown_content(doc, contenido)

    _add_brand_footer(doc)

    buffer = __import__('io').BytesIO()
    doc.save(buffer)
    return buffer.getvalue()


def generate_policy_word(titulo: str, contenido: str, company: dict) -> bytes:
    return generate_word_doc(titulo, contenido, company, "Política")


def generate_code_of_ethics_word(contenido: str, company: dict) -> bytes:
    return generate_word_doc("Código de Ética", contenido, company, "Código de Ética")


def generate_procedure_word(titulo: str, contenido: str, company: dict) -> bytes:
    return generate_word_doc(titulo, contenido, company, "Procedimiento")


def generate_training_word(course_title: str, course_content: str,
                           company: dict) -> bytes:
    return generate_word_doc(course_title, course_content, company, "Capacitación")


# ---------------------------------------------------------------------------
# Word Helpers
# ---------------------------------------------------------------------------

def _add_brand_heading(doc, titulo: str, company: dict, doc_type: str):
    """Add branded cover page to Word document."""
    from docx.shared import Pt, RGBColor, Cm
    from docx.enum.text import WD_ALIGN_PARAGRAPH

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(f"Klar Analytics")
    run.font.size = Pt(14)
    run.font.color.rgb = RGBColor(0x14, 0xB8, 0xA6)
    run.font.bold = True

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(f"{doc_type}")
    run.font.size = Pt(10)
    run.font.color.rgb = RGBColor(0x9C, 0xA3, 0xAF)

    doc.add_paragraph("")

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(titulo)
    run.font.size = Pt(24)
    run.font.bold = True
    run.font.color.rgb = RGBColor(0x13, 0x40, 0x78)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(company.get("razon_social", ""))
    run.font.size = Pt(14)
    run.font.color.rgb = RGBColor(0x4B, 0x55, 0x63)

    doc.add_paragraph("")

    info_items = [
        f"Empresa: {company.get('razon_social', '')}",
        f"CUIT: {company.get('cuit', '')}",
        f"Industria: {company.get('industria', '')}",
        f"Fecha: {datetime.now().strftime('%d/%m/%Y')}",
        f"Versión: 1.0",
    ]
    for item in info_items:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(item)
        run.font.size = Pt(9)
        run.font.color.rgb = RGBColor(0x9C, 0xA3, 0xAF)

    doc.add_page_break()


def _add_markdown_content(doc, contenido: str):
    """Add markdown content to Word document."""
    from docx.shared import Pt, RGBColor

    if not contenido:
        return

    lines = contenido.split("\n")
    for line in lines:
        line = line.rstrip()
        if not line.strip():
            continue

        if line.startswith("# "):
            p = doc.add_heading(line[2:], level=1)
            for run in p.runs:
                run.font.color.rgb = RGBColor(0x13, 0x40, 0x78)
        elif line.startswith("## "):
            p = doc.add_heading(line[3:], level=2)
            for run in p.runs:
                run.font.color.rgb = RGBColor(0x1A, 0x5A, 0x9E)
        elif line.startswith("### "):
            p = doc.add_heading(line[4:], level=3)
            for run in p.runs:
                run.font.color.rgb = RGBColor(0x31, 0x82, 0xCE)
        elif line.startswith("- ") or line.startswith("* "):
            p = doc.add_paragraph(line[2:], style='List Bullet')
            _format_runs(p)
        elif line.startswith("---"):
            p = doc.add_paragraph()
            p.alignment = 1
            run = p.add_run("─" * 60)
            run.font.color.rgb = RGBColor(0xE2, 0xE6, 0xEA)
            run.font.size = Pt(8)
        else:
            p = doc.add_paragraph()
            _add_formatted_text(p, line)
            _format_runs(p)


def _add_formatted_text(paragraph, text: str):
    """Add text with bold/italic formatting to a paragraph."""
    import re
    from docx.shared import Pt

    parts = re.split(r'(\*\*.*?\*\*|\*.*?\*)', text)
    for part in parts:
        if part.startswith('**') and part.endswith('**'):
            run = paragraph.add_run(part[2:-2])
            run.bold = True
        elif part.startswith('*') and part.endswith('*'):
            run = paragraph.add_run(part[1:-1])
            run.italic = True
        else:
            paragraph.add_run(part)


def _format_runs(paragraph):
    """Apply consistent formatting to paragraph runs."""
    from docx.shared import Pt
    for run in paragraph.runs:
        if run.font.size is None:
            run.font.size = Pt(11)


def _add_brand_footer(doc):
    """Add branded footer to Word document."""
    from docx.shared import Pt, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH

    doc.add_paragraph("")
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("─" * 60)
    run.font.color.rgb = RGBColor(0xE2, 0xE6, 0xEA)
    run.font.size = Pt(8)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("Klar Compliance Platform")
    run.font.size = Pt(9)
    run.font.bold = True
    run.font.color.rgb = RGBColor(0x13, 0x40, 0x78)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("by Prisma Consulting")
    run.font.size = Pt(8)
    run.font.color.rgb = RGBColor(0x9C, 0xA3, 0xAF)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(f"Generado: {datetime.now().strftime('%d/%m/%Y %H:%M')}")
    run.font.size = Pt(8)
    run.font.color.rgb = RGBColor(0x9C, 0xA3, 0xAF)
