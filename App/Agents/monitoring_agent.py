"""
Klar Compliance Platform - Monitoring Agent
Programs periodic reviews, detects regulatory changes.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import json
import uuid
from datetime import datetime, timedelta

import google.generativeai as genai

from Shared.models import (
    ComplianceContext, MonitoringAlert, DocumentType
)
from Agents.base_agent import BaseComplianceAgent
from PromptLibrary.prompts import PromptLibrary
from Config.settings import ai_config


class MonitoringAgent(BaseComplianceAgent):
    AGENT_NAME = "monitoring_agent"
    AGENT_DESCRIPTION = "Programa revisiones periódicas, detecta cambios regulatorios y genera alertas"
    REQUIRED_DEPENDENCIES = ["company", "risks"]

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
        risks = self.context.risks
        policies = self.context.policies
        dd = self.context.due_diligence

        alerts = self._generate_initial_alerts(company, risks, policies, dd)
        self.context.monitoring_alerts = alerts

        review_schedule = self._build_review_schedule(company, risks)
        self.context.shared_knowledge["review_schedule"] = review_schedule

        monitoring_config = self._build_monitoring_config(company, risks)
        self.context.shared_knowledge["monitoring_config"] = monitoring_config

    def produce_output(self):
        alerts_by_severity = {}
        for alert in self.context.monitoring_alerts:
            sev = alert.severidad
            if sev not in alerts_by_severity:
                alerts_by_severity[sev] = 0
            alerts_by_severity[sev] += 1

        self.context.shared_knowledge["monitoring_summary"] = {
            "total_alerts": len(self.context.monitoring_alerts),
            "by_severity": alerts_by_severity,
            "next_review": self._next_review_date(),
            "monitoring_frequency": "Trimestral (mínimo)",
        }

    def _generate_initial_alerts(self, company, risks, policies, dd) -> list:
        alerts = []

        alerts.append(MonitoringAlert(
            alert_id=f"ALT-{uuid.uuid4().hex[:8].upper()}",
            tipo="implementacion_inicial",
            severidad="alta",
            titulo="Programa de Compliance en Implementación",
            descripcion=f"El programa de compliance de {company.razon_social} se encuentra en fase de implementación. "
                        f"Compliance Score actual: {self.context.compliance_score}/100. "
                        f"Requiere seguimiento continuo hasta alcanzar nivel de madurez aceptable.",
            fuente="Sistema Interno",
            fecha_deteccion=datetime.now().isoformat(),
            accion_requerida="Seguimiento semanal del plan de implementación",
            estado="nueva"
        ))

        critical_risks = [r for r in risks if r.prioridad == "Crítica"]
        for risk in critical_risks[:5]:
            alerts.append(MonitoringAlert(
                alert_id=f"ALT-{uuid.uuid4().hex[:8].upper()}",
                tipo="riesgo_critico",
                severidad="critica",
                titulo=f"Riesgo Crítico: {risk.descripcion[:80]}",
                descripcion=f"El riesgo {risk.risk_id} ({risk.categoria}) tiene un riesgo residual de {risk.riesgo_residual}. "
                            f"Normativa: {risk.normativa_relacionada}.",
                fuente="Matriz de Riesgos",
                fecha_deteccion=datetime.now().isoformat(),
                accion_requerida="Implementar controles sugeridos y monitoreo mensual",
                estado="nueva"
            ))

        high_risks = [r for r in risks if r.prioridad == "Alta"]
        for risk in high_risks[:3]:
            alerts.append(MonitoringAlert(
                alert_id=f"ALT-{uuid.uuid4().hex[:8].upper()}",
                tipo="riesgo_alto",
                severidad="media",
                titulo=f"Riesgo Alto: {risk.descripcion[:80]}",
                descripcion=f"El riesgo {risk.risk_id} ({risk.categoria}) requiere atención prioritaria. "
                            f"Riesgo residual: {risk.riesgo_residual}.",
                fuente="Matriz de Riesgos",
                fecha_deteccion=datetime.now().isoformat(),
                accion_requerida="Evaluar e implementar controles adicionales",
                estado="nueva"
            ))

        if not policies:
            alerts.append(MonitoringAlert(
                alert_id=f"ALT-{uuid.uuid4().hex[:8].upper()}",
                tipo="politicas_ausentes",
                severidad="critica",
                titulo="Sin Políticas de Compliance Documentadas",
                descripcion=f"{company.razon_social} no cuenta con políticas de compliance formalizadas. "
                            "Esto representa un incumplimiento de la Ley 27401 y ISO 37301.",
                fuente="Evaluación Interna",
                fecha_deteccion=datetime.now().isoformat(),
                accion_requerida="Generar y aprobar políticas de compliance prioritarias",
                estado="nueva"
            ))

        if self.context.maturity_level.value < 3:
            alerts.append(MonitoringAlert(
                alert_id=f"ALT-{uuid.uuid4().hex[:8].upper()}",
                tipo="madurez_baja",
                severidad="alta",
                titulo=f"Nivel de Madurez Bajo: {self.context.maturity_level.name}",
                descripcion=f"El nivel de madurez actual es {self.context.maturity_level.value}/5. "
                            "Se requiere alcanzar al menos nivel 3 (Definido) para cumplimiento mínimo.",
                fuente="Evaluación de Madurez",
                fecha_deteccion=datetime.now().isoformat(),
                accion_requerida="Avanzar al siguiente nivel de madurez en 90 días",
                estado="nueva"
            ))

        alerts.append(MonitoringAlert(
            alert_id=f"ALT-{uuid.uuid4().hex[:8].upper()}",
            tipo="monitoreo_normativo",
            severidad="media",
            titulo="Revisión Normativa Pendiente",
            descripcion=f"Se requiere verificar cambios en: Ley 27401, ISO 37301, "
                        f"Ley 25326, normativa {company.jurisdiccion}. "
                        "Última verificación: Nunca.",
            fuente="Monitoreo Regulatorio",
            fecha_deteccion=datetime.now().isoformat(),
            accion_requerida="Realizar primera revisión de normativa aplicable",
            estado="nueva"
        ))

        return alerts

    def _build_review_schedule(self, company, risks) -> dict:
        critical_count = sum(1 for r in risks if r.prioridad == "Crítica")
        high_count = sum(1 for r in risks if r.prioridad == "Alta")

        if critical_count > 5 or company.industria in ("Finanzas", "Bancos"):
            risk_review = "mensual"
        elif critical_count > 2 or high_count > 5:
            risk_review = "bimestral"
        else:
            risk_review = "trimestral"

        schedule = {
            "revisiones": [
                {
                    "actividad": "Revisión de métricas de compliance",
                    "frecuencia": "Mensual",
                    "responsable": "Compliance Officer",
                    "proxima_revision": (datetime.now() + timedelta(days=30)).strftime('%Y-%m-%d'),
                    "evidencia": "Dashboard actualizado",
                },
                {
                    "actividad": "Revisión de alertas y denuncias",
                    "frecuencia": "Semanal",
                    "responsable": "Compliance Officer",
                    "proxima_revision": (datetime.now() + timedelta(days=7)).strftime('%Y-%m-%d'),
                    "evidencia": "Registro de alertas",
                },
                {
                    "actividad": f"Revisión de matriz de riesgos ({risk_review})",
                    "frecuencia": risk_review.title(),
                    "responsable": "Compliance Officer",
                    "proxima_revision": (datetime.now() + timedelta(days=30)).strftime('%Y-%m-%d'),
                    "evidencia": "Matriz actualizada",
                },
                {
                    "actividad": "Auditoría de políticas y procedimientos",
                    "frecuencia": "Trimestral",
                    "responsable": "Compliance Officer / Auditoría Interna",
                    "proxima_revision": (datetime.now() + timedelta(days=90)).strftime('%Y-%m-%d'),
                    "evidencia": "Informe de auditoría",
                },
                {
                    "actividad": "Revisión de cambios normativos",
                    "frecuencia": "Mensual",
                    "responsable": "Legal / Compliance",
                    "proxima_revision": (datetime.now() + timedelta(days=30)).strftime('%Y-%m-%d'),
                    "evidencia": "Reporte de cambios regulatorios",
                },
                {
                    "actividad": "Evaluación de capacitaciones",
                    "frecuencia": "Trimestral",
                    "responsable": "RRHH / Compliance",
                    "proxima_revision": (datetime.now() + timedelta(days=90)).strftime('%Y-%m-%d'),
                    "evidencia": "Reporte de asistencia y evaluaciones",
                },
                {
                    "actividad": "Revisión del Código de Ética",
                    "frecuencia": "Anual",
                    "responsable": "Dirección / Compliance",
                    "proxima_revision": (datetime.now() + timedelta(days=365)).strftime('%Y-%m-%d'),
                    "evidencia": "Acta de revisión",
                },
                {
                    "actividad": "Evaluación integral del programa de compliance",
                    "frecuencia": "Anual",
                    "responsable": "Compliance Officer / Dirección",
                    "proxima_revision": (datetime.now() + timedelta(days=365)).strftime('%Y-%m-%d'),
                    "evidencia": "Informe anual de compliance",
                },
            ],
            "resumen": f"Basado en {len(risks)} riesgos ({critical_count} críticos, {high_count} altos)",
        }

        return schedule

    def _build_monitoring_config(self, company, risks) -> dict:
        return {
            "fuentes_monitoreo": [
                {"fuente": "BOLETÍN OFICIAL", "tipo": "normativo", "frecuencia": "diaria"},
                {"fuente": "UIF Resoluciones", "tipo": "AML", "frecuencia": "semanal"},
                {"fuente": "AFIP/ARCA", "tipo": "fiscal", "frecuencia": "mensual"},
                {"fuente": "BCRA", "tipo": "financiero", "frecuencia": "semanal" if company.industria in ("Finanzas", "Bancos") else "mensual"},
                {"fuente": "CNV", "tipo": "mercado_capitales", "frecuencia": "mensual"},
                {"fuente": "Listas internacionales (OFAC, ONU, UE)", "tipo": "sanciones", "frecuencia": "semanal"},
                {"fuente": "Medios de comunicación", "tipo": "reputacional", "frecuencia": "diaria"},
                {"fuente": "Sentencias judiciales", "tipo": "jurisprudencia", "frecuencia": "mensual"},
            ],
            "indicadores_alerta": [
                "Nuevo riesgo crítico identificado",
                "Cambio normativo que afecte políticas",
                "Denuncia recibida por canal de denuncias",
                "Incumplimiento de capacitación obligatoria",
                "Resultado de auditoría con hallazgos mayores",
                "Cambio en la calificación de riesgo de proveedor clave",
                "Nueva sanción o multa regulatoria",
                "Variación significativa del Compliance Score",
            ],
            "procedimiento_respuesta": {
                "paso_1": "Recepción y registro de la alerta (24 horas)",
                "paso_2": "Clasificación por severidad (48 horas)",
                "paso_3": "Investigación y análisis (5-10 días hábiles)",
                "paso_4": "Plan de acción correctivo (15 días hábiles)",
                "paso_5": "Implementación y seguimiento",
                "paso_6": "Cierre y documentación",
            },
            "reportes": [
                {"reporte": "Dashboard mensual", "frecuencia": "Mensual", "destinatario": "Dirección"},
                {"reporte": "Informe trimestral de compliance", "frecuencia": "Trimestral", "destinatario": "Directorio"},
                {"reporte": "Informe anual de compliance", "frecuencia": "Anual", "destinatario": "Directorio / Auditoría"},
                {"reporte": "Alertas inmediatas", "frecuencia": "Según ocurrencia", "destinatario": "Compliance Officer / Dirección"},
            ],
        }

    def _next_review_date(self) -> str:
        return (datetime.now() + timedelta(days=7)).strftime('%Y-%m-%d')

    def _get_output_summary(self) -> str:
        alerts = self.context.monitoring_alerts
        crit = sum(1 for a in alerts if a.severidad == "critica")
        alt = sum(1 for a in alerts if a.severidad == "alta")
        return f"Alertas: {len(alerts)} total ({crit} críticas, {alt} altas)"
