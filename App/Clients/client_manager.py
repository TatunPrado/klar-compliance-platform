"""
Klar Compliance Platform - Client Management
ClientManager for CRUD + context loading; ClientWorkspace for filesystem structure.
"""
import json
import shutil
from datetime import datetime
from pathlib import Path
from typing import List, Optional

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from Config.settings import config
from Database.database import DatabaseManager
from Shared.models import (
    ComplianceContext,
    CompanyProfile,
    ComplianceMaturity,
    DueDiligenceResult,
    RiskItem,
    PolicyDocument,
    ProcedureDocument,
    CourseModule,
    EvidenceRecord,
    MonitoringAlert,
    AgentExecution,
)
from Utils.helpers import (
    generate_id,
    format_datetime,
    safe_json_parse,
    ensure_dir,
    safe_write_json,
    safe_read_json,
)


WORKSPACE_STRUCTURE = [
    "DueDiligence",
    "Policies",
    "Procedures",
    "Courses",
    "Evidence",
    "RiskMatrix",
    "Reports",
    "History",
]


class ClientWorkspace:
    """Filesystem workspace for a single client."""

    def __init__(self):
        self.base_clients_dir = config.CLIENTS_DIR

    def get_client_path(self, client_id: str) -> Path:
        path = self.base_clients_dir / client_id
        ensure_dir(path)
        return path

    def init_workspace(self, client_id: str) -> Path:
        client_path = self.get_client_path(client_id)
        for sub in WORKSPACE_STRUCTURE:
            ensure_dir(client_path / sub)
        meta_path = client_path / "workspace_meta.json"
        if not meta_path.exists():
            safe_write_json(meta_path, {
                "client_id": client_id,
                "created_at": format_datetime(),
                "structure": WORKSPACE_STRUCTURE,
            })
        return client_path

    def get_sub_path(self, client_id: str, subfolder: str) -> Path:
        path = self.get_client_path(client_id) / subfolder
        ensure_dir(path)
        return path

    def save_file(self, client_id: str, subfolder: str, filename: str, content: str) -> Path:
        file_path = self.get_sub_path(client_id, subfolder) / filename
        file_path.write_text(content, encoding="utf-8")
        return file_path

    def read_file(self, client_id: str, subfolder: str, filename: str) -> Optional[str]:
        file_path = self.get_sub_path(client_id, subfolder) / filename
        if not file_path.exists():
            return None
        return file_path.read_text(encoding="utf-8")

    def list_files(self, client_id: str, subfolder: str) -> List[str]:
        folder = self.get_sub_path(client_id, subfolder)
        return [f.name for f in folder.iterdir() if f.is_file()]

    def delete_file(self, client_id: str, subfolder: str, filename: str) -> bool:
        file_path = self.get_sub_path(client_id, subfolder) / filename
        if file_path.exists():
            file_path.unlink()
            return True
        return False

    def archive_client(self, client_id: str) -> Optional[Path]:
        client_path = self.get_client_path(client_id)
        if not client_path.exists():
            return None
        archive_path = client_path.parent / f"{client_id}_archived_{format_datetime().replace(':', '-')}"
        shutil.make_archive(str(archive_path), "zip", root_dir=str(client_path))
        return Path(str(archive_path) + ".zip")

    def remove_workspace(self, client_id: str) -> bool:
        client_path = self.get_client_path(client_id)
        if not client_path.exists():
            return False
        shutil.rmtree(client_path)
        return True


