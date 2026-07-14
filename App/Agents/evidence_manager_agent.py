"""
Klar Compliance Platform - Evidence Manager Agent
Designs all evidence: training records, versions, minutes, signatures.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import json
import uuid
from datetime import datetime, timedelta

import google.generativeai as genai

from Shared.models import (
    ComplianceContext, EvidenceRecord, DocumentType
)
from Agents.base_agent import BaseComplianceAgent
from PromptLibrary.prompts import PromptLibrary
from Config.settings import ai_config


class EvidenceManagerAgent(BaseComplianceAgent):
    AGENT_NAME = "evidence_manager_agent"
    AGENT_DESCRIPTION = "Diseña y genera todo el plan de evidencia: registros, actas, firmas, versiones"
    REQUIRED_DEPENDENCIES = ["company", "policies", "procedures", "courses"]

    def __init__(self):
        super().__init__()
        self._prompt_lib = PromptLibrary()
        genai.configure()
        self._model = genai.GenerativeModel(ai_config.GEMINI_MODEL)

    def initialize(self):
        self._configure_gemini()

    def _configure_gemini(self):
        try:
            import os
            api_key = os.environ.get("GEMINI_API_KEY", "")
            if api_key:
                genai.configure(api_key=api_key)
                self._model = genai.GenerativeModel(ai_config.GEMINI_MODEL)
        except Exception:
            self._model = None

    def execute(self):
        company = self.context.company
        policies = self.context.policies
        procedures = self.context.procedures
        courses = self.context.courses
        risks = self.context.risks
        dd = self.context.due_diligence

        evidence_records = []

        evidence_records.extend(self._generate_policy_evidence(policies, company))
        evidence_records.extend(self._generate_procedure_evidence(procedures, company))
        evidence_records.extend(self._generate_training_evidence(courses, company))
        evidence_records.extend(self._generate_governance_evidence(company))
        evidence_records.extend(self._generate_dd_evidence(dd, company))
        evidence_records.extend(self._generate_monitoring_evidence(company))
        evidence_records.extend(self._generate_general_evidence(company))

        self.context.evidence_records = evidence_records

    def produce_output(self):
        evidence_by_type = {}
        for ev in self.context.evidence_records:
            tipo = ev.tipo
            if tipo not in evidence_by_type:
                evidence_by_type[tipo] = 0
            evidence_by_type[tipo] += 1

        self.context.shared_knowledge["evidence_plan"] = {
            "total_records": len(self.context.evidence_records),
            "by_type": evidence_by_type,
            "storage_recommendation": "Repositorio digital con backup offsite",
            "retention_policy": "Mínimo 10 años para evidencia de compliance",
        }

    def _generate_policy_evidence(self, policies, company) -> list:
        records = []
        for policy in policies:
            records.append(EvidenceRecord(
                evidence_id=f"EVD-{uuid.uuid4().hex[:8].upper()}",
                tipo="version_documento",
                descripcion=f"Versión {policy.version} de {policy.titulo}",
                fecha_creacion=policy.fecha_generacion,
                responsable="Compliance Officer",
                archivo_path=f"/evidencia/politicas/{policy.policy_id}_v{policy.version}.pdf",
                version=policy.version,
                estado="activo",
                metadata={
                    "policy_id": policy.policy_id,
                    "tipo_politica": policy.tipo,
                    "empresa": company.razon_social,
                    "aprobado_por": "Dirección",
                }
            ))

            records.append(EvidenceRecord(
                evidence_id=f"EVD-{uuid.uuid4().hex[:8].upper()}",
                tipo="acta_aprobacion",
                descripcion=f"Acta de aprobación de {policy.titulo}",
                fecha_creacion=policy.fecha_generacion,
                responsable="Dirección",
                archivo_path=f"/evidencia/politicas/{policy.policy_id}_acta.pdf",
                version="1.0",
                estado="activo",
                metadata={
                    "policy_id": policy.policy_id,
                    "tipo_acta": "aprobacion_politica",
                    "firmantes": ["Director General", "Compliance Officer"],
                    "quorum": "Mayoría simple",
                }
            ))

            records.append(EvidenceRecord(
                evidence_id=f"EVD-{uuid.uuid4().hex[:8].upper()}",
                tipo="firma_director",
                descripcion=f"Firma de aceptación de {policy.titulo}",
                fecha_creacion=policy.fecha_generacion,
                responsable="Dirección",
                archivo_path=f"/evidencia/politicas/{policy.policy_id}_firmas.json",
                version="1.0",
                estado="activo",
                metadata={
                    "policy_id": policy.policy_id,
                    "firmantes_requeridos": ["Director General", "Compliance Officer"],
                    "formato": "firma_digital_o_fisica",
                }
            ))

        return records

    def _generate_procedure_evidence(self, procedures, company) -> list:
        records = []
        for proc in procedures:
            records.append(EvidenceRecord(
                evidence_id=f"EVD-{uuid.uuid4().hex[:8].upper()}",
                tipo="procedimiento_operativo",
                descripcion=f"Procedimiento: {proc.titulo} v{proc.version}",
                fecha_creacion=proc.fecha_generacion,
                responsable="Compliance Officer",
                archivo_path=f"/evidencia/procedimientos/{proc.procedure_id}_v{proc.version}.pdf",
                version=proc.version,
                estado="activo",
                metadata={
                    "procedure_id": proc.procedure_id,
                    "tipo_procedimiento": proc.tipo,
                    "pasos": len(proc.pasos),
                    "responsables": proc.responsables,
                    "evidencia_requerida": proc.evidencia_requerida,
                }
            ))

            records.append(EvidenceRecord(
                evidence_id=f"EVD-{uuid.uuid4().hex[:8].upper()}",
                tipo="acta_implementacion",
                descripcion=f"Acta de implementación de {proc.titulo}",
                fecha_creacion=datetime.now().isoformat(),
                responsable="Compliance Officer",
                archivo_path=f"/evidencia/procedimientos/{proc.procedure_id}_implementacion.pdf",
                version="1.0",
                estado="pendiente",
                metadata={
                    "procedure_id": proc.procedure_id,
                    "fecha_implementacion": (datetime.now() + timedelta(days=30)).strftime('%Y-%m-%d'),
                    "responsable_implementacion": proc.responsables[0] if proc.responsables else "Compliance Officer",
                }
            ))

        return records

    def _generate_training_evidence(self, courses, company) -> list:
        records = []
        for course in courses:
            records.append(EvidenceRecord(
                evidence_id=f"EVD-{uuid.uuid4().hex[:8].upper()}",
                tipo="material_capacitacion",
                descripcion=f"Material del curso: {course.titulo}",
                fecha_creacion=datetime.now().isoformat(),
                responsable="Compliance Officer",
                archivo_path=f"/evidencia/capacitacion/{course.course_id}_material.pdf",
                version="1.0",
                estado="activo",
                metadata={
                    "course_id": course.course_id,
                    "duracion_minutos": course.duracion_minutos,
                    "tiene_evaluacion": bool(course.evaluacion),
                    "objetivos": course.objetivos,
                }
            ))

            records.append(EvidenceRecord(
                evidence_id=f"EVD-{uuid.uuid4().hex[:8].upper()}",
                tipo="evaluacion",
                descripcion=f"Evaluación del curso: {course.titulo}",
                fecha_creacion=datetime.now().isoformat(),
                responsable="Compliance Officer",
                archivo_path=f"/evidencia/capacitacion/{course.course_id}_evaluacion.json",
                version="1.0",
                estado="activo",
                metadata={
                    "course_id": course.course_id,
                    "tipo_evaluacion": course.evaluacion.get("tipo", "multiple_choice"),
                    "preguntas": len(course.evaluacion.get("preguntas", [])),
                    "puntaje_minimo": course.evaluacion.get("puntaje_minimo", 70),
                }
            ))

            records.append(EvidenceRecord(
                evidence_id=f"EVD-{uuid.uuid4().hex[:8].upper()}",
                tipo="certificado_template",
                descripcion=f"Template de certificado: {course.titulo}",
                fecha_creacion=datetime.now().isoformat(),
                responsable="RRHH",
                archivo_path=f"/evidencia/capacitacion/{course.course_id}_certificado.pdf",
                version="1.0",
                estado="activo",
                metadata={
                    "course_id": course.course_id,
                    "template_nombre": course.certificado_template,
                    "campos_variables": ["nombre_empleado", "fecha", "duracion"],
                }
            ))

            records.append(EvidenceRecord(
                evidence_id=f"EVD-{uuid.uuid4().hex[:8].upper()}",
                tipo="registro_asistencia",
                descripcion=f"Registro de asistencia para: {course.titulo}",
                fecha_creacion=datetime.now().isoformat(),
                responsable="RRHH",
                archivo_path=f"/evidencia/capacitacion/{course.course_id}_asistencia.xlsx",
                version="1.0",
                estado="pendiente",
                metadata={
                    "course_id": course.course_id,
                    "formato": "Excel/CSV",
                    "campos": ["nombre", "legajo", "fecha", "firma", "calificacion"],
                    "frecuencia": "Por cada ejecución del curso",
                }
            ))

        return records

    def _generate_governance_evidence(self, company) -> list:
        records = []

        records.append(EvidenceRecord(
            evidence_id=f"EVD-{uuid.uuid4().hex[:8].upper()}",
            tipo="acta_directorio",
            descripcion="Acta de designación de Compliance Officer",
            fecha_creacion=datetime.now().isoformat(),
            responsable="Dirección",
            archivo_path="/evidencia/gobierno/acta_designacion_co.pdf",
            version="1.0",
            estado="pendiente",
            metadata={
                "tipo_acta": "designacion",
                "firmantes": ["Presidente del Directorio"],
                "cargo_designado": "Compliance Officer",
            }
        ))

        records.append(EvidenceRecord(
            evidence_id=f"EVD-{uuid.uuid4().hex[:8].upper()}",
            tipo="acta_directorio",
            descripcion="Acta de aprobación del Código de Ética",
            fecha_creacion=datetime.now().isoformat(),
            responsable="Dirección",
            archivo_path="/evidencia/gobierno/acta_aprobacion_etica.pdf",
            version="1.0",
            estado="pendiente",
            metadata={
                "tipo_acta": "aprobacion",
                "documento": "Código de Ética",
                "firmantes": ["Todos los directores"],
            }
        ))

        records.append(EvidenceRecord(
            evidence_id=f"EVD-{uuid.uuid4().hex[:8].upper()}",
            tipo="estructura_organizacional",
            descripcion="Organigrama con roles de compliance",
            fecha_creacion=datetime.now().isoformat(),
            responsable="RRHH / Compliance",
            archivo_path="/evidencia/gobierno/organigrama_compliance.pdf",
            version="1.0",
            estado="pendiente",
            metadata={
                "contenido": ["Organigrama", "Matriz de responsabilidades", "Cuentas de reporte"],
                "formato": "PDF/Diagrama",
            }
        ))

        records.append(EvidenceRecord(
            evidence_id=f"EVD-{uuid.uuid4().hex[:8].upper()}",
            tipo="declaracion_intereses",
            descripcion="Formulario de Declaración de Intereses (plantilla)",
            fecha_creacion=datetime.now().isoformat(),
            responsable="Compliance Officer",
            archivo_path="/evidencia/gobierno/formulario_intereses.pdf",
            version="1.0",
            estado="pendiente",
            metadata={
                "frecuencia": "Anual",
                "obligatorio_para": "Todos los empleados y directivos",
                "plazo_respuesta": "30 días desde emisión",
            }
        ))

        return records

    def _generate_dd_evidence(self, dd, company) -> list:
        records = []

        records.append(EvidenceRecord(
            evidence_id=f"EVD-{uuid.uuid4().hex[:8].upper()}",
            tipo="reporte_dd",
            descripcion=f"Reporte de Due Diligence {dd.dd_id}",
            fecha_creacion=dd.fecha_ejecucion or datetime.now().isoformat(),
            responsable="Compliance Officer",
            archivo_path=f"/evidencia/dd/{dd.dd_id}_reporte.pdf",
            version="1.0",
            estado="activo",
            metadata={
                "dd_id": dd.dd_id,
                "puntuacion_total": dd.puntuacion_total,
                "nivel_riesgo": dd.nivel_riesgo,
                "hallazgos_count": len(dd.hallazgos),
            }
        ))

        records.append(EvidenceRecord(
            evidence_id=f"EVD-{uuid.uuid4().hex[:8].upper()}",
            tipo="datos_crudos_dd",
            descripcion=f"Datos crudos del Due Diligence {dd.dd_id}",
            fecha_creacion=dd.fecha_ejecucion or datetime.now().isoformat(),
            responsable="Compliance Officer",
            archivo_path=f"/evidencia/dd/{dd.dd_id}_datos.json",
            version="1.0",
            estado="activo",
            metadata={
                "dd_id": dd.dd_id,
                "formato": "JSON",
                "incluir_bcra": True,
                "incluir_afip": True,
            }
        ))

        return records

    def _generate_monitoring_evidence(self, company) -> list:
        records = []

        records.append(EvidenceRecord(
            evidence_id=f"EVD-{uuid.uuid4().hex[:8].upper()}",
            tipo="calendario_monitoreo",
            descripcion="Calendario de monitoreo de compliance",
            fecha_creacion=datetime.now().isoformat(),
            responsable="Compliance Officer",
            archivo_path="/evidencia/monitoreo/calendario.xlsx",
            version="1.0",
            estado="pendiente",
            metadata={
                "revisiones": [
                    {"frecuencia": "Mensual", "actividad": "Revisión de métricas"},
                    {"frecuencia": "Trimestral", "actividad": "Auditoría de políticas"},
                    {"frecuencia": "Semestral", "actividad": "Evaluación de riesgos"},
                    {"frecuencia": "Anual", "actividad": "Revisión integral del programa"},
                ]
            }
        ))

        records.append(EvidenceRecord(
            evidence_id=f"EVD-{uuid.uuid4().hex[:8].upper()}",
            tipo="dashboard_metricas",
            descripcion="Dashboard de métricas de compliance",
            fecha_creacion=datetime.now().isoformat(),
            responsable="Compliance Officer",
            archivo_path="/evidencia/monitoreo/dashboard.html",
            version="1.0",
            estado="pendiente",
            metadata={
                "metricas": [
                    "Compliance Score",
                    "Nivel de Madurez",
                    "Riesgos Críticos",
                    "Capacitaciones Completadas",
                    "Denuncias Recibidas",
                    "Políticas Vigentes",
                ]
            }
        ))

        return records

    def _generate_general_evidence(self, company) -> list:
        records = []

        records.append(EvidenceRecord(
            evidence_id=f"EVD-{uuid.uuid4().hex[:8].upper()}",
            tipo="politica_versionado",
            descripcion="Política de control de versiones de documentos",
            fecha_creacion=datetime.now().isoformat(),
            responsable="Compliance Officer",
            archivo_path="/evidencia/general/politica_versionado.pdf",
            version="1.0",
            estado="activo",
            metadata={
                "reglas": [
                    "Cada documento tiene un solo responsable de versión",
                    "Las versiones se numeran secuencialmente",
                    "Se guardan todas las versiones anteriores",
                    "La versión vigente está marcada como 'activo'",
                ]
            }
        ))

        records.append(EvidenceRecord(
            evidence_id=f"EVD-{uuid.uuid4().hex[:8].upper()}",
            tipo="backup_semanal",
            descripcion="Registro de backup semanal del sistema",
            fecha_creacion=datetime.now().isoformat(),
            responsable="TI / Compliance",
            archivo_path="/evidencia/general/log_backup.log",
            version="1.0",
            estado="pendiente",
            metadata={
                "frecuencia": "Semanal",
                "destino_backup": "Offsite/Cloud",
                "retencion": "10 años mínimo",
            }
        ))

        records.append(EvidenceRecord(
            evidence_id=f"EVD-{uuid.uuid4().hex[:8].upper()}",
            tipo="acuse_recibo_capacitaciones",
            descripcion="Registro de acuse de recibo de capacitaciones por empleados",
            fecha_creacion=datetime.now().isoformat(),
            responsable="RRHH",
            archivo_path="/evidencia/general/acuse_recibo.xlsx",
            version="1.0",
            estado="pendiente",
            metadata={
                "formato": "Excel",
                "campos": ["nombre", "legajo", "curso", "fecha", "calificacion", "firma"],
                "obligatorio_para": "Todos los empleados",
            }
        ))

        records.append(EvidenceRecord(
            evidence_id=f"EVD-{uuid.uuid4().hex[:8].upper()}",
            tipo="registro_firmas_codigo_etica",
            descripcion="Registro de firmas del Código de Ética",
            fecha_creacion=datetime.now().isoformat(),
            responsable="Compliance Officer",
            archivo_path="/evidencia/general/firmas_codigo_etica.xlsx",
            version="1.0",
            estado="pendiente",
            metadata={
                "formato": "Excel",
                "campos": ["nombre", "legajo", "cargo", "fecha_firma", "firma_digital"],
                "firma_obligatoria": True,
                "plazo": "30 días desde aprobación del Código",
            }
        ))

        return records

    def _get_output_summary(self) -> str:
        evidence = self.context.evidence_records
        tipos = set(e.tipo for e in evidence)
        return f"Evidencias: {len(evidence)} registros, {len(tipos)} tipos"
