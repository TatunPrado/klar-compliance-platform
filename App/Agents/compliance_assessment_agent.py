"""
Klar Compliance Platform - Compliance Assessment Agent
Analyzes DD results, calculates maturity level and compliance score, identifies gaps.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import json
import re

import google.generativeai as genai

from Shared.models import (
    ComplianceContext, ComplianceMaturity, DocumentType
)
from Agents.base_agent import BaseComplianceAgent
from PromptLibrary.prompts import PromptLibrary
from Config.settings import ai_config


class ComplianceAssessmentAgent(BaseComplianceAgent):
    AGENT_NAME = "compliance_assessment_agent"
    AGENT_DESCRIPTION = "Analiza resultados del DD, calcula nivel de madurez, compliance score e identifica brechas"
    REQUIRED_DEPENDENCIES = ["company", "due_diligence"]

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
        dd = self.context.due_diligence

        if self._model:
            assessment = self._llm_assessment(company, dd)
        else:
            assessment = self._fallback_assessment(company, dd)

        self.context.compliance_score = assessment["compliance_score"]
        self.context.maturity_level = assessment["maturity_level"]
        self.context.maturity_description = assessment.get("maturity_description", "")
        self.context.gap_analysis = assessment.get("gap_analysis", {})

    def produce_output(self):
        self.context.shared_knowledge["compliance_assessment"] = {
            "score": self.context.compliance_score,
            "maturity": self.context.maturity_level.value,
            "maturity_description": self.context.maturity_description,
            "gaps": self.context.gap_analysis,
        }

    def _llm_assessment(self, company, dd) -> dict:
        try:
            prompts = self._prompt_lib.build_prompt(
                "compliance_assessment",
                razon_social=company.razon_social,
                cuit=company.cuit,
                industria=company.industria,
                tamano=company.tamano,
                empleados=str(company.empleados),
                jurisdiccion=company.jurisdiccion,
                due_diligence_results=json.dumps(self._dd_summary(dd), ensure_ascii=False, indent=2),
                knowledge_context=self.context.knowledge_context[:3000] if self.context.knowledge_context else "N/A",
            )

            response = self._model.generate_content([
                prompts["system"],
                prompts["user"]
            ])
            result_text = response.text
            return self._parse_assessment_response(result_text, dd)

        except Exception as e:
            self.add_warning(f"LLM no disponible, usando evaluación fallback: {str(e)}")
            return self._fallback_assessment(company, dd)

    def _dd_summary(self, dd) -> dict:
        return {
            "dd_id": dd.dd_id,
            "puntuacion_total": dd.puntuacion_total,
            "nivel_riesgo": dd.nivel_riesgo,
            "scores": {
                "financiera": dd.puntuacion_financiera,
                "fiscal": dd.puntuacion_fiscal,
                "legal": dd.puntuacion_legal,
                "aml": dd.puntuacion_aml,
                "reputacional": dd.puntuacion_reputacional,
                "operacional": dd.puntuacion_operacional,
                "compliance": dd.puntuacion_compliance,
            },
            "hallazgos": dd.hallazgos[:5],
            "recomendaciones": dd.recomendaciones[:5],
        }

    def _parse_assessment_response(self, text: str, dd) -> dict:
        maturity_level = ComplianceMaturity.INITIAL
        compliance_score = dd.puntuacion_compliance

        level_match = re.search(r'(?:madurez|maturity).*?(\d)', text, re.IGNORECASE)
        if level_match:
            level = int(level_match.group(1))
            level_map = {
                1: ComplianceMaturity.INITIAL,
                2: ComplianceMaturity.DEVELOPING,
                3: ComplianceMaturity.DEFINED,
                4: ComplianceMaturity.MANAGED,
                5: ComplianceMaturity.OPTIMIZED,
            }
            maturity_level = level_map.get(level, ComplianceMaturity.INITIAL)

        score_match = re.search(r'(?:score|puntuacion|calificacion).*?(\d{1,3})', text, re.IGNORECASE)
        if score_match:
            compliance_score = float(score_match.group(1))
            compliance_score = min(max(compliance_score, 0), 100)

        if compliance_score == dd.puntuacion_compliance and maturity_level == ComplianceMaturity.INITIAL:
            compliance_score, maturity_level = self._derive_maturity_from_score(dd.puntuacion_total)

        return {
            "compliance_score": compliance_score,
            "maturity_level": maturity_level,
            "maturity_description": text[:500],
            "gap_analysis": self._extract_gaps_from_text(text),
            "llm_analysis": text,
        }

    def _derive_maturity_from_score(self, dd_score: float):
        if dd_score >= 80:
            return dd_score, ComplianceMaturity.OPTIMIZED
        elif dd_score >= 65:
            return dd_score, ComplianceMaturity.MANAGED
        elif dd_score >= 50:
            return dd_score, ComplianceMaturity.DEFINED
        elif dd_score >= 35:
            return dd_score, ComplianceMaturity.DEVELOPING
        return dd_score, ComplianceMaturity.INITIAL

    def _extract_gaps_from_text(self, text: str) -> dict:
        gaps = {
            "gobierno_corporativo": {"porcentaje_cumplimiento": 0, "brechas": []},
            "gestion_riesgos": {"porcentaje_cumplimiento": 0, "brechas": []},
            "politicas_procedimientos": {"porcentaje_cumplimiento": 0, "brechas": []},
            "capacitacion": {"porcentaje_cumplimiento": 0, "brechas": []},
            "monitoreo_reporte": {"porcentaje_cumplimiento": 0, "brechas": []},
            "canal_denuncias": {"porcentaje_cumplimiento": 0, "brechas": []},
        }
        text_lower = text.lower()

        if "gobierno" in text_lower or "board" in text_lower or "directorio" in text_lower:
            gaps["gobierno_corporativo"]["brechas"].append("Gobierno corporativo débil")
            gaps["gobierno_corporativo"]["porcentaje_cumplimiento"] = 20
        if "riesgo" in text_lower:
            gaps["gestion_riesgos"]["porcentaje_cumplimiento"] = 25
            gaps["gestion_riesgos"]["brechas"].append("Gestión de riesgos sin formalizar")
        if "politic" in text_lower or "procedimiento" in text_lower:
            gaps["politicas_procedimientos"]["porcentaje_cumplimiento"] = 15
        if "capacit" in text_lower or "entrenamiento" in text_lower:
            gaps["capacitacion"]["porcentaje_cumplimiento"] = 10
        if "monitoreo" in text_lower or "seguimiento" in text_lower:
            gaps["monitoreo_reporte"]["porcentaje_cumplimiento"] = 20

        return gaps

    def _fallback_assessment(self, company, dd) -> dict:
        compliance_score = dd.puntuacion_total
        maturity_level = ComplianceMaturity.INITIAL

        if dd.puntuacion_compliance >= 70:
            compliance_score = dd.puntuacion_compliance
        else:
            compliance_score = max(dd.puntuacion_total * 0.9, dd.puntuacion_compliance)

        compliance_score = min(max(compliance_score, 0), 100)

        if compliance_score >= 80:
            maturity_level = ComplianceMaturity.OPTIMIZED
        elif compliance_score >= 65:
            maturity_level = ComplianceMaturity.MANAGED
        elif compliance_score >= 50:
            maturity_level = ComplianceMaturity.DEFINED
        elif compliance_score >= 35:
            maturity_level = ComplianceMaturity.DEVELOPING
        else:
            maturity_level = ComplianceMaturity.INITIAL

        gaps = {
            "gobierno_corporativo": {
                "porcentaje_cumplimiento": max(10, compliance_score * 0.2),
                "brechas": [
                    "Falta código de gobierno corporativo",
                    "Sin comités de directorio especializados",
                ]
            },
            "gestion_riesgos": {
                "porcentaje_cumplimiento": max(5, compliance_score * 0.15),
                "brechas": [
                    "Sin matriz de riesgos formal",
                    "Sin proceso de evaluación periódica",
                ]
            },
            "politicas_procedimientos": {
                "porcentaje_cumplimiento": max(0, compliance_score * 0.1),
                "brechas": [
                    "Sin políticas documentadas",
                    "Procedimientos informales",
                ]
            },
            "capacitacion": {
                "porcentaje_cumplimiento": max(0, compliance_score * 0.1),
                "brechas": [
                    "Sin programa de capacitación en compliance",
                    "Empleados sin formación anti-corrupción",
                ]
            },
            "monitoreo_reporte": {
                "porcentaje_cumplimiento": max(0, compliance_score * 0.15),
                "brechas": [
                    "Sin sistema de monitoreo continuo",
                    "Sin métricas de cumplimiento",
                ]
            },
            "canal_denuncias": {
                "porcentaje_cumplimiento": max(0, compliance_score * 0.1),
                "brechas": [
                    "Sin canal de denuncias anónimo",
                    "Sin protección al denunciante",
                ]
            },
        }

        maturity_map = {
            ComplianceMaturity.INITIAL: "Nivel 1 - Inicial: No existe programa formal de compliance",
            ComplianceMaturity.DEVELOPING: "Nivel 2 - En Desarrollo: Elementos básicos en implementación",
            ComplianceMaturity.DEFINED: "Nivel 3 - Definido: Políticas y procedimientos documentados",
            ComplianceMaturity.MANAGED: "Nivel 4 - Gestionado: Monitoreo y medición activos",
            ComplianceMaturity.OPTIMIZED: "Nivel 5 - Optimizado: Mejora continua demostrada",
        }

        return {
            "compliance_score": round(compliance_score, 1),
            "maturity_level": maturity_level,
            "maturity_description": maturity_map.get(maturity_level, ""),
            "gap_analysis": gaps,
        }

    def _get_output_summary(self) -> str:
        return (
            f"Score={self.context.compliance_score}/100, "
            f"Madurez={self.context.maturity_level.value}"
        )
