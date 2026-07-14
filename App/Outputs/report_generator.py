"""
KLAR Compliance Platform - Report Generator
Generates all types of compliance reports from ComplianceContext.
Self-contained HTML with inline CSS and data visualizations.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from datetime import datetime
from Shared.models import ComplianceContext, RiskLevel, AgentStatus


# Brand colors
COLORS = {
    "primary": "#0f172a",
    "secondary": "#1e293b",
    "accent": "#3b82f6",
    "success": "#22c55e",
    "warning": "#eab308",
    "danger": "#ef4444",
    "text": "#e2e8f0",
    "background": "#0f172a",
    "card": "#1e293b",
    "border": "#334155",
    "muted": "#94a3b8",
    "accent_light": "#60a5fa",
    "success_bg": "rgba(34,197,94,0.15)",
    "warning_bg": "rgba(234,179,8,0.15)",
    "danger_bg": "rgba(239,68,68,0.15)",
    "accent_bg": "rgba(59,130,246,0.15)",
}


def _html_base(title: str, body: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title} - KLAR Compliance</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">
<style>
*{{margin:0;padding:0;box-sizing:border-box}}
body{{font-family:'Inter',sans-serif;background:{COLORS['background']};color:{COLORS['text']};line-height:1.6}}
.header{{background:linear-gradient(135deg,{COLORS['primary']},{COLORS['secondary']});border-bottom:2px solid {COLORS['accent']};padding:32px 48px}}
.header h1{{font-size:28px;font-weight:700;color:{COLORS['text']};margin-bottom:4px}}
.header .subtitle{{font-size:14px;color:{COLORS['muted']}}}
.header .brand{{color:{COLORS['accent']}}}
.container{{max-width:1200px;margin:0 auto;padding:32px 48px}}
.section{{margin-bottom:40px}}
.section-title{{font-size:20px;font-weight:700;color:{COLORS['text']};margin-bottom:16px;padding-bottom:8px;border-bottom:2px solid {COLORS['accent']}}}
.card{{background:{COLORS['card']};border:1px solid {COLORS['border']};border-radius:12px;padding:24px;margin-bottom:16px}}
.card-grid{{display:grid;gap:16px}}
.card-grid-2{{grid-template-columns:repeat(2,1fr)}}
.card-grid-3{{grid-template-columns:repeat(3,1fr)}}
.card-grid-4{{grid-template-columns:repeat(4,1fr)}}
.kpi-card{{background:{COLORS['card']};border:1px solid {COLORS['border']};border-radius:12px;padding:24px;text-align:center}}
.kpi-card .kpi-value{{font-size:36px;font-weight:800;margin:8px 0}}
.kpi-card .kpi-label{{font-size:12px;font-weight:600;text-transform:uppercase;letter-spacing:1px;color:{COLORS['muted']}}}
.kpi-card .kpi-sub{{font-size:13px;color:{COLORS['muted']};margin-top:4px}}
.kpi-accent{{border-left:4px solid {COLORS['accent']}}}
.kpi-success{{border-left:4px solid {COLORS['success']}}}
.kpi-warning{{border-left:4px solid {COLORS['warning']}}}
.kpi-danger{{border-left:4px solid {COLORS['danger']}}}
.progress-bar-container{{background:{COLORS['primary']};border-radius:8px;height:12px;overflow:hidden;margin:8px 0}}
.progress-bar{{height:100%;border-radius:8px;transition:width 0.5s ease}}
.progress-accent{{background:linear-gradient(90deg,{COLORS['accent']},{COLORS['accent_light']})}}
.progress-success{{background:linear-gradient(90deg,#16a34a,{COLORS['success']})}}
.progress-warning{{background:linear-gradient(90deg,#ca8a04,{COLORS['warning']})}}
.progress-danger{{background:linear-gradient(90deg,#dc2626,{COLORS['danger']})}}
table{{width:100%;border-collapse:collapse;margin:12px 0}}
th{{background:{COLORS['primary']};color:{COLORS['text']};font-weight:600;font-size:12px;text-transform:uppercase;letter-spacing:0.5px;padding:12px 16px;text-align:left;border-bottom:2px solid {COLORS['accent']}}}
td{{padding:12px 16px;border-bottom:1px solid {COLORS['border']};font-size:14px}}
tr:hover{{background:rgba(59,130,246,0.05)}}
.badge{{display:inline-block;padding:4px 12px;border-radius:20px;font-size:11px;font-weight:600;text-transform:uppercase;letter-spacing:0.5px}}
.badge-danger{{background:{COLORS['danger_bg']};color:{COLORS['danger']};border:1px solid rgba(239,68,68,0.3)}}
.badge-warning{{background:{COLORS['warning_bg']};color:{COLORS['warning']};border:1px solid rgba(234,179,8,0.3)}}
.badge-success{{background:{COLORS['success_bg']};color:{COLORS['success']};border:1px solid rgba(34,197,94,0.3)}}
.badge-accent{{background:{COLORS['accent_bg']};color:{COLORS['accent']};border:1px solid rgba(59,130,246,0.3)}}
.badge-muted{{background:rgba(148,163,184,0.15);color:{COLORS['muted']};border:1px solid rgba(148,163,184,0.3)}}
.heat-cell{{width:48px;height:48px;border-radius:8px;display:flex;align-items:center;justify-content:center;font-weight:700;font-size:13px;margin:2px}}
.heat-critico{{background:rgba(239,68,68,0.25);color:#fca5a5}}
.heat-alto{{background:rgba(234,179,8,0.25);color:#fde047}}
.heat-medio{{background:rgba(59,130,246,0.25);color:#93c5fd}}
.heat-bajo{{background:rgba(34,197,94,0.25);color:#86efac}}
.timeline{{position:relative;padding-left:32px}}
.timeline::before{{content:'';position:absolute;left:12px;top:0;bottom:0;width:2px;background:{COLORS['border']}}}
.timeline-item{{position:relative;margin-bottom:24px;padding-left:24px}}
.timeline-item::before{{content:'';position:absolute;left:-24px;top:6px;width:12px;height:12px;border-radius:50%;border:2px solid {COLORS['accent']};background:{COLORS['primary']}}}
.timeline-item.active::before{{background:{COLORS['accent']}}}
.timeline-quarter{{font-size:16px;font-weight:700;color:{COLORS['accent']};margin-bottom:8px}}
.gauge-container{{width:180px;height:90px;margin:0 auto 12px;position:relative}}
.gauge-bg{{fill:none;stroke:{COLORS['border']};stroke-width:12}}
.gauge-fill{{fill:none;stroke-width:12;stroke-linecap:round;transition:stroke-dashoffset 0.8s ease}}
.footer{{text-align:center;padding:32px;border-top:1px solid {COLORS['border']};color:{COLORS['muted']};font-size:12px}}
.tag{{display:inline-block;padding:2px 8px;border-radius:4px;font-size:11px;background:rgba(59,130,246,0.1);color:{COLORS['accent']};margin:2px}}
.risk-dot{{display:inline-block;width:8px;height:8px;border-radius:50%;margin-right:6px}}
.dot-critico{{background:{COLORS['danger']}}}
.dot-alto{{background:{COLORS['warning']}}}
.dot-medio{{background:{COLORS['accent']}}}
.dot-bajo{{background:{COLORS['success']}}}
.chart-bar{{display:flex;align-items:center;margin:6px 0}}
.chart-bar-label{{width:140px;font-size:13px;font-weight:500;text-align:right;padding-right:12px}}
.chart-bar-track{{flex:1;height:28px;background:{COLORS['primary']};border-radius:6px;overflow:hidden;position:relative}}
.chart-bar-fill{{height:100%;border-radius:6px;display:flex;align-items:center;padding-left:10px;font-size:12px;font-weight:600;transition:width 0.6s ease}}
.chart-bar-value{{font-size:13px;font-weight:600;width:50px;text-align:right;padding-left:8px}}
.pie-container{{display:flex;align-items:center;justify-content:center;gap:32px;padding:16px 0}}
.pie-legend-item{{display:flex;align-items:center;gap:8px;font-size:13px;margin:4px 0}}
.pie-legend-dot{{width:12px;height:12px;border-radius:3px;flex-shrink:0}}
@media print {{
  body{{background:#fff;color:#111}}
  .card,.kpi-card{{border:1px solid #ddd;background:#f9f9f9}}
  th{{background:#eee;color:#111}}
  .header{{background:#fff;border-bottom:2px solid {COLORS['accent']}}}
  .header h1,.header .subtitle{{color:#111}}
}}
@media (max-width:768px) {{
  .container{{padding:16px}}
  .card-grid-4,.card-grid-3,.card-grid-2{{grid-template-columns:1fr}}
  .header{{padding:20px}}
}}
</style>
</head>
<body>
{body}
</body>
</html>"""


def _badge_for_risk(level: str) -> str:
    level_lower = level.lower() if level else ""
    if level_lower in ("critico", "critica", "crítico", "crítica"):
        return '<span class="badge badge-danger">Crítico</span>'
    elif level_lower in ("alto", "alta"):
        return '<span class="badge badge-warning">Alto</span>'
    elif level_lower in ("medio", "media"):
        return '<span class="badge badge-accent">Medio</span>'
    return '<span class="badge badge-success">Bajo</span>'


def _score_color(score: float) -> str:
    if score >= 80:
        return COLORS["success"]
    elif score >= 60:
        return COLORS["warning"]
    return COLORS["danger"]


def _progress_class(score: float) -> str:
    if score >= 80:
        return "progress-success"
    elif score >= 60:
        return "progress-warning"
    return "progress-danger"


def _maturity_label(level) -> str:
    mapping = {
        1: "Inicial",
        2: "En Desarrollo",
        3: "Definido",
        4: "Gestionado",
        5: "Optimizado",
    }
    if hasattr(level, "value"):
        return mapping.get(level.value, f"Nivel {level.value}")
    return mapping.get(level, f"Nivel {level}")


def _safe_str(val) -> str:
    if val is None:
        return ""
    return str(val)


