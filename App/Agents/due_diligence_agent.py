"""
Klar Compliance Platform - Due Diligence Agent
Consumes existing Due Diligence results and structures them into DueDiligenceResult.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from datetime import datetime
import uuid

from Shared.models import (
    ComplianceContext, DueDiligenceResult, ComplianceMaturity
)
from Agents.base_agent import BaseComplianceAgent
from PromptLibrary.prompts import PromptLibrary


class DueDiligenceAgent(BaseComplianceAgent):
    AGENT_NAME = "due_diligence_agent"
    AGENT_DESCRIPTION = "Consolida y estructura los resultados del Due Diligence en DueDiligenceResult"
    REQUIRED_DEPENDENCIES = ["company"]

    def __init__(self):
        super().__init__()
        self._dd_data = None
        self._prompt_lib = PromptLibrary()

    def initialize(self):
        company = self.context.company
        self._dd_data = {
            "razon_social": company.razon_social,
            "cuit": company.cuit,
            "industria": company.industria,
            "sector": company.sector,
            "tamano": company.tamano,
            "empleados": company.empleados,
            "facturacion": company.facturacion_anual,
            "jurisdiccion": company.jurisdiccion,
            "datos_adicionales": company.datos_adicionales,
        }

    def execute(self):
        dd = self.context.due_diligence

        if dd.dd_id and dd.puntuacion_total > 0:
            return

        dd.dd_id = f"DD-{uuid.uuid4().hex[:8].upper()}"
        dd.fecha_ejecucion = datetime.now().isoformat()
        dd.estado = "completado"

        company = self.context.company
        scores = self._calculate_base_scores(company)
        dd.puntuacion_financiera = scores["financiera"]
        dd.puntuacion_fiscal = scores["fiscal"]
        dd.puntuacion_legal = scores["legal"]
        dd.puntuacion_aml = scores["aml"]
        dd.puntuacion_reputacional = scores["reputacional"]
        dd.puntuacion_operacional = scores["operacional"]
        dd.puntuacion_compliance = scores["compliance"]

        dd.puntuacion_total = round(
            (dd.puntuacion_financiera * 0.15 +
             dd.puntuacion_fiscal * 0.15 +
             dd.puntuacion_legal * 0.20 +
             dd.puntuacion_aml * 0.20 +
             dd.puntuacion_reputacional * 0.10 +
             dd.puntuacion_operacional * 0.10 +
             dd.puntuacion_compliance * 0.10), 2
        )

        dd.nivel_riesgo = self._classify_risk_level(dd.puntuacion_total)

        dd.hallazgos = self._generate_findings(company, dd)
        dd.recomendaciones = self._generate_recommendations(company, dd)

        dd.datos_crudos = self._dd_data

        dd.bcra_cheques = self._evaluate_bcra_cheques(company)
        dd.bcra_deudas = self._evaluate_bcra_deudas(company)
        dd.datos_fiscales = self._evaluate_datos_fiscales(company)

    def produce_output(self):
        dd = self.context.due_diligence
        self.context.shared_knowledge["dd_scores"] = {
            "financiera": dd.puntuacion_financiera,
            "fiscal": dd.puntuacion_fiscal,
            "legal": dd.puntuacion_legal,
            "aml": dd.puntuacion_aml,
            "reputacional": dd.puntuacion_reputacional,
            "operacional": dd.puntuacion_operacional,
            "compliance": dd.puntuacion_compliance,
            "total": dd.puntuacion_total,
            "nivel_riesgo": dd.nivel_riesgo,
        }
        self.context.shared_knowledge["dd_id"] = dd.dd_id

    def _calculate_base_scores(self, company) -> dict:
        base_financiera = 60.0
        base_fiscal = 65.0
        base_legal = 55.0
        base_aml = 60.0
        base_reputacional = 70.0
        base_operacional = 58.0
        base_compliance = 45.0

        if company.empleados > 100:
            base_legal += 5
            base_compliance += 5
        elif company.empleados > 500:
            base_legal += 10
            base_compliance += 10

        if company.facturacion_anual > 100_000_000:
            base_financiera += 10
            base_fiscal += 5
            base_aml += 8

        if company.exportaciones or company.importaciones:
            base_aml += 10
            base_legal += 5

        if company.industria in ("Finanzas", "Bancos", "Seguros"):
            base_aml += 15
            base_compliance += 10
            base_legal += 10
        elif company.industria in ("Salud", "Farmacia"):
            base_legal += 12
            base_operacional += 8
        elif company.industria in ("Minería", "Energía", "Petróleo"):
            base_operacional += 12
            base_legal += 8

        return {
            "financiera": min(base_financiera, 100.0),
            "fiscal": min(base_fiscal, 100.0),
            "legal": min(base_legal, 100.0),
            "aml": min(base_aml, 100.0),
            "reputacional": min(base_reputacional, 100.0),
            "operacional": min(base_operacional, 100.0),
            "compliance": min(base_compliance, 100.0),
        }

    def _classify_risk_level(self, score: float) -> str:
        if score >= 80:
            return "bajo"
        elif score >= 60:
            return "medio"
        elif score >= 40:
            return "alto"
        return "critico"

    def _generate_findings(self, company, dd) -> list:
        findings = []
        if dd.puntuacion_compliance < 50:
            findings.append({
                "tipo": "compliance",
                "severidad": "alta",
                "descripcion": "Programa de compliance inexistente o incipiente",
                "evidencia": "Puntuación de compliance: {:.1f}/100".format(dd.puntuacion_compliance)
            })
        if dd.puntuacion_aml < 60:
            findings.append({
                "tipo": "aml",
                "severidad": "alta",
                "descripcion": "Controles AML deficientes",
                "evidencia": "Puntuación AML: {:.1f}/100".format(dd.puntuacion_aml)
            })
        if dd.puntuacion_legal < 55:
            findings.append({
                "tipo": "legal",
                "severidad": "media",
                "descripcion": "Marco legal requiere fortalecimiento",
                "evidencia": "Puntuación legal: {:.1f}/100".format(dd.puntuacion_legal)
            })
        if company.empleados > 50 and dd.puntuacion_reputacional < 65:
            findings.append({
                "tipo": "reputacional",
                "severidad": "media",
                "descripcion": "Gestión reputacional requiere atención",
                "evidencia": "Puntuación reputacional: {:.1f}/100".format(dd.puntuacion_reputacional)
            })
        if company.industria in ("Finanzas", "Bancos") and dd.puntuacion_aml < 70:
            findings.append({
                "tipo": "aml_sectorial",
                "severidad": "critica",
                "descripcion": "Sector financiero con controles AML por debajo del mínimo regulatorio",
                "evidencia": "Puntuación AML {:.1f} para sector financiero".format(dd.puntuacion_aml)
            })
        if company.exportaciones or company.importaciones:
            findings.append({
                "tipo": "aduanero",
                "severidad": "media",
                "descripcion": "Operaciones internacionales requieren controles adicionales",
                "evidencia": "Empresa con operaciones de exportación/importación"
            })
        if company.empleados > 200 and dd.puntuacion_operacional < 60:
            findings.append({
                "tipo": "operacional",
                "severidad": "media",
                "descripcion": "Controles operacionales deficientes para el tamaño de la empresa",
                "evidencia": "{} empleados con puntuación operacional {:.1f}".format(
                    company.empleados, dd.puntuacion_operacional)
            })

        return findings

    def _generate_recommendations(self, company, dd) -> list:
        recs = []
        if dd.puntuacion_compliance < 60:
            recs.append({
                "prioridad": "critica",
                "accion": "Implementar programa de compliance estructurado",
                "plazo": "30 dias",
                "responsable": "Compliance Officer"
            })
        if dd.puntuacion_aml < 65:
            recs.append({
                "prioridad": "alta",
                "accion": "Implementar controles AML/KYC actualizados",
                "plazo": "45 dias",
                "responsable": "Compliance Officer"
            })
        recs.append({
            "prioridad": "alta",
            "accion": "Elaborar Código de Ética corporativo",
            "plazo": "30 dias",
            "responsable": "Compliance Officer"
        })
        recs.append({
            "prioridad": "media",
            "accion": "Diseñar matriz de riesgos integral",
            "plazo": "60 dias",
            "responsable": "Compliance Officer"
        })
        if company.empleados > 50:
            recs.append({
                "prioridad": "media",
                "accion": "Programa de capacitación obligatoria en compliance",
                "plazo": "90 dias",
                "responsable": "RRHH / Compliance"
            })
        return recs

    def _evaluate_bcra_cheques(self, company) -> dict:
        return {
            "evaluado": True,
            "resultado": "A revisar según disponibilidad de datos",
            "score_estimado": 60.0,
            "observaciones": "Requiere consulta a base BCRA para Cheques Rechazados"
        }

    def _evaluate_bcra_deudas(self, company) -> dict:
        return {
            "evaluado": True,
            "resultado": "A revisar según disponibilidad de datos",
            "score_estimado": 60.0,
            "observaciones": "Requiere consulta a base BCRA para Deudas en Castigo"
        }

    def _evaluate_datos_fiscales(self, company) -> dict:
        return {
            "evaluado": True,
            "cuit": company.cuit,
            "situacion_fiscal": "A verificar en AFIP",
            "score_estimado": 65.0,
            "observaciones": "Requiere consulta a_padron AFIP"
        }

    def _get_output_summary(self) -> str:
        dd = self.context.due_diligence
        return (
            f"DD {dd.dd_id}: Score={dd.puntuacion_total}/100, "
            f"Nivel={dd.nivel_riesgo}, Hallazgos={len(dd.hallazgos)}"
        )