class ClientManager:
    """High-level client management: CRUD, context loading, workspace init."""

    def __init__(self, db: Optional[DatabaseManager] = None):
        self.db = db or DatabaseManager()
        self.db.create_tables()
        self.workspace = ClientWorkspace()

    def create_client(self, data: dict) -> str:
        client_id = data.get("id", generate_id())
        data["id"] = client_id
        if not data.get("created_at"):
            data["created_at"] = format_datetime()
        self.db.create_client(data)
        self.workspace.init_workspace(client_id)
        return client_id

    def get_client(self, client_id: str) -> Optional[dict]:
        return self.db.get_client(client_id)

    def list_clients(self) -> List[dict]:
        return self.db.list_clients()

    def update_client(self, client_id: str, data: dict) -> Optional[dict]:
        return self.db.update_client(client_id, data)

    def delete_client(self, client_id: str) -> bool:
        result = self.db.delete_client(client_id)
        if result:
            self.workspace.remove_workspace(client_id)
        return result

    def get_client_context(self, client_id: str) -> Optional[ComplianceContext]:
        client = self.db.get_client(client_id)
        if not client:
            return None

        ctx = ComplianceContext(
            context_id=client_id,
            created_at=client.get("created_at", format_datetime()),
            updated_at=format_datetime(),
        )

        ctx.company = CompanyProfile(
            company_id=client_id,
            razon_social=client.get("razon_social", ""),
            cuit=client.get("cuit", ""),
            industria=client.get("industria", ""),
            sector=client.get("sector", ""),
            tamano=client.get("tamano", ""),
            empleados=client.get("empleados", 0),
            facturacion_anual=client.get("facturacion", 0.0),
            jurisdiccion=client.get("jurisdiccion", "CABA"),
            pais=client.get("pais", "Argentina"),
        )

        dd_list = self.db.list_due_diligence(client_id)
        if dd_list:
            latest = dd_list[-1]
            ctx.due_diligence = DueDiligenceResult(
                dd_id=latest.get("id", ""),
                fecha_ejecucion=latest.get("fecha", ""),
                estado=latest.get("estado", ""),
                puntuacion_total=latest.get("puntuacion_total", 0.0),
                nivel_riesgo=latest.get("nivel_riesgo", ""),
                datos_crudos=safe_json_parse(latest.get("datos_json", "{}"), {}),
                reporte_completo=latest.get("reporte_text", ""),
            )

        assessments = self.db.list_assessments(client_id)
        if assessments:
            latest = assessments[-1]
            ctx.compliance_score = latest.get("compliance_score", 0.0)
            level = latest.get("maturity_level", 1)
            try:
                ctx.maturity_level = ComplianceMaturity(level)
            except (ValueError, KeyError):
                ctx.maturity_level = ComplianceMaturity.INITIAL
            ctx.maturity_description = latest.get("maturity_description", "")

        risks = self.db.list_risks(client_id)
        for r in risks:
            ctx.risks.append(RiskItem(
                risk_id=r.get("risk_id", ""),
                categoria=r.get("categoria", ""),
                proceso=r.get("proceso", ""),
                area=r.get("area", ""),
                tipo=r.get("tipo", ""),
                descripcion=r.get("descripcion", ""),
                probabilidad=r.get("probabilidad", 0.0),
                impacto=r.get("impacto", 0.0),
                riesgo_inherente=r.get("riesgo_inherente", 0.0),
                riesgo_residual=r.get("riesgo_residual", 0.0),
                prioridad=r.get("prioridad", ""),
                controles_existentes=r.get("controles", ""),
                normativa_relacionada=r.get("normativa", ""),
                estado=r.get("estado", "identificado"),
            ))

        policies = self.db.list_policies(client_id)
        for p in policies:
            ctx.policies.append(PolicyDocument(
                policy_id=p.get("id", ""),
                titulo=p.get("titulo", ""),
                tipo=p.get("tipo", ""),
                version=p.get("version", "1.0"),
                fecha_generacion=p.get("fecha_generacion", ""),
                contenido=p.get("contenido", ""),
                tags=safe_json_parse(p.get("tags_json", "[]"), []),
            ))

        procedures = self.db.list_procedures(client_id)
        for p in procedures:
            ctx.procedures.append(ProcedureDocument(
                procedure_id=p.get("id", ""),
                titulo=p.get("titulo", ""),
                tipo=p.get("tipo", ""),
                version=p.get("version", "1.0"),
                fecha_generacion=p.get("fecha_generacion", ""),
                contenido=p.get("contenido", ""),
            ))

        courses = self.db.list_courses(client_id)
        for c in courses:
            ctx.courses.append(CourseModule(
                course_id=c.get("id", ""),
                titulo=c.get("titulo", ""),
                descripcion=c.get("descripcion", ""),
                duracion_minutos=c.get("duracion", 0),
                contenido=c.get("contenido", ""),
                evaluacion=safe_json_parse(c.get("evaluacion_json", "{}"), {}),
            ))

        evidence = self.db.list_evidence(client_id)
        for e in evidence:
            ctx.evidence_records.append(EvidenceRecord(
                evidence_id=e.get("id", ""),
                tipo=e.get("tipo", ""),
                descripcion=e.get("descripcion", ""),
                fecha_creacion=e.get("fecha", ""),
                responsable=e.get("responsable", ""),
                archivo_path=e.get("archivo_path", ""),
                version=e.get("version", "1.0"),
                estado=e.get("estado", "activo"),
            ))

        alerts = self.db.list_alerts(client_id)
        for a in alerts:
            ctx.monitoring_alerts.append(MonitoringAlert(
                alert_id=a.get("id", ""),
                tipo=a.get("tipo", ""),
                severidad=a.get("severidad", ""),
                titulo=a.get("titulo", ""),
                descripcion=a.get("descripcion", ""),
                fuente=a.get("fuente", ""),
                fecha_deteccion=a.get("fecha_deteccion", ""),
                accion_requerida=a.get("accion_requerida", ""),
                estado=a.get("estado", "nueva"),
            ))

        execs = self.db.list_agent_executions(client_id)
        for ex in execs:
            ctx.agent_executions.append(AgentExecution(
                agent_name=ex.get("agent_name", ""),
                status=ex.get("status", "pendiente"),
                started_at=ex.get("started_at", ""),
                completed_at=ex.get("completed_at", ""),
                input_summary=ex.get("input_summary", ""),
                output_summary=ex.get("output_summary", ""),
                error_message=ex.get("error_message", ""),
            ))

        reports = self.db.list_reports(client_id)
        for r in reports:
            ctx.reports[r.get("tipo", "general")] = {
                "id": r.get("id", ""),
                "titulo": r.get("titulo", ""),
                "contenido": r.get("contenido", ""),
                "formato": r.get("formato", "json"),
                "fecha_generacion": r.get("fecha_generacion", ""),
            }

        return ctx

    def save_context_to_db(self, ctx) -> None:
        if isinstance(ctx, str):
            client_id = ctx
            ctx = self.get_client_context(client_id)
            if ctx is None:
                return
        else:
            client_id = ctx.context_id

        self.db.update_client(client_id, {
            "razon_social": ctx.company.razon_social,
            "cuit": ctx.company.cuit,
            "industria": ctx.company.industria,
            "sector": ctx.company.sector,
            "tamano": ctx.company.tamano,
            "empleados": ctx.company.empleados,
            "facturacion": ctx.company.facturacion_anual,
            "jurisdiccion": ctx.company.jurisdiccion,
            "pais": ctx.company.pais,
        })

        if ctx.due_diligence.dd_id:
            dd_data = {
                "id": ctx.due_diligence.dd_id,
                "client_id": client_id,
                "fecha": ctx.due_diligence.fecha_ejecucion,
                "estado": ctx.due_diligence.estado,
                "puntuacion_total": ctx.due_diligence.puntuacion_total,
                "nivel_riesgo": ctx.due_diligence.nivel_riesgo,
                "datos_json": ctx.due_diligence.datos_crudos,
                "reporte_text": ctx.due_diligence.reporte_completo,
            }
            existing = self.db.get_due_diligence(ctx.due_diligence.dd_id)
            if existing:
                self.db.update_due_diligence(ctx.due_diligence.dd_id, dd_data)
            else:
                self.db.create_due_diligence(dd_data)

        if ctx.compliance_score > 0 or ctx.maturity_level.value > 1:
            assessment_data = {
                "client_id": client_id,
                "dd_id": ctx.due_diligence.dd_id,
                "compliance_score": ctx.compliance_score,
                "maturity_level": ctx.maturity_level.value,
                "maturity_description": ctx.maturity_description,
                "fecha": format_datetime(),
            }
            assessments = self.db.list_assessments(client_id)
            if assessments:
                self.db.update_assessment(assessments[-1]["id"], assessment_data)
            else:
                self.db.create_assessment(assessment_data)

        for risk in ctx.risks:
            self.db.create_risk({
                "client_id": client_id,
                "risk_id": risk.risk_id,
                "categoria": risk.categoria,
                "proceso": risk.proceso,
                "area": risk.area,
                "tipo": risk.tipo,
                "descripcion": risk.descripcion,
                "probabilidad": risk.probabilidad,
                "impacto": risk.impacto,
                "riesgo_inherente": risk.riesgo_inherente,
                "riesgo_residual": risk.riesgo_residual,
                "prioridad": risk.prioridad,
                "controles": risk.controles_existentes,
                "normativa": risk.normativa_relacionada,
                "estado": risk.estado,
            })

        for policy in ctx.policies:
            self.db.create_policy({
                "client_id": client_id,
                "titulo": policy.titulo,
                "tipo": policy.tipo,
                "version": policy.version,
                "contenido": policy.contenido,
                "fecha_generacion": policy.fecha_generacion or format_datetime(),
                "tags_json": policy.tags,
            })

        for proc in ctx.procedures:
            self.db.create_procedure({
                "client_id": client_id,
                "titulo": proc.titulo,
                "tipo": proc.tipo,
                "version": proc.version,
                "contenido": proc.contenido,
                "fecha_generacion": proc.fecha_generacion or format_datetime(),
            })

        for course in ctx.courses:
            self.db.create_course({
                "client_id": client_id,
                "titulo": course.titulo,
                "descripcion": course.descripcion,
                "duracion": course.duracion_minutos,
                "contenido": course.contenido,
                "evaluacion_json": course.evaluacion,
                "fecha_generacion": format_datetime(),
            })

        for ev in ctx.evidence_records:
            self.db.create_evidence({
                "client_id": client_id,
                "tipo": ev.tipo,
                "descripcion": ev.descripcion,
                "fecha": ev.fecha_creacion or format_datetime(),
                "responsable": ev.responsable,
                "archivo_path": ev.archivo_path,
                "version": ev.version,
                "estado": ev.estado,
            })

        for alert in ctx.monitoring_alerts:
            self.db.create_alert({
                "client_id": client_id,
                "tipo": alert.tipo,
                "severidad": alert.severidad,
                "titulo": alert.titulo,
                "descripcion": alert.descripcion,
                "fuente": alert.fuente,
                "fecha_deteccion": alert.fecha_deteccion or format_datetime(),
                "accion_requerida": alert.accion_requerida,
                "estado": alert.estado,
            })

        for ex in ctx.agent_executions:
            self.db.create_agent_execution({
                "client_id": client_id,
                "agent_name": ex.agent_name,
                "status": ex.status.value if hasattr(ex.status, "value") else str(ex.status),
                "started_at": ex.started_at,
                "completed_at": ex.completed_at,
                "input_summary": ex.input_summary,
                "output_summary": ex.output_summary,
                "error_message": ex.error_message,
            })

        for tipo, report in ctx.reports.items():
            self.db.create_report({
                "client_id": client_id,
                "tipo": tipo,
                "titulo": report.get("titulo", ""),
                "contenido": report.get("contenido", ""),
                "formato": report.get("formato", "json"),
                "fecha_generacion": report.get("fecha_generacion", format_datetime()),
            })

    def get_client_path(self, client_id: str) -> Path:
        return self.workspace.get_client_path(client_id)

    def save_client_file(self, client_id: str, subfolder: str, filename: str, content: str) -> Path:
        return self.workspace.save_file(client_id, subfolder, filename, content)

    def read_client_file(self, client_id: str, subfolder: str, filename: str) -> Optional[str]:
        return self.workspace.read_file(client_id, subfolder, filename)

    def list_client_files(self, client_id: str, subfolder: str) -> List[str]:
        return self.workspace.list_files(client_id, subfolder)

    def export_client_json(self, client_id: str) -> str:
        return self.db.export_client_json(client_id)

    def export_client_data(self, client_id: str) -> dict:
        return self.db.export_client_data(client_id)