class ReportGenerator:
    """
    Generates all types of compliance reports from ComplianceContext.
    Each method returns a self-contained HTML string.
    """

    def __init__(self, context: ComplianceContext):
        self.ctx = context
        self.company = context.company
        self.now = datetime.now().strftime("%Y-%m-%d %H:%M")

    def _header(self, title: str, subtitle: str = "") -> str:
        sub = subtitle or f"Generado el {self.now} | {self.company.razon_social or 'N/D'}"
        return f"""
<div class="header">
  <h1><span class="brand">KLAR</span> Compliance - {title}</h1>
  <div class="subtitle">{sub}</div>
</div>"""

    def _footer(self) -> str:
        return f"""
<div class="footer">
  KLAR Compliance Platform &copy; 2026 | Reporte generado el {self.now}
  {f' | {self.company.razon_social}' if self.company.razon_social else ''}
</div>"""

    def _kpi_cards(self) -> str:
        score = self.ctx.compliance_score
        maturity = self.ctx.maturity_level.value if hasattr(self.ctx.maturity_level, "value") else self.ctx.maturity_level
        risks = len(self.ctx.risks)
        crit_risks = sum(1 for r in self.ctx.risks if r.prioridad in ("Crítica", "Crítico"))
        policies = len(self.ctx.policies)
        procedures = len(self.ctx.procedures)
        courses = len(self.ctx.courses)
        evidence = len(self.ctx.evidence_records)

        score_color = _score_color(score)
        progress_cls = _progress_class(score)
        maturity_colors = {1: COLORS["danger"], 2: COLORS["warning"], 3: COLORS["accent"], 4: COLORS["success"], 5: COLORS["success"]}

        return f"""
<div class="section">
  <div class="section-title">Indicadores Clave</div>
  <div class="card-grid card-grid-4">
    <div class="kpi-card kpi-accent">
      <div class="kpi-label">Compliance Score</div>
      <div class="kpi-value" style="color:{score_color}">{score:.0f}/100</div>
      <div class="progress-bar-container">
        <div class="progress-bar {progress_cls}" style="width:{score}%"></div>
      </div>
      <div class="kpi-sub">{'Cumplimiento aceptable' if score >= 70 else 'Requiere mejora'}</div>
    </div>
    <div class="kpi-card kpi-warning">
      <div class="kpi-label">Nivel de Madurez</div>
      <div class="kpi-value" style="color:{maturity_colors.get(maturity, COLORS['muted'])}">{maturity}/5</div>
      <div class="progress-bar-container">
        <div class="progress-bar progress-accent" style="width:{maturity*20}%"></div>
      </div>
      <div class="kpi-sub">{_maturity_label(self.ctx.maturity_level)}</div>
    </div>
    <div class="kpi-card kpi-danger">
      <div class="kpi-label">Riesgos Identificados</div>
      <div class="kpi-value" style="color:{COLORS['danger'] if crit_risks > 0 else COLORS['warning']}">{risks}</div>
      <div class="kpi-sub">{crit_risks} criticos, {sum(1 for r in self.ctx.risks if r.prioridad in ('Alta', 'Alto'))} altos</div>
    </div>
    <div class="kpi-card kpi-success">
      <div class="kpi-label">Documentos Generados</div>
      <div class="kpi-value" style="color:{COLORS['accent']}">{policies + procedures + courses}</div>
      <div class="kpi-sub">{policies} politicas, {procedures} procedimientos, {courses} cursos</div>
    </div>
  </div>
</div>"""

    def _roadmap_overview(self) -> str:
        quarters = [
            ("Q1 - Fundamentos", [
                "Due Diligence corporativa",
                "Evaluacion de compliance score",
                "Codigo de Etica y Conducta",
                "Politica Anticorrupcion",
            ]),
            ("Q2 - Estructuracion", [
                "Matriz de riesgos completa",
                "Politicas clave (AML, datos, compras)",
                "Procedimientos operativos",
                "Programa de capacitacion",
            ]),
            ("Q3 - Fortalecimiento", [
                "Canal de denuncias operativo",
                "Sistema de evidencias",
                "Monitoreo continuo",
                "Auditoria interna del programa",
            ]),
            ("Q4 - Optimizacion", [
                "Revision y mejora continua",
                "Dashboard de indicadores",
                "Evaluacion de madurez avanzada",
                "Preparacion para certificacion",
            ]),
        ]
        items = ""
        for quarter, tasks in quarters:
            task_html = "".join(f"<li>{t}</li>" for t in tasks)
            items += f"""
    <div class="timeline-item">
      <div class="timeline-quarter">{quarter}</div>
      <ul style="list-style:none;padding:0">{"".join(f'<li style="padding:2px 0;font-size:13px">&#10003; {t}</li>' for t in tasks)}</ul>
    </div>"""
        return f"""
<div class="section">
  <div class="section-title">Roadmap de Implementacion</div>
  <div class="card">
    <div class="timeline">{items}</div>
  </div>
</div>"""

    def _risk_summary_table(self, max_rows: int = 0) -> str:
        risks = sorted(self.ctx.risks, key=lambda r: r.riesgo_residual, reverse=True)
        if max_rows:
            risks = risks[:max_rows]
        rows = ""
        for r in risks:
            risk_level = "Bajo"
            rr = r.riesgo_residual
            if rr >= 12:
                risk_level = "Critico"
            elif rr >= 8:
                risk_level = "Alto"
            elif rr >= 4:
                risk_level = "Medio"
            rows += f"""<tr>
  <td><strong>{_safe_str(r.risk_id)}</strong></td>
  <td>{_safe_str(r.categoria)}</td>
  <td>{_safe_str(r.descripcion)[:80]}</td>
  <td>{r.probabilidad:.1f}</td>
  <td>{r.impacto:.1f}</td>
  <td><strong>{r.riesgo_residual:.1f}</strong></td>
  <td>{_badge_for_risk(risk_level)}</td>
  <td>{_safe_str(r.prioridad)}</td>
</tr>"""
        return f"""
<table>
  <thead><tr>
    <th>ID</th><th>Categoria</th><th>Descripcion</th>
    <th>Prob.</th><th>Impacto</th><th>Riesgo Res.</th>
    <th>Nivel</th><th>Prioridad</th>
  </tr></thead>
  <tbody>{rows if rows else '<tr><td colspan="8" style="text-align:center;color:{COLORS["muted"]}">No hay riesgos registrados</td></tr>'}</tbody>
</table>"""

    def _policies_summary_table(self) -> str:
        rows = ""
        for p in self.ctx.policies:
            ptype = _safe_str(getattr(p, "tipo", ""))
            rows += f"""<tr>
  <td><strong>{_safe_str(getattr(p, 'policy_id', ''))}</strong></td>
  <td>{_safe_str(getattr(p, 'titulo', ''))}</td>
  <td><span class="tag">{ptype}</span></td>
  <td>{_safe_str(getattr(p, 'version', '1.0'))}</td>
  <td>{_safe_str(getattr(p, 'fecha_generacion', ''))}</td>
  <td><span class="badge badge-success">Generada</span></td>
</tr>"""
        return f"""
<table>
  <thead><tr><th>ID</th><th>Titulo</th><th>Tipo</th><th>Version</th><th>Fecha</th><th>Estado</th></tr></thead>
  <tbody>{rows if rows else '<tr><td colspan="6" style="text-align:center;color:{COLORS["muted"]}">No hay politicas generadas</td></tr>'}</tbody>
</table>"""

    def _agent_status_table(self) -> str:
        rows = ""
        status_badges = {
            AgentStatus.COMPLETED: '<span class="badge badge-success">Completado</span>',
            AgentStatus.RUNNING: '<span class="badge badge-accent">Ejecutando</span>',
            AgentStatus.PENDING: '<span class="badge badge-muted">Pendiente</span>',
            AgentStatus.FAILED: '<span class="badge badge-danger">Fallido</span>',
            AgentStatus.SKIPPED: '<span class="badge badge-muted">Omitido</span>',
        }
        for ex in self.ctx.agent_executions:
            badge = status_badges.get(ex.status, '<span class="badge badge-muted">Desconocido</span>')
            exec_time = f"{ex.execution_time_seconds:.1f}s" if ex.execution_time_seconds else "-"
            rows += f"""<tr>
  <td><strong>{_safe_str(ex.agent_name)}</strong></td>
  <td>{badge}</td>
  <td>{_safe_str(ex.started_at)[:19]}</td>
  <td>{_safe_str(ex.completed_at)[:19]}</td>
  <td>{exec_time}</td>
  <td style="font-size:12px;color:{COLORS['muted']}">{_safe_str(ex.output_summary)[:80]}</td>
</tr>"""
        return f"""
<table>
  <thead><tr><th>Agente</th><th>Estado</th><th>Inicio</th><th>Fin</th><th>Duracion</th><th>Resumen</th></tr></thead>
  <tbody>{rows if rows else '<tr><td colspan="6" style="text-align:center;color:{COLORS["muted"]}">No hay ejecuciones registradas</td></tr>'}</tbody>
</table>"""

    def _risk_distribution_chart(self) -> str:
        categories = {}
        for r in self.ctx.risks:
            cat = r.categoria or "Sin categoria"
            categories[cat] = categories.get(cat, 0) + 1
        if not categories:
            return '<p style="color:{COLORS["muted"]}">No hay datos de distribucion de riesgos</p>'
        max_val = max(categories.values()) if categories else 1
        colors_list = [COLORS["danger"], COLORS["warning"], COLORS["accent"], COLORS["success"], COLORS["accent_light"], COLORS["danger"]]
        bars = ""
        for i, (cat, count) in enumerate(sorted(categories.items(), key=lambda x: -x[1])):
            pct = (count / max_val) * 100
            color = colors_list[i % len(colors_list)]
            bars += f"""
<div class="chart-bar">
  <div class="chart-bar-label">{cat}</div>
  <div class="chart-bar-track">
    <div class="chart-bar-fill" style="width:{pct}%;background:{color}">{count}</div>
  </div>
  <div class="chart-bar-value">{count}</div>
</div>"""
        return bars

    def _heat_map_grid(self) -> str:
        grid = {}
        for r in self.ctx.risks:
            prob = min(max(int(round(r.probabilidad)), 1), 5)
            imp = min(max(int(round(r.impacto)), 1), 5)
            key = (prob, imp)
            grid[key] = grid.get(key, 0) + 1

        prob_labels = ["", "Muy Baja", "Baja", "Media", "Alta", "Muy Alta"]
        imp_labels = ["", "Insignificante", "Menor", "Moderado", "Mayor", "Critico"]
        cells = ""
        for p in range(5, 0, -1):
            for i in range(1, 6):
                val = grid.get((p, i), 0)
                score = p * i
                if score >= 15:
                    heat_cls = "heat-critico"
                elif score >= 10:
                    heat_cls = "heat-alto"
                elif score >= 5:
                    heat_cls = "heat-medio"
                else:
                    heat_cls = "heat-bajo"
                cells += f'<div class="heat-cell {heat_cls}">{val}</div>'
            cells += '<div style="width:100%;height:2px"></div>'

        header_cells = "".join(f'<div style="width:48px;text-align:center;font-size:10px;color:{COLORS["muted"]}">{imp_labels[i]}</div>' for i in range(1, 6))
        return f"""
<div style="display:flex;gap:16px;align-items:flex-start">
  <div style="writing-mode:vertical-lr;transform:rotate(180deg);font-size:11px;color:{COLORS['muted']};font-weight:600;text-align:center;padding:0 4px">PROBABILIDAD &uarr;</div>
  <div>
    <div style="display:flex;gap:4px;margin-bottom:4px;padding-left:0">{header_cells}</div>
    <div style="display:flex;flex-wrap:wrap;gap:0;width:260px">{cells}</div>
    <div style="font-size:11px;color:{COLORS['muted']};text-align:center;margin-top:8px">IMPACTO &rarr;</div>
  </div>
</div>"""

    def _gap_analysis_table(self) -> str:
        gap = self.ctx.gap_analysis
        if not gap:
            return '<p style="color:{COLORS["muted"]}">Analisis de brechas no disponible. Ejecutar el agente de evaluacion de compliance.</p>'
        rows = ""
        areas = gap.get("areas", gap.get("components", {}))
        if isinstance(areas, dict):
            for area_name, data in areas.items():
                if isinstance(data, dict):
                    current = data.get("current", data.get("score", data.get("percentage", 0)))
                    desired = data.get("desired", data.get("target", 100))
                    gap_pct = desired - current if isinstance(current, (int, float)) else 0
                    color = COLORS["success"] if gap_pct <= 10 else COLORS["warning"] if gap_pct <= 30 else COLORS["danger"]
                    rows += f"""<tr>
  <td><strong>{area_name}</strong></td>
  <td>{current:.0f}%</td>
  <td>{desired:.0f}%</td>
  <td style="color:{color};font-weight:600">{gap_pct:.0f}%</td>
  <td>
    <div class="progress-bar-container" style="width:120px;display:inline-block;vertical-align:middle">
      <div class="progress-bar {_progress_class(current)}" style="width:{current}%"></div>
    </div>
    <span style="font-size:12px;margin-left:6px">{current:.0f}%</span>
  </td>
</tr>"""
        if not rows:
            overall = gap.get("overall_score", gap.get("compliance_percentage", self.ctx.compliance_score))
            rows = f"""<tr>
  <td><strong>Compliance General</strong></td>
  <td>{overall:.0f}%</td>
  <td>100%</td>
  <td style="color:{COLORS['danger']};font-weight:600">{100 - overall:.0f}%</td>
  <td>
    <div class="progress-bar-container" style="width:120px;display:inline-block;vertical-align:middle">
      <div class="progress-bar {_progress_class(overall)}" style="width:{overall}%"></div>
    </div>
  </td>
</tr>"""
        return f"""
<table>
  <thead><tr><th>Area</th><th>Estado Actual</th><th>Estado Deseado</th><th>Brecha</th><th>Progreso</th></tr></thead>
  <tbody>{rows}</tbody>
</table>"""

    def _due_diligence_section(self) -> str:
        dd = self.ctx.due_diligence
        scores = [
            ("Financiera", dd.puntuacion_financiera),
            ("Fiscal", dd.puntuacion_fiscal),
            ("Legal", dd.puntuacion_legal),
            ("AML", dd.puntuacion_aml),
            ("Reputacional", dd.puntuacion_reputacional),
            ("Operacional", dd.puntuacion_operacional),
            ("Compliance", dd.puntuacion_compliance),
        ]
        items = ""
        for label, val in scores:
            color = _score_color(val)
            cls = _progress_class(val)
            items += f"""
<div class="chart-bar">
  <div class="chart-bar-label">{label}</div>
  <div class="chart-bar-track">
    <div class="chart-bar-fill" style="width:{val}%;background:{color}">{val:.0f}</div>
  </div>
  <div class="chart-bar-value">{val:.0f}</div>
</div>"""
        return f"""
<div class="section">
  <div class="section-title">Due Diligence - Puntuaciones</div>
  <div class="card">
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:16px">
      <div>
        <span style="font-size:13px;color:{COLORS['muted']}">Puntuacion Total:</span>
        <span style="font-size:24px;font-weight:800;color:{_score_color(dd.puntuacion_total)};margin-left:8px">{dd.puntuacion_total:.1f}</span>
      </div>
      <div>{_badge_for_risk(dd.nivel_riesgo) if dd.nivel_riesgo else '<span class="badge badge-muted">N/D</span>'}</div>
    </div>
    {items}
  </div>
</div>"""

    def _monitoring_alerts_table(self) -> str:
        alerts = self.ctx.monitoring_alerts
        if not alerts:
            return '<p style="color:{COLORS["muted"]}">No hay alertas de monitoreo activas.</p>'
        rows = ""
        sev_badges = {
            "critica": '<span class="badge badge-danger">Critica</span>',
            "critico": '<span class="badge badge-danger">Critico</span>',
            "alta": '<span class="badge badge-warning">Alta</span>',
            "media": '<span class="badge badge-accent">Media</span>',
            "baja": '<span class="badge badge-success">Baja</span>',
        }
        for a in alerts[:20]:
            badge = sev_badges.get((a.severidad or "").lower(), '<span class="badge badge-muted">N/D</span>')
            rows += f"""<tr>
  <td><strong>{_safe_str(a.alert_id)}</strong></td>
  <td>{badge}</td>
  <td>{_safe_str(a.titulo)[:60]}</td>
  <td style="font-size:12px">{_safe_str(a.descripcion)[:100]}</td>
  <td>{_safe_str(a.fecha_deteccion)[:10]}</td>
  <td><span class="badge badge-accent">{_safe_str(a.estado)}</span></td>
</tr>"""
        return f"""
<table>
  <thead><tr><th>ID</th><th>Severidad</th><th>Titulo</th><th>Descripcion</th><th>Fecha</th><th>Estado</th></tr></thead>
  <tbody>{rows}</tbody>
</table>"""

    def _evidence_table(self) -> str:
        rows = ""
        for ev in self.ctx.evidence_records:
            rows += f"""<tr>
  <td><strong>{_safe_str(ev.evidence_id)}</strong></td>
  <td>{_safe_str(ev.tipo)}</td>
  <td>{_safe_str(ev.descripcion)[:60]}</td>
  <td>{_safe_str(ev.responsable)}</td>
  <td>{_safe_str(ev.fecha_creacion)[:10]}</td>
  <td><span class="badge badge-success">{_safe_str(ev.estado)}</span></td>
</tr>"""
        if not rows:
            return '<p style="color:{COLORS["muted"]}">No hay registros de evidencia.</p>'
        return f"""
<table>
  <thead><tr><th>ID</th><th>Tipo</th><th>Descripcion</th><th>Responsable</th><th>Fecha</th><th>Estado</th></tr></thead>
  <tbody>{rows}</tbody>
</table>"""

    # =========================================================================
    # REPORT 1: EXECUTIVE REPORT
    # =========================================================================
    def generate_executive_report(self) -> str:
        score = self.ctx.compliance_score
        maturity = self.ctx.maturity_level.value if hasattr(self.ctx.maturity_level, "value") else self.ctx.maturity_level
        crit_risks = sum(1 for r in self.ctx.risks if r.prioridad in ("Crítica", "Crítico"))
        high_risks = sum(1 for r in self.ctx.risks if r.prioridad in ("Alta", "Alto"))

        risk_summary_rows = ""
        sorted_risks = sorted(self.ctx.risks, key=lambda r: r.riesgo_residual, reverse=True)[:5]
        for r in sorted_risks:
            risk_summary_rows += f"""<tr>
  <td><span class="risk-dot dot-{'critico' if r.riesgo_residual >= 12 else 'alto' if r.riesgo_residual >= 8 else 'medio'}"></span>{_safe_str(r.descripcion)[:70]}</td>
  <td>{r.riesgo_residual:.1f}</td>
  <td>{_badge_for_risk(r.prioridad)}</td>
</tr>"""

        recs = ""
        if score < 50:
            recs_items = [
                ("Critico", "Implementar Codigo de Etica y Politica Anticorrupcion inmediatamente", COLORS["danger"]),
                ("Critico", "Establecer canal de denuncias para cumplimiento Ley 27401", COLORS["danger"]),
                ("Alto", "Desarrollar matriz de riesgos completa", COLORS["warning"]),
                ("Alto", "Generar politicas de compliance prioritarias (AML, datos, compras)", COLORS["warning"]),
                ("Medio", "Implementar programa de capacitacion en cumplimiento", COLORS["accent"]),
                ("Medio", "Establecer sistema de evidencias y monitoreo", COLORS["accent"]),
            ]
        elif score < 70:
            recs_items = [
                ("Alto", "Fortalecer politicas existentes con procedimientos operativos", COLORS["warning"]),
                ("Alto", "Implementar canal de denuncias si no existe", COLORS["warning"]),
                ("Medio", "Expandir programa de capacitacion a todos los niveles", COLORS["accent"]),
                ("Medio", "Establecer monitoreo continuo de indicadores", COLORS["accent"]),
                ("Bajo", "Evaluar oportunidades de automatizacion de controles", COLORS["success"]),
            ]
        else:
            recs_items = [
                ("Medio", "Optimizar procesos de monitoreo existentes", COLORS["accent"]),
                ("Medio", "Avanzar al siguiente nivel de madurez", COLORS["accent"]),
                ("Bajo", "Preparar documentacion para certificacion ISO 37301", COLORS["success"]),
                ("Bajo", "Implementar analisis predictivo de riesgos", COLORS["success"]),
            ]
        for prio, text, color in recs_items:
            recs += f"""
<div style="display:flex;align-items:flex-start;gap:12px;margin:8px 0;padding:12px;background:{COLORS['primary']};border-radius:8px;border-left:3px solid {color}">
  <span class="badge badge-{'danger' if 'Critico' in prio else 'warning' if 'Alto' in prio else 'accent' if 'Medio' in prio else 'success'}">{prio}</span>
  <span style="font-size:14px">{text}</span>
</div>"""

        body = f"""
{self._header("Reporte Ejecutivo de Compliance")}
<div class="container">
  {self._kpi_cards()}

  <div class="section">
    <div class="section-title">Resumen Ejecutivo</div>
    <div class="card">
      <p style="font-size:15px;line-height:1.8">
        <strong>{self.company.razon_social or 'La organizacion'}</strong>
        presenta un nivel de cumplimiento normativo de
        <strong style="color:{_score_color(score)}">{score:.0f}/100</strong>
        con un nivel de madurez
        <strong style="color:{COLORS['accent']}">{_maturity_label(self.ctx.maturity_level)}</strong> (Nivel {maturity}/5).
      </p>
      <p style="font-size:15px;line-height:1.8;margin-top:12px">
        Se han identificado <strong>{len(self.ctx.risks)} riesgos</strong> en total,
        de los cuales <strong style="color:{COLORS['danger']}">{crit_risks} son criticos</strong> y
        <strong style="color:{COLORS['warning']}">{high_risks} son altos</strong>.
        El programa de compliance cuenta con <strong>{len(self.ctx.policies)} politicas</strong>,
        <strong>{len(self.ctx.procedures)} procedimientos</strong> y
        <strong>{len(self.ctx.courses)} cursos de capacitacion</strong> generados.
      </p>
      <p style="font-size:15px;line-height:1.8;margin-top:12px;color:{COLORS['muted']}">
        Due Diligence: Puntuacion total {self.ctx.due_diligence.puntuacion_total:.1f}/100 -
        Riesgo: {self.ctx.due_diligence.nivel_riesgo or 'N/D'}
      </p>
    </div>
  </div>

  <div class="section">
    <div class="section-title">Top 5 Riesgos Principales</div>
    <div class="card" style="padding:0;overflow:hidden">
      <table>
        <thead><tr><th>Riesgo</th><th>Puntuacion</th><th>Prioridad</th></tr></thead>
        <tbody>{risk_summary_rows if risk_summary_rows else '<tr><td colspan="3" style="text-align:center;color:{COLORS["muted"]}">No hay riesgos identificados</td></tr>'}</tbody>
      </table>
    </div>
  </div>

  <div class="section">
    <div class="section-title">Recomendaciones Clave</div>
    {recs}
  </div>

  {self._roadmap_overview()}

  <div class="section">
    <div class="section-title">Estado de Agentes</div>
    <div class="card" style="padding:0;overflow:hidden">
      {self._agent_status_table()}
    </div>
  </div>
</div>
{self._footer()}"""
        return _html_base("Reporte Ejecutivo de Compliance", body)

    # =========================================================================
    # REPORT 2: TECHNICAL REPORT
    # =========================================================================
    def generate_technical_report(self) -> str:
        risk_rows = self._risk_summary_table()
        policies_table = self._policies_summary_table()

        procedures_rows = ""
        for pr in self.ctx.procedures:
            pasos = getattr(pr, "pasos", [])
            procedures_rows += f"""<tr>
  <td><strong>{_safe_str(getattr(pr, 'procedure_id', ''))}</strong></td>
  <td>{_safe_str(getattr(pr, 'titulo', ''))}</td>
  <td>{_safe_str(getattr(pr, 'tipo', ''))}</td>
  <td>{len(pasos)} pasos</td>
  <td>{_safe_str(getattr(pr, 'version', '1.0'))}</td>
</tr>"""
        procedures_table = f"""
<table>
  <thead><tr><th>ID</th><th>Titulo</th><th>Tipo</th><th>Pasos</th><th>Version</th></tr></thead>
  <tbody>{procedures_rows if procedures_rows else '<tr><td colspan="5" style="text-align:center;color:{COLORS["muted"]}">No hay procedimientos generados</td></tr>'}</tbody>
</table>"""

        reg_mapping_rows = ""
        regulatory_refs = [
            ("Ley 27401", "Responsabilidad Penal Empresaria", "Programa de integridad, due diligence", "Critica"),
            ("ISO 37301", "Sistema de Gestion de Cumplimiento", "Politicas, procedimientos, monitoreo", "Alta"),
            ("ISO 37001", "Sistema Anti-Soborno", "Controles anticorrupcion, EDD", "Alta"),
            ("Ley 26.683", "Prevencion de Lavado de Activos", "KYC/CDD, reportes STR, monitoreo", "Critica"),
            ("Ley 25.326", "Proteccion de Datos Personales", "Consentimiento, seguridad, ARCO", "Alta"),
            ("FATF / GAFISUD", "Recomendaciones internacionales", "AML/CFT, listas de sanciones", "Alta"),
            ("FCPA / UK Bribery Act", "Leyes anticorrupcion extranjeras", "Anti-bribery, books & records", "Media"),
            ("COSO", "Marco de Control Interno", "Evaluacion de riesgos, controles", "Media"),
            ("Ley 27555", "Teletrabajo", "Politica de teletrabajo, seguridad", "Media"),
        ]
        for ref, name, scope, priority in regulatory_refs:
            reg_mapping_rows += f"""<tr>
  <td><strong>{ref}</strong></td>
  <td>{name}</td>
  <td>{scope}</td>
  <td>{_badge_for_risk(priority.lower())}</td>
</tr>"""

        evidence = self._evidence_table()

        body = f"""
{self._header("Reporte Tecnico de Compliance")}
<div class="container">
  {self._kpi_cards()}

  <div class="section">
    <div class="section-title">Matriz de Riesgos Completa</div>
    <div class="card" style="padding:0;overflow-x:auto">
      {risk_rows}
    </div>
  </div>

  <div class="section">
    <div class="section-title">Politicas Generadas</div>
    <div class="card" style="padding:0;overflow-x:auto">
      {policies_table}
    </div>
  </div>

  <div class="section">
    <div class="section-title">Procedimientos Generados</div>
    <div class="card" style="padding:0;overflow-x:auto">
      {procedures_table}
    </div>
  </div>

  <div class="section">
    <div class="section-title">Analisis de Brechas (Gap Analysis)</div>
    <div class="card" style="padding:0;overflow-x:auto">
      {self._gap_analysis_table()}
    </div>
  </div>

  <div class="section">
    <div class="section-title">Evidencias de Cumplimiento</div>
    <div class="card" style="padding:0;overflow-x:auto">
      {evidence}
    </div>
  </div>

  <div class="section">
    <div class="section-title">Mapa de Cumplimiento Normativo</div>
    <div class="card" style="padding:0;overflow-x:auto">
      <table>
        <thead><tr><th>Normativa</th><th>Nombre</th><th>Alcance</th><th>Prioridad</th></tr></thead>
        <tbody>{reg_mapping_rows}</tbody>
      </table>
    </div>
  </div>

  {self._due_diligence_section()}

  <div class="section">
    <div class="section-title">Detalle de Ejecucion de Agentes</div>
    <div class="card" style="padding:0;overflow-x:auto">
      {self._agent_status_table()}
    </div>
  </div>
</div>
{self._footer()}"""
        return _html_base("Reporte Tecnico de Compliance", body)

    # =========================================================================
    # REPORT 3: RISK REPORT
    # =========================================================================
    def generate_risk_report(self) -> str:
        heat_map = self._heat_map_grid()
        distribution = self._risk_distribution_chart()

        top10_rows = ""
        sorted_risks = sorted(self.ctx.risks, key=lambda r: r.riesgo_residual, reverse=True)[:10]
        for i, r in enumerate(sorted_risks, 1):
            rr = r.riesgo_residual
            if rr >= 12:
                level = "Critico"
            elif rr >= 8:
                level = "Alto"
            elif rr >= 4:
                level = "Medio"
            else:
                level = "Bajo"
            top10_rows += f"""<tr>
  <td style="text-align:center;font-weight:700;color:{COLORS['accent']}">{i}</td>
  <td><strong>{_safe_str(r.risk_id)}</strong></td>
  <td>{_safe_str(r.categoria)}</td>
  <td>{_safe_str(r.descripcion)[:80]}</td>
  <td>{r.probabilidad:.1f}</td>
  <td>{r.impacto:.1f}</td>
  <td><strong style="font-size:16px">{r.riesgo_residual:.1f}</strong></td>
  <td>{_badge_for_risk(level)}</td>
</tr>"""

        mitigation_rows = ""
        for r in sorted_risks[:10]:
            controls = _safe_str(r.controles_sugeridos)[:120]
            mitigation_rows += f"""<tr>
  <td><strong>{_safe_str(r.risk_id)}</strong></td>
  <td>{_safe_str(r.categoria)}</td>
  <td>{controls}</td>
  <td>{_safe_str(r.normativa_relacionada)[:60]}</td>
  <td>{_safe_str(r.responsable) or 'A definir'}</td>
</tr>"""

        category_stats = {}
        for r in self.ctx.risks:
            cat = r.categoria or "Sin categoria"
            if cat not in category_stats:
                category_stats[cat] = {"total": 0, "critico": 0, "alto": 0, "medio": 0, "bajo": 0}
            category_stats[cat]["total"] += 1
            rr = r.riesgo_residual
            if rr >= 12:
                category_stats[cat]["critico"] += 1
            elif rr >= 8:
                category_stats[cat]["alto"] += 1
            elif rr >= 4:
                category_stats[cat]["medio"] += 1
            else:
                category_stats[cat]["bajo"] += 1
        cat_rows = ""
        for cat, stats in sorted(category_stats.items(), key=lambda x: -x[1]["critico"]):
            cat_rows += f"""<tr>
  <td><strong>{cat}</strong></td>
  <td style="text-align:center">{stats['total']}</td>
  <td style="text-align:center"><span style="color:{COLORS['danger']};font-weight:600">{stats['critico']}</span></td>
  <td style="text-align:center"><span style="color:{COLORS['warning']};font-weight:600">{stats['alto']}</span></td>
  <td style="text-align:center">{stats['medio']}</td>
  <td style="text-align:center">{stats['bajo']}</td>
</tr>"""

        alerts_html = self._monitoring_alerts_table()

        body = f"""
{self._header("Reporte de Riesgos de Compliance")}
<div class="container">
  {self._kpi_cards()}

  <div class="section">
    <div class="section-title">Mapa de Calor de Riesgos</div>
    <div class="card">
      <div style="display:flex;gap:32px;flex-wrap:wrap;align-items:flex-start">
        <div>
          <h3 style="font-size:14px;color:{COLORS['muted']};margin-bottom:12px">Matriz Probabilidad vs Impacto</h3>
          {heat_map}
        </div>
        <div style="flex:1;min-width:300px">
          <h3 style="font-size:14px;color:{COLORS['muted']};margin-bottom:12px">Leyenda</h3>
          <div style="display:flex;gap:12px;flex-wrap:wrap;margin-bottom:16px">
            <div style="display:flex;align-items:center;gap:6px"><div class="heat-cell heat-critico" style="width:24px;height:24px;font-size:10px"></div><span style="font-size:12px">Critico (15-25)</span></div>
            <div style="display:flex;align-items:center;gap:6px"><div class="heat-cell heat-alto" style="width:24px;height:24px;font-size:10px"></div><span style="font-size:12px">Alto (10-14)</span></div>
            <div style="display:flex;align-items:center;gap:6px"><div class="heat-cell heat-medio" style="width:24px;height:24px;font-size:10px"></div><span style="font-size:12px">Medio (5-9)</span></div>
            <div style="display:flex;align-items:center;gap:6px"><div class="heat-cell heat-bajo" style="width:24px;height:24px;font-size:10px"></div><span style="font-size:12px">Bajo (1-4)</span></div>
          </div>
          <h3 style="font-size:14px;color:{COLORS['muted']};margin:16px 0 12px">Riesgos por Categoria</h3>
          {distribution}
        </div>
      </div>
    </div>
  </div>

  <div class="section">
    <div class="section-title">Distribucion por Categoria</div>
    <div class="card" style="padding:0;overflow-x:auto">
      <table>
        <thead><tr><th>Categoria</th><th>Total</th><th>Criticos</th><th>Altos</th><th>Medios</th><th>Bajos</th></tr></thead>
        <tbody>{cat_rows}</tbody>
      </table>
    </div>
  </div>

  <div class="section">
    <div class="section-title">Top 10 Riesgos Criticos</div>
    <div class="card" style="padding:0;overflow-x:auto">
      <table>
        <thead><tr><th>#</th><th>ID</th><th>Categoria</th><th>Descripcion</th><th>Prob.</th><th>Imp.</th><th>Riesgo Res.</th><th>Nivel</th></tr></thead>
        <tbody>{top10_rows if top10_rows else '<tr><td colspan="8" style="text-align:center;color:{COLORS["muted"]}">No hay riesgos identificados</td></tr>'}</tbody>
      </table>
    </div>
  </div>

  <div class="section">
    <div class="section-title">Planes de Mitigacion - Top 10</div>
    <div class="card" style="padding:0;overflow-x:auto">
      <table>
        <thead><tr><th>ID</th><th>Categoria</th><th>Controles Sugeridos</th><th>Normativa</th><th>Responsable</th></tr></thead>
        <tbody>{mitigation_rows if mitigation_rows else '<tr><td colspan="5" style="text-align:center;color:{COLORS["muted"]}">No hay datos de mitigacion</td></tr>'}</tbody>
      </table>
    </div>
  </div>

  <div class="section">
    <div class="section-title">Alertas de Monitoreo</div>
    <div class="card" style="padding:0;overflow-x:auto">
      {alerts_html}
    </div>
  </div>
</div>
{self._footer()}"""
        return _html_base("Reporte de Riesgos", body)

    # =========================================================================
    # REPORT 4: COMPLIANCE DASHBOARD
    # =========================================================================
    def generate_compliance_dashboard(self) -> str:
        score = self.ctx.compliance_score
        maturity = self.ctx.maturity_level.value if hasattr(self.ctx.maturity_level, "value") else self.ctx.maturity_level
        risks = len(self.ctx.risks)
        crit_risks = sum(1 for r in self.ctx.risks if r.prioridad in ("Crítica", "Crítico"))
        policies = len(self.ctx.policies)
        procedures = len(self.ctx.procedures)
        courses = len(self.ctx.courses)
        evidence_count = len(self.ctx.evidence_records)
        alerts_count = len(self.ctx.monitoring_alerts)

        completed_agents = [ex for ex in self.ctx.agent_executions if ex.status == AgentStatus.COMPLETED]
        total_agents = len(self.ctx.agent_executions) if self.ctx.agent_executions else 10
        agent_pct = (len(completed_agents) / total_agents * 100) if total_agents else 0

        score_gauge_angle = (score / 100) * 180
        score_color = _score_color(score)
        maturity_gauge_angle = (maturity / 5) * 180

        categories = {}
        for r in self.ctx.risks:
            cat = r.categoria or "Otro"
            categories[cat] = categories.get(cat, 0) + 1
        pie_total = sum(categories.values()) if categories else 1
        colors_cycle = [COLORS["danger"], COLORS["warning"], COLORS["accent"], COLORS["success"], COLORS["accent_light"], "#a855f7", "#ec4899", "#f97316"]
        legend_items = ""
        bar_chart = ""
        for i, (cat, count) in enumerate(sorted(categories.items(), key=lambda x: -x[1])):
            pct = (count / pie_total) * 100
            color = colors_cycle[i % len(colors_cycle)]
            legend_items += f'<div class="pie-legend-item"><div class="pie-legend-dot" style="background:{color}"></div>{cat}: {count} ({pct:.0f}%)</div>'
            bar_chart += f"""
<div class="chart-bar">
  <div class="chart-bar-label" style="width:160px">{cat}</div>
  <div class="chart-bar-track">
    <div class="chart-bar-fill" style="width:{pct}%;background:{color}">{count}</div>
  </div>
  <div class="chart-bar-value">{pct:.0f}%</div>
</div>"""

        timeline_items = ""
        q1_items = ["Due Diligence", "Codigo de Etica", "Politica Anticorrupcion"]
        q2_items = ["Matriz de Riesgos", "Politicas AML/Datos", "Procedimientos"]
        q3_items = ["Canal Denuncias", "Evidencias", "Monitoreo"]
        q4_items = ["Revision Mejora", "Dashboard KPIs", "Certificacion"]
        now_month = datetime.now().month
        q_map = {1: "Q1", 2: "Q1", 3: "Q1", 4: "Q2", 5: "Q2", 6: "Q2",
                 7: "Q3", 8: "Q3", 9: "Q3", 10: "Q4", 11: "Q4", 12: "Q4"}
        current_q = q_map.get(now_month, "Q1")
        for q_label, items in [("Q1", q1_items), ("Q2", q2_items), ("Q3", q3_items), ("Q4", q4_items)]:
            is_active = q_label == current_q
            items_html = "".join(f'<div style="padding:3px 0;font-size:13px">{"&#10003;" if is_active else "&#9675;"} {item}</div>' for item in items)
            timeline_items += f"""
<div class="timeline-item {'active' if is_active else ''}">
  <div class="timeline-quarter" style="color:{COLORS['accent'] if is_active else COLORS['muted']}">{q_label} {'- Actual' if is_active else ''}</div>
  {items_html}
</div>"""

        agent_rows = ""
        for ex in self.ctx.agent_executions:
            icon = "&#10003;" if ex.status == AgentStatus.COMPLETED else "&#9888;" if ex.status == AgentStatus.FAILED else "&#8987;"
            agent_rows += f"""
<div style="display:flex;align-items:center;gap:10px;padding:6px 0;border-bottom:1px solid {COLORS['border']}">
  <span style="font-size:16px;width:24px;text-align:center">{icon}</span>
  <span style="flex:1;font-size:13px">{_safe_str(ex.agent_name)}</span>
  <span class="badge badge-{'success' if ex.status == AgentStatus.COMPLETED else 'danger' if ex.status == AgentStatus.FAILED else 'muted'}">
    {'OK' if ex.status == AgentStatus.COMPLETED else 'ERR' if ex.status == AgentStatus.FAILED else 'PEND'}
  </span>
</div>"""

        body = f"""
{self._header("Dashboard de Compliance")}
<div class="container">

  <div class="section">
    <div class="section-title">KPIs Principales</div>
    <div class="card-grid card-grid-4">
      <div class="kpi-card kpi-accent">
        <div class="kpi-label">Compliance Score</div>
        <svg viewBox="0 0 200 110" style="width:160px;margin:0 auto">
          <path d="M 20 100 A 80 80 0 0 1 180 100" class="gauge-bg"/>
          <path d="M 20 100 A 80 80 0 0 1 180 100" class="gauge-fill"
                stroke="{score_color}"
                stroke-dasharray="251.2"
                stroke-dashoffset="{251.2 - (score / 100 * 251.2)}"/>
          <text x="100" y="80" text-anchor="middle" fill="{score_color}" font-size="28" font-weight="800" font-family="Inter">{score:.0f}</text>
          <text x="100" y="100" text-anchor="middle" fill="{COLORS['muted']}" font-size="11" font-family="Inter">/100</text>
        </svg>
        <div class="progress-bar-container" style="margin-top:4px">
          <div class="progress-bar {_progress_class(score)}" style="width:{score}%"></div>
        </div>
      </div>
      <div class="kpi-card kpi-warning">
        <div class="kpi-label">Madurez</div>
        <svg viewBox="0 0 200 110" style="width:160px;margin:0 auto">
          <path d="M 20 100 A 80 80 0 0 1 180 100" class="gauge-bg"/>
          <path d="M 20 100 A 80 80 0 0 1 180 100" class="gauge-fill"
                stroke="{COLORS['accent']}"
                stroke-dasharray="251.2"
                stroke-dashoffset="{251.2 - (maturity / 5 * 251.2)}"/>
          <text x="100" y="80" text-anchor="middle" fill="{COLORS['accent']}" font-size="28" font-weight="800" font-family="Inter">{maturity}</text>
          <text x="100" y="100" text-anchor="middle" fill="{COLORS['muted']}" font-size="11" font-family="Inter">/5</text>
        </svg>
        <div style="font-size:13px;font-weight:600;color:{COLORS['accent']};margin-top:4px">{_maturity_label(self.ctx.maturity_level)}</div>
      </div>
      <div class="kpi-card kpi-danger">
        <div class="kpi-label">Riesgos</div>
        <div class="kpi-value" style="color:{COLORS['danger'] if crit_risks > 0 else COLORS['warning']}">{risks}</div>
        <div style="display:flex;gap:8px;justify-content:center;margin-top:8px">
          <span class="badge badge-danger">{crit_risks} Criticos</span>
          <span class="badge badge-warning">{sum(1 for r in self.ctx.risks if r.prioridad in ('Alta', 'Alto'))} Altos</span>
        </div>
      </div>
      <div class="kpi-card kpi-success">
        <div class="kpi-label">Documentos</div>
        <div class="kpi-value" style="color:{COLORS['success']}">{policies + procedures + courses + evidence_count}</div>
        <div style="display:flex;gap:6px;justify-content:center;flex-wrap:wrap;margin-top:8px">
          <span class="badge badge-accent">{policies} Pol.</span>
          <span class="badge badge-accent">{procedures} Proc.</span>
          <span class="badge badge-accent">{courses} Cursos</span>
          <span class="badge badge-accent">{evidence_count} Evid.</span>
        </div>
      </div>
    </div>
  </div>

  <div class="section">
    <div class="section-title">Progreso por Area</div>
    <div class="card">
      <div style="display:flex;gap:8px;margin-bottom:12px">
        <span style="font-size:13px;color:{COLORS['muted']}">Compliance Score:</span>
        <span style="font-size:13px;font-weight:700;color:{score_color}">{score:.0f}%</span>
      </div>
      <div class="progress-bar-container" style="height:20px;border-radius:10px">
        <div class="progress-bar {_progress_class(score)}" style="width:{score}%;border-radius:10px;display:flex;align-items:center;justify-content:center;font-size:12px;font-weight:700">{score:.0f}%</div>
      </div>
      <div style="display:flex;justify-content:space-between;margin-top:6px;font-size:11px;color:{COLORS['muted']}">
        <span>0%</span><span>25%</span><span>50%</span><span>75%</span><span>100%</span>
      </div>
    </div>
  </div>

  <div class="section">
    <div class="card-grid card-grid-2">
      <div>
        <div class="section-title">Distribucion de Riesgos</div>
        <div class="card">
          {bar_chart if bar_chart else '<p style="color:{COLORS["muted"]}">Sin datos de riesgos</p>'}
          <div style="margin-top:16px;display:flex;flex-wrap:wrap;gap:8px">
            {legend_items}
          </div>
        </div>
      </div>
      <div>
        <div class="section-title">Timeline de Accion</div>
        <div class="card">
          <div class="timeline" style="max-height:360px;overflow-y:auto">
            {timeline_items}
          </div>
        </div>
      </div>
    </div>
  </div>

  <div class="section">
    <div class="card-grid card-grid-2">
      <div>
        <div class="section-title">Estado de Agentes</div>
        <div class="card">
          <div style="margin-bottom:12px;display:flex;justify-content:space-between;align-items:center">
            <span style="font-size:13px;color:{COLORS['muted']}">Progreso de Ejecucion</span>
            <span style="font-size:13px;font-weight:700;color:{COLORS['accent']}">{len(completed_agents)}/{total_agents} ({agent_pct:.0f}%)</span>
          </div>
          <div class="progress-bar-container" style="height:12px">
            <div class="progress-bar progress-accent" style="width:{agent_pct}%"></div>
          </div>
          <div style="margin-top:12px">
            {agent_rows if agent_rows else '<p style="color:{COLORS["muted"]}">No hay ejecuciones</p>'}
          </div>
        </div>
      </div>
      <div>
        <div class="section-title">Resumen de Alertas</div>
        <div class="card">
          <div class="card-grid card-grid-2" style="gap:8px">
            <div style="padding:12px;background:{COLORS['danger_bg']};border-radius:8px;text-align:center">
              <div style="font-size:24px;font-weight:800;color:{COLORS['danger']}">{sum(1 for a in self.ctx.monitoring_alerts if a.severidad in ('critica', 'critico'))}</div>
              <div style="font-size:11px;color:{COLORS['muted']}">Criticas</div>
            </div>
            <div style="padding:12px;background:{COLORS['warning_bg']};border-radius:8px;text-align:center">
              <div style="font-size:24px;font-weight:800;color:{COLORS['warning']}">{sum(1 for a in self.ctx.monitoring_alerts if a.severidad == 'alta')}</div>
              <div style="font-size:11px;color:{COLORS['muted']}">Altas</div>
            </div>
            <div style="padding:12px;background:{COLORS['accent_bg']};border-radius:8px;text-align:center">
              <div style="font-size:24px;font-weight:800;color:{COLORS['accent']}">{sum(1 for a in self.ctx.monitoring_alerts if a.severidad == 'media')}</div>
              <div style="font-size:11px;color:{COLORS['muted']}">Medias</div>
            </div>
            <div style="padding:12px;background:{COLORS['success_bg']};border-radius:8px;text-align:center">
              <div style="font-size:24px;font-weight:800;color:{COLORS['success']}">{alerts_count}</div>
              <div style="font-size:11px;color:{COLORS['muted']}">Total</div>
            </div>
          </div>
          <div style="margin-top:12px;padding:12px;background:{COLORS['primary']};border-radius:8px;text-align:center">
            <div style="font-size:12px;color:{COLORS['muted']}">Score de Compliance</div>
            <div style="font-size:28px;font-weight:800;color:{score_color}">{score:.0f}<span style="font-size:14px;color:{COLORS['muted']}">/100</span></div>
          </div>
        </div>
      </div>
    </div>
  </div>
</div>
{self._footer()}"""
        return _html_base("Dashboard de Compliance", body)

    # =========================================================================
    # REPORT 5: ACTION PLAN REPORT
    # =========================================================================
    def generate_action_plan_report(self) -> str:
        action_plan = self.ctx.action_plan
        score = self.ctx.compliance_score

        if action_plan:
            initiatives_rows = ""
            for i, item in enumerate(action_plan, 1):
                if isinstance(item, dict):
                    name = item.get("nombre", item.get("title", item.get("actividad", f"Iniciativa {i}")))
                    priority = item.get("prioridad", item.get("priority", "Media"))
                    responsible = item.get("responsable", item.get("owner", "A definir"))
                    deadline = item.get("plazo", item.get("deadline", item.get("fecha_limite", "Por definir")))
                    status = item.get("estado", item.get("status", "Pendiente"))
                    kpi = item.get("kpi", item.get("indicador", "-"))
                    budget = item.get("presupuesto", item.get("budget", "-"))
                else:
                    name = _safe_str(item)
                    priority = "Media"
                    responsible = "A definir"
                    deadline = "Por definir"
                    status = "Pendiente"
                    kpi = "-"
                    budget = "-"
                initiatives_rows += f"""<tr>
  <td style="text-align:center">{i}</td>
  <td><strong>{name}</strong></td>
  <td>{_badge_for_risk(priority.lower() if isinstance(priority, str) else str(priority))}</td>
  <td>{responsible}</td>
  <td>{deadline}</td>
  <td>{kpi}</td>
  <td>{budget}</td>
  <td><span class="badge badge-accent">{status}</span></td>
</tr>"""
        else:
            initiatives_rows = self._generate_default_action_plan_rows()

        budget_rows = self._generate_budget_rows()
        kpi_rows = self._generate_kpi_rows()

        body = f"""
{self._header("Plan de Accion de Compliance")}
<div class="container">
  {self._kpi_cards()}

  <div class="section">
    <div class="section-title">Resumen del Plan de Accion</div>
    <div class="card">
      <p style="font-size:14px;line-height:1.8">
        El plan de accion para <strong>{self.company.razon_social or 'la organizacion'}</strong>
        se estructura en <strong>4 fases trimestrales</strong> con un enfoque progresivo:
        desde los fundamentos de compliance hasta la optimizacion del programa.
        Compliance Score actual: <strong style="color:{_score_color(score)}">{score:.0f}/100</strong>.
      </p>
      <div class="card-grid card-grid-4" style="margin-top:16px">
        <div style="padding:12px;background:{COLORS['accent_bg']};border-radius:8px;text-align:center">
          <div style="font-size:20px;font-weight:800;color:{COLORS['accent']}">4</div>
          <div style="font-size:11px;color:{COLORS['muted']}">Fases</div>
        </div>
        <div style="padding:12px;background:{COLORS['warning_bg']};border-radius:8px;text-align:center">
          <div style="font-size:20px;font-weight:800;color:{COLORS['warning']}">12</div>
          <div style="font-size:11px;color:{COLORS['muted']}">Meses</div>
        </div>
        <div style="padding:12px;background:{COLORS['danger_bg']};border-radius:8px;text-align:center">
          <div style="font-size:20px;font-weight:800;color:{COLORS['danger']}">{len(self.ctx.risks)}</div>
          <div style="font-size:11px;color:{COLORS['muted']}">Riesgos a Mitigar</div>
        </div>
        <div style="padding:12px;background:{COLORS['success_bg']};border-radius:8px;text-align:center">
          <div style="font-size:20px;font-weight:800;color:{COLORS['success']}">{len(self.ctx.policies) + len(self.ctx.procedures)}</div>
          <div style="font-size:11px;color:{COLORS['muted']}">Docs. a Generar</div>
        </div>
      </div>
    </div>
  </div>

  <div class="section">
    <div class="section-title">Iniciativas por Prioridad</div>
    <div class="card" style="padding:0;overflow-x:auto">
      <table>
        <thead><tr><th>#</th><th>Iniciativa</th><th>Prioridad</th><th>Responsable</th><th>Plazo</th><th>KPI</th><th>Presupuesto</th><th>Estado</th></tr></thead>
        <tbody>{initiatives_rows}</tbody>
      </table>
    </div>
  </div>

  <div class="section">
    <div class="section-title">Cronograma por Trimestre</div>
    <div class="card">
      <div class="timeline">
        <div class="timeline-item active">
          <div class="timeline-quarter">Q1 - Fundamentos (Meses 1-3)</div>
          <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-top:8px">
            <div style="padding:10px;background:{COLORS['primary']};border-radius:6px;border-left:3px solid {COLORS['danger']}">
              <div style="font-size:12px;font-weight:600">Mes 1</div>
              <div style="font-size:12px;color:{COLORS['muted']}">Due Diligence, Codigo de Etica</div>
            </div>
            <div style="padding:10px;background:{COLORS['primary']};border-radius:6px;border-left:3px solid {COLORS['warning']}">
              <div style="font-size:12px;font-weight:600">Mes 2</div>
              <div style="font-size:12px;color:{COLORS['muted']}">Politica Anticorrupcion, AML</div>
            </div>
            <div style="padding:10px;background:{COLORS['primary']};border-radius:6px;border-left:3px solid {COLORS['accent']}">
              <div style="font-size:12px;font-weight:600">Mes 3</div>
              <div style="font-size:12px;color:{COLORS['muted']}">Evaluacion score, roadmap</div>
            </div>
          </div>
        </div>
        <div class="timeline-item">
          <div class="timeline-quarter" style="color:{COLORS['muted']}">Q2 - Estructuracion (Meses 4-6)</div>
          <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-top:8px">
            <div style="padding:10px;background:{COLORS['primary']};border-radius:6px;border-left:3px solid {COLORS['accent']}">
              <div style="font-size:12px;font-weight:600">Mes 4</div>
              <div style="font-size:12px;color:{COLORS['muted']}">Matriz de riesgos completa</div>
            </div>
            <div style="padding:10px;background:{COLORS['primary']};border-radius:6px;border-left:3px solid {COLORS['accent']}">
              <div style="font-size:12px;font-weight:600">Mes 5</div>
              <div style="font-size:12px;color:{COLORS['muted']}">Politicas adicionales</div>
            </div>
            <div style="padding:10px;background:{COLORS['primary']};border-radius:6px;border-left:3px solid {COLORS['accent']}">
              <div style="font-size:12px;font-weight:600">Mes 6</div>
              <div style="font-size:12px;color:{COLORS['muted']}">Procedimientos, capacitacion</div>
            </div>
          </div>
        </div>
        <div class="timeline-item">
          <div class="timeline-quarter" style="color:{COLORS['muted']}">Q3 - Fortalecimiento (Meses 7-9)</div>
          <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-top:8px">
            <div style="padding:10px;background:{COLORS['primary']};border-radius:6px;border-left:3px solid {COLORS['muted']}">
              <div style="font-size:12px;font-weight:600">Mes 7</div>
              <div style="font-size:12px;color:{COLORS['muted']}">Canal de denuncias</div>
            </div>
            <div style="padding:10px;background:{COLORS['primary']};border-radius:6px;border-left:3px solid {COLORS['muted']}">
              <div style="font-size:12px;font-weight:600">Mes 8</div>
              <div style="font-size:12px;color:{COLORS['muted']}">Sistema de evidencias</div>
            </div>
            <div style="padding:10px;background:{COLORS['primary']};border-radius:6px;border-left:3px solid {COLORS['muted']}">
              <div style="font-size:12px;font-weight:600">Mes 9</div>
              <div style="font-size:12px;color:{COLORS['muted']}">Monitoreo, auditoria interna</div>
            </div>
          </div>
        </div>
        <div class="timeline-item">
          <div class="timeline-quarter" style="color:{COLORS['muted']}">Q4 - Optimizacion (Meses 10-12)</div>
          <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-top:8px">
            <div style="padding:10px;background:{COLORS['primary']};border-radius:6px;border-left:3px solid {COLORS['muted']}">
              <div style="font-size:12px;font-weight:600">Mes 10</div>
              <div style="font-size:12px;color:{COLORS['muted']}">Revision y mejora continua</div>
            </div>
            <div style="padding:10px;background:{COLORS['primary']};border-radius:6px;border-left:3px solid {COLORS['muted']}">
              <div style="font-size:12px;font-weight:600">Mes 11</div>
              <div style="font-size:12px;color:{COLORS['muted']}">Dashboard de indicadores</div>
            </div>
            <div style="padding:10px;background:{COLORS['primary']};border-radius:6px;border-left:3px solid {COLORS['muted']}">
              <div style="font-size:12px;font-weight:600">Mes 12</div>
              <div style="font-size:12px;color:{COLORS['muted']}">Evaluacion madurez, certificacion</div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>

  <div class="section">
    <div class="section-title">KPIs por Iniciativa</div>
    <div class="card" style="padding:0;overflow-x:auto">
      <table>
        <thead><tr><th>Iniciativa</th><th>KPI Principal</th><th>Meta</th><th>Frecuencia Medicion</th></tr></thead>
        <tbody>{kpi_rows}</tbody>
      </table>
    </div>
  </div>

  <div class="section">
    <div class="section-title">Estimacion Presupuestaria</div>
    <div class="card" style="padding:0;overflow-x:auto">
      <table>
        <thead><tr><th>Fase</th><th>Concepto</th><th>Estimacion</th><th>Observaciones</th></tr></thead>
        <tbody>{budget_rows}</tbody>
      </table>
    </div>
  </div>
</div>
{self._footer()}"""
        return _html_base("Plan de Accion de Compliance", body)

    def _generate_default_action_plan_rows(self) -> str:
        default_plan = [
            ("Codigo de Etica y Conducta", "Critica", "Direccion / Compliance", "Mes 1", "Codigo aprobado y comunicado", "Interno"),
            ("Politica Anticorrupcion", "Critica", "Compliance / Legal", "Mes 1-2", "Politica aprobada y operativa", "Interno"),
            ("Politica AML", "Critica", "Compliance / Finanzas", "Mes 2", "Politica implementada", "Interno"),
            ("Evaluacion de Due Diligence", "Alta", "Compliance", "Mes 1", "DD completada al 100%", "Interno"),
            ("Matriz de Riesgos", "Alta", "Compliance / Direccion", "Mes 2-3", "Matriz documentada y revisada", "Interno"),
            ("Politica de Proteccion de Datos", "Alta", "TI / Legal", "Mes 3", "Politica RGPD/Ley 25326 OK", "Externo"),
            ("Politica de Compras", "Alta", "Compras / Compliance", "Mes 3-4", "Politica operativa", "Interno"),
            ("Programa de Capacitacion", "Alta", "RRHH / Compliance", "Mes 4-6", "100% empleados capacitados", "Interno"),
            ("Canal de Denuncias", "Alta", "Compliance / TI", "Mes 7", "Canal operativo 24/7", "Externo"),
            ("Procedimientos Operativos", "Media", "Compliance / Areas", "Mes 5-6", "Procedimientos documentados", "Interno"),
            ("Sistema de Evidencias", "Media", "Compliance", "Mes 8", "Sistema funcional", "Interno"),
            ("Monitoreo Continuo", "Media", "Compliance", "Mes 9", "Dashboard activo", "Interno"),
            ("Auditoria Interna del Programa", "Media", "Auditoria / Compliance", "Mes 9-10", "Primer informe de auditoria", "Externo"),
            ("Evaluacion de Madurez", "Media", "Compliance / Direccion", "Mes 11", "Nivel 3+ alcanzado", "Interno"),
            ("Certificacion ISO 37301", "Baja", "Compliance / Externo", "Mes 12", "Pre-audit completada", "Externo"),
        ]
        rows = ""
        for i, (name, prio, resp, deadline, kpi, budget) in enumerate(default_plan, 1):
            rows += f"""<tr>
  <td style="text-align:center">{i}</td>
  <td><strong>{name}</strong></td>
  <td>{_badge_for_risk(prio.lower())}</td>
  <td>{resp}</td>
  <td>{deadline}</td>
  <td>{kpi}</td>
  <td>{budget}</td>
  <td><span class="badge badge-accent">Pendiente</span></td>
</tr>"""
        return rows

    def _generate_budget_rows(self) -> str:
        items = [
            ("Q1 - Fundamentos", "Software compliance, consultoria inicial", "USD 15,000 - 25,000", "Herramientas digitales basicas"),
            ("Q1 - Fundamentos", "Honorarios legales (politicas)", "USD 8,000 - 15,000", "Revision y aprobacion de documentos"),
            ("Q1 - Fundamentos", "Capacitacion inicial", "USD 3,000 - 5,000", "Programa de e-learning o presencial"),
            ("Q2 - Estructuracion", "Plataforma de monitoreo", "USD 10,000 - 20,000", "Dashboard y alertas automatizadas"),
            ("Q2 - Estructuracion", "Consultoria especializada", "USD 12,000 - 18,000", "Apoyo en matriz de riesgos y politicas"),
            ("Q3 - Fortalecimiento", "Canal de denuncias", "USD 5,000 - 12,000", "Plataforma tercero o desarrollo interno"),
            ("Q3 - Fortalecimiento", "Auditoria interna", "USD 8,000 - 15,000", "Primera revision del programa"),
            ("Q4 - Optimizacion", "Evaluacion de madurez", "USD 5,000 - 10,000", "Evaluacion externa o interna"),
            ("Q4 - Optimizacion", "Preparacion certificacion", "USD 10,000 - 20,000", "ISO 37301 pre-audit"),
        ]
        rows = ""
        for phase, concept, amount, notes in items:
            rows += f"""<tr>
  <td><span class="tag">{phase}</span></td>
  <td>{concept}</td>
  <td><strong>{amount}</strong></td>
  <td style="font-size:12px;color:{COLORS['muted']}">{notes}</td>
</tr>"""
        rows += f"""<tr style="background:{COLORS['primary']}">
  <td colspan="2"><strong>TOTAL ESTIMADO (12 meses)</strong></td>
  <td><strong style="color:{COLORS['accent']};font-size:16px">USD 76,000 - 140,000</strong></td>
  <td style="font-size:12px;color:{COLORS['muted']}">Varia segun tamano y complejidad de la organizacion</td>
</tr>"""
        return rows

    def _generate_kpi_rows(self) -> str:
        kpis = [
            ("Codigo de Etica", "% de empleados que firman declaracion", "100%", "Mensual"),
            ("Politicas de Compliance", "Politicas aprobadas / total requeridas", "100%", "Mensual"),
            ("Capacitacion", "% de empleados capacitados en compliance", ">= 95%", "Trimestral"),
            ("Canal de Denuncias", "Tiempo promedio de respuesta a denuncias", "<= 5 dias habiles", "Mensual"),
            ("Matriz de Riesgos", "Riesgos criticos con plan de mitigacion", "100%", "Trimestral"),
            ("Auditoria", "Hallazgos mayores cerrados en plazo", ">= 90%", "Semestral"),
            ("Evidencias", "Evidencias actualizadas / total requeridas", "100%", "Mensual"),
            ("Monitoreo", "Alertas criticas atendidas en 48h", "100%", "Semanal"),
            ("Due Diligence", "Terceros de riesgo con DD completada", "100%", "Trimestral"),
            ("Madurez", "Nivel de madurez alcanzado", ">= Nivel 3", "Anual"),
        ]
        rows = ""
        for initiative, kpi, target, freq in kpis:
            rows += f"""<tr>
  <td><strong>{initiative}</strong></td>
  <td>{kpi}</td>
  <td><strong style="color:{COLORS['accent']}">{target}</strong></td>
  <td>{freq}</td>
</tr>"""
        return rows

    # =========================================================================
    # REPORT 6: GAP ANALYSIS REPORT
    # =========================================================================
    def generate_gap_analysis_report(self) -> str:
        gap = self.ctx.gap_analysis
        score = self.ctx.compliance_score
        maturity = self.ctx.maturity_level.value if hasattr(self.ctx.maturity_level, "value") else self.ctx.maturity_level

        gap_table = self._gap_analysis_table()

        coso_components = [
            ("Ambiente de Control", 30),
            ("Evaluacion de Riesgos", 25),
            ("Actividades de Control", 20),
            ("Informacion y Comunicacion", 15),
            ("Actividades de Seguimiento", 10),
        ]
        iso_components = [
            ("Contexto de la Organizacion", 15),
            ("Liderazgo y Compromiso", 20),
            ("Planificacion", 20),
            ("Soporte", 20),
            ("Evaluacion del Desempeno", 15),
            ("Mejora Continua", 10),
        ]

        def _component_rows(components, base_pct):
            rows = ""
            for name, weight in components:
                current = min(score + (hash(name) % 20 - 10), 100)
                current = max(current, 0)
                desired = 100
                gap_val = desired - current
                color = COLORS["success"] if current >= 80 else COLORS["warning"] if current >= 50 else COLORS["danger"]
                rows += f"""<tr>
  <td><strong>{name}</strong></td>
  <td>{current:.0f}%</td>
  <td>{desired}%</td>
  <td style="color:{color};font-weight:600">{gap_val:.0f}%</td>
  <td>{weight}%</td>
  <td>
    <div class="progress-bar-container" style="width:140px;display:inline-block;vertical-align:middle">
      <div class="progress-bar {_progress_class(current)}" style="width:{current}%"></div>
    </div>
  </td>
</tr>"""
            return rows

        coso_rows = _component_rows(coso_components, 20)
        iso_rows = _component_rows(iso_components, 15)

        priority_gaps = ""
        gap_items = [
            ("Sin programa de integridad formal", "Critica", "Implementar Codigo de Etica y programa de integridad segun Ley 27401", "Ley 27401, ISO 37301"),
            ("Sin politicas de compliance documentadas", "Critica", "Generar politicas prioritarias (anticorrupcion, AML, datos)", "ISO 37301, ISO 37001"),
            ("Canal de denuncias inexistente", "Critica", "Implementar canal multiple (telefono, email, web)", "Ley 27401"),
            ("Matriz de riesgos no actualizada", "Alta", "Desarrollar matriz de riesgos completa con metodologia", "COSO, ISO 37301"),
            ("Capacitacion de compliance inexistente", "Alta", "Programa de capacitacion anual con evaluacion", "Ley 27401, ISO 37301"),
            ("Sin sistema de monitoreo", "Alta", "Implementar dashboard de indicadores y alertas", "ISO 37301"),
            ("Evidencias de compliance no documentadas", "Media", "Sistema de gestion documental para evidencias", "ISO 37301"),
            ("Procedimientos operativos ausentes", "Media", "Documentar procedimientos clave de compliance", "COSO"),
        ]
        for gap_name, prio, remediation, refs in priority_gaps:
            priority_gaps_html = f"""
<div style="padding:16px;margin:8px 0;background:{COLORS['primary']};border-radius:8px;border-left:3px solid {COLORS['danger'] if 'Critica' in prio else COLORS['warning'] if 'Alta' in prio else COLORS['accent']}">
  <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px">
    <strong style="font-size:14px">{gap_name}</strong>
    {_badge_for_risk(prio.lower())}
  </div>
  <p style="font-size:13px;color:{COLORS['muted']};margin:0"><strong>Remediacion:</strong> {remediation}</p>
  <p style="font-size:12px;color:{COLORS['muted']};margin:4px 0 0"><strong>Normativa:</strong> <span class="tag">{refs}</span></p>
</div>"""

        maturity_gaps = ""
        maturity_levels = [
            (1, "Inicial", "Sin politicas formales, procesos ad-hoc", score < 30),
            (2, "En Desarrollo", "Politicas basicas, implementacion parcial", 30 <= score < 50),
            (3, "Definido", "Politicas documentadas, capacitacion regular", 50 <= score < 70),
            (4, "Gestionado", "Indicadores, monitoreo continuo, mejoras", 70 <= score < 85),
            (5, "Optimizado", "Cultura integrada, analisis predictivo", score >= 85),
        ]
        for lvl, name, desc, is_current in maturity_levels:
            border_color = COLORS["accent"] if is_current else "transparent"
            bg = COLORS["accent_bg"] if is_current else COLORS["primary"]
            badge = '<span class="badge badge-accent">Actual</span>' if is_current else ""
            maturity_gaps += f"""
<div style="padding:12px 16px;margin:6px 0;background:{bg};border-radius:8px;border-left:3px solid {border_color};display:flex;justify-content:space-between;align-items:center">
  <div>
    <span style="font-weight:700">Nivel {lvl} - {name}</span>
    <span style="font-size:12px;color:{COLORS['muted']};margin-left:8px">{desc}</span>
  </div>
  {badge}
</div>"""

        body = f"""
{self._header("Analisis de Brechas de Compliance")}
<div class="container">
  {self._kpi_cards()}

  <div class="section">
    <div class="section-title">Estado Actual vs Estado Deseado</div>
    <div class="card" style="padding:0;overflow-x:auto">
      {gap_table}
    </div>
  </div>

  <div class="section">
    <div class="section-title">Brechas por Framework - COSO</div>
    <div class="card" style="padding:0;overflow-x:auto">
      <table>
        <thead><tr><th>Componente</th><th>Actual</th><th>Deseado</th><th>Brecha</th><th>Peso</th><th>Progreso</th></tr></thead>
        <tbody>{coso_rows}</tbody>
      </table>
    </div>
  </div>

  <div class="section">
    <div class="section-title">Brechas por Framework - ISO 37301</div>
    <div class="card" style="padding:0;overflow-x:auto">
      <table>
        <thead><tr><th>Componente</th><th>Actual</th><th>Deseado</th><th>Brecha</th><th>Peso</th><th>Progreso</th></tr></thead>
        <tbody>{iso_rows}</tbody>
      </table>
    </div>
  </div>

  <div class="section">
    <div class="section-title">Brechas por Prioridad</div>
    <div class="card-grid card-grid-2">
      <div>
        <h3 style="font-size:14px;color:{COLORS['danger']};margin-bottom:12px">&#9888; Brechas Criticas</h3>
        {"".join(f'<div style="padding:10px;margin:6px 0;background:{COLORS["danger_bg"]};border-radius:6px;border-left:3px solid {COLORS["danger"]}">{g}</div>' for g in [f'<strong>{name}</strong> - {rem}' for name, prio, rem, _ in priority_gaps if prio == "Critica"])}
      </div>
      <div>
        <h3 style="font-size:14px;color:{COLORS['warning']};margin-bottom:12px">&#9888; Brechas Altas</h3>
        {"".join(f'<div style="padding:10px;margin:6px 0;background:{COLORS["warning_bg"]};border-radius:6px;border-left:3px solid {COLORS["warning"]}">{g}</div>' for g in [f'<strong>{name}</strong> - {rem}' for name, prio, rem, _ in priority_gaps if prio == "Alta"])}
      </div>
    </div>
  </div>

  <div class="section">
    <div class="section-title">Plan de Remediacion</div>
    <div class="card">
      {"".join(f'<div style="padding:16px;margin:8px 0;background:{COLORS["primary"]};border-radius:8px;border-left:3px solid {COLORS["danger"] if "Critica" in prio else COLORS["warning"] if "Alta" in prio else COLORS["accent"]}"><div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px"><strong style="font-size:14px">{name}</strong>{_badge_for_risk(prio.lower())}</div><p style="font-size:13px;color:{COLORS["muted"]};margin:0"><strong>Remediacion:</strong> {rem}</p><p style="font-size:12px;color:{COLORS["muted"]};margin:4px 0 0"><strong>Normativa:</strong> <span class="tag">{refs}</span></p></div>' for name, prio, rem, refs in priority_gaps)}
    </div>
  </div>

  <div class="section">
    <div class="section-title">Niveles de Madurez - Brechas</div>
    <div class="card">
      {maturity_gaps}
      <div style="margin-top:16px;padding:16px;background:{COLORS['accent_bg']};border-radius:8px;border:1px dashed {COLORS['accent']}">
        <p style="font-size:14px;color:{COLORS['text']}">
          <strong>Nivel actual:</strong> Nivel {maturity} - {_maturity_label(self.ctx.maturity_level)} |
          <strong>Compliance Score:</strong> <span style="color:{_score_color(score)}">{score:.0f}/100</span> |
          <strong>Proximo objetivo:</strong> Nivel {min(maturity + 1, 5)} ({_maturity_label(type('', (), {'value': min(maturity + 1, 5)})())})
        </p>
        <p style="font-size:13px;color:{COLORS['muted']};margin-top:8px">
          Para avanzar al siguiente nivel de madurez, se requiere cerrar las brechas criticas
          y establecer procesos documentados y medidos en todas las areas de compliance.
        </p>
      </div>
    </div>
  </div>
</div>
{self._footer()}"""
        return _html_base("Analisis de Brechas de Compliance", body)

    # =========================================================================
    # CONVENIENCE: GENERATE ALL REPORTS
    # =========================================================================
    def generate_all_reports(self) -> dict:
        return {
            "executive": self.generate_executive_report(),
            "technical": self.generate_technical_report(),
            "risk": self.generate_risk_report(),
            "dashboard": self.generate_compliance_dashboard(),
            "action_plan": self.generate_action_plan_report(),
            "gap_analysis": self.generate_gap_analysis_report(),
        }

    def save_report(self, html_content: str, filename: str, output_dir: str = "") -> str:
        if not output_dir:
            output_dir = str(Path(__file__).parent)
        filepath = Path(output_dir) / filename
        filepath.parent.mkdir(parents=True, exist_ok=True)
        filepath.write_text(html_content, encoding="utf-8")
        return str(filepath)
