"""
Klar Compliance Platform - Risk Matrix Agent
Builds risk matrix from catalog + DD results, calculates scores, generates heat map data.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import json
import uuid

import google.generativeai as genai

from Shared.models import (
    ComplianceContext, RiskItem, RiskLevel
)
from Agents.base_agent import BaseComplianceAgent
from PromptLibrary.prompts import PromptLibrary
from RiskEngine.risk_catalog import RiskCatalog
from RiskEngine.risk_calculator import RiskCalculator
from RiskEngine.heat_map import HeatMapGenerator
from Config.settings import ai_config


class RiskMatrixAgent(BaseComplianceAgent):
    AGENT_NAME = "risk_matrix_agent"
    AGENT_DESCRIPTION = "Construye la matriz de riesgos, calcula scores y genera datos para mapa de calor"
    REQUIRED_DEPENDENCIES = ["company", "due_diligence"]

    def __init__(self):
        super().__init__()
        self._prompt_lib = PromptLibrary()
        self._catalog = RiskCatalog()
        self._calculator = RiskCalculator()
        self._heat_map = HeatMapGenerator()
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
        assessment = self.context.gap_analysis

        relevant_risks = self._catalog.get_by_industria(company.industria)
        applicable_regulations = self._get_applicable_regulations(company)

        if self._model:
            risks = self._llm_risk_assessment(company, dd, assessment, relevant_risks, applicable_regulations)
        else:
            risks = self._fallback_risk_assessment(company, dd, assessment, relevant_risks)

        self.context.risks = risks

        risk_matrix = {
            "total_riesgos": len(risks),
            "por_categoria": self._count_by_category(risks),
            "por_prioridad": self._count_by_priority(risks),
            "riesgo_residual_promedio": self._avg_residual(risks),
            "top_10_riesgos": self._top_n_risks(risks, 10),
            "resumen": self._risk_summary(risks),
            "regulaciones_aplicables": applicable_regulations,
        }
        self.context.risk_matrix = risk_matrix

        self.context.heat_map_data = self._generate_heat_map_data(risks)

    def produce_output(self):
        self.context.shared_knowledge["risk_matrix"] = {
            "total": self.context.risk_matrix.get("total_riesgos", 0),
            "por_prioridad": self.context.risk_matrix.get("por_prioridad", {}),
            "residual_avg": self.context.risk_matrix.get("riesgo_residual_promedio", 0),
        }

    def _llm_risk_assessment(self, company, dd, assessment, relevant_risks, regulations) -> list:
        try:
            catalog_summary = [
                {
                    "risk_id": r.risk_id,
                    "categoria": r.categoria,
                    "descripcion": r.descripcion,
                    "frecuencia": r.frecuencia_base,
                    "impacto": r.impacto_base,
                    "normativa": r.normativa_relacionada,
                    "controles": r.controles_sugeridos,
                }
                for r in relevant_risks[:30]
            ]

            prompts = self._prompt_lib.build_prompt(
                "risk_matrix",
                razon_social=company.razon_social,
                cuit=company.cuit,
                industria=company.industria,
                tamano=company.tamano,
                empleados=str(company.empleados),
                jurisdiccion=company.jurisdiccion,
                due_diligence_findings=json.dumps(
                    [{"tipo": f["tipo"], "severidad": f["severidad"], "descripcion": f["descripcion"]}
                     for f in dd.hallazgos[:10]], ensure_ascii=False
                ),
                compliance_assessment=json.dumps(assessment, ensure_ascii=False, indent=2),
                relevant_risks=json.dumps(catalog_summary, ensure_ascii=False, indent=2),
                applicable_regulations=json.dumps(regulations, ensure_ascii=False),
            )

            response = self._model.generate_content([
                prompts["system"],
                prompts["user"]
            ])

            risks = self._parse_llm_risks(response.text, company, dd)
            if risks:
                return risks

        except Exception as e:
            self.add_warning(f"LLM no disponible, usando evaluación fallback: {str(e)}")

        return self._fallback_risk_assessment(company, dd, assessment, relevant_risks)

    def _parse_llm_risks(self, text: str, company, dd) -> list:
        risks = []
        try:
            import re
            json_match = re.search(r'\[[\s\S]*\]', text)
            if json_match:
                risk_data = json.loads(json_match.group())
                for rd in risk_data:
                    if isinstance(rd, dict):
                        risk = RiskItem(
                            risk_id=rd.get("risk_id", f"R-{uuid.uuid4().hex[:6].upper()}"),
                            categoria=rd.get("categoria", "General"),
                            proceso=rd.get("proceso", ""),
                            area=rd.get("area", ""),
                            industria=company.industria,
                            tipo=rd.get("tipo", "Interno"),
                            descripcion=rd.get("descripcion", ""),
                            probabilidad=float(rd.get("probabilidad", 0.5)),
                            impacto=float(rd.get("impacto", 0.5)),
                            controles_existentes=rd.get("controles_existentes", ""),
                            efectividad_controles=float(rd.get("efectividad_controles", 0.2)),
                            normativa_relacionada=rd.get("normativa_relacionada", ""),
                            controles_sugeridos=rd.get("controles_sugeridos", ""),
                            responsable=rd.get("responsable", "Compliance Officer"),
                        )
                        risk = self._calculator.calculate_risk_item(risk)
                        risks.append(risk)
        except (json.JSONDecodeError, ValueError, TypeError):
            return []

        return risks

    def _fallback_risk_assessment(self, company, dd, assessment, relevant_risks) -> list:
        risks = []
        risk_id_counter = 1

        for catalog_risk in relevant_risks[:25]:
            prob = self._map_frequency_to_prob(catalog_risk.frecuencia_base)
            impact = self._map_impact_to_score(catalog_risk.impacto_base)
            efectividad = self._estimate_control_effectiveness(dd)

            risk = RiskItem(
                risk_id=f"R-{risk_id_counter:03d}",
                categoria=catalog_risk.categoria,
                proceso=catalog_risk.proceso,
                area=catalog_risk.area,
                industria=catalog_risk.industria,
                tipo=catalog_risk.tipo,
                descripcion=catalog_risk.descripcion,
                probabilidad=prob,
                impacto=impact,
                controles_existentes=catalog_risk.controles_sugeridos,
                efectividad_controles=efectividad,
                normativa_relacionada=catalog_risk.normativa_relacionada,
                controles_sugeridos=catalog_risk.controles_sugeridos,
                responsable="Compliance Officer",
            )
            risk = self._calculator.calculate_risk_item(risk)
            risks.append(risk)
            risk_id_counter += 1

        risks.sort(key=lambda r: r.riesgo_residual, reverse=True)
        return risks

    def _map_frequency_to_prob(self, freq: str) -> float:
        mapping = {"Baja": 0.2, "Media": 0.5, "Alta": 0.8, "Muy Alta": 1.0}
        return mapping.get(freq, 0.5)

    def _map_impact_to_score(self, impact: str) -> float:
        mapping = {"Bajo": 0.1, "Medio": 0.3, "Mayor": 0.7, "Crítico": 1.0}
        return mapping.get(impact, 0.3)

    def _estimate_control_effectiveness(self, dd) -> float:
        score = dd.puntuacion_compliance / 100.0
        return min(max(score * 0.5, 0.05), 0.7)

    def _get_applicable_regulations(self, company) -> list:
        regs = ["Ley 27401 - Responsabilidad Penal Empresaria"]
        if company.industria in ("Finanzas", "Bancos", "Seguros"):
            regs.extend(["BCRA Resoluciones", "CNV Normativa", "UIF"])
        elif company.industria in ("Salud", "Farmacia"):
            regs.append("ANMAT Normativa")
        elif company.industria in ("Minería", "Energía"):
            regs.extend(["Ley de Minería", "Ley Ambiental"])
        regs.extend([
            "Ley 25326 - Protección de Datos",
            "Ley 25246 - Prevención de Lavado",
            "Ley 27442 - Competencia",
            "ISO 37301 - Compliance Management",
            "Ley 19550 - Sociedades Comerciales",
        ])
        return regs

    def _count_by_category(self, risks) -> dict:
        cats = {}
        for r in risks:
            cats[r.categoria] = cats.get(r.categoria, 0) + 1
        return cats

    def _count_by_priority(self, risks) -> dict:
        priors = {"Crítica": 0, "Alta": 0, "Media": 0, "Baja": 0}
        for r in risks:
            if r.prioridad in priors:
                priors[r.prioridad] += 1
        return priors

    def _avg_residual(self, risks) -> float:
        if not risks:
            return 0.0
        return round(sum(r.riesgo_residual for r in risks) / len(risks), 2)

    def _top_n_risks(self, risks, n) -> list:
        sorted_risks = sorted(risks, key=lambda r: r.riesgo_residual, reverse=True)[:n]
        return [
            {
                "risk_id": r.risk_id,
                "descripcion": r.descripcion,
                "categoria": r.categoria,
                "riesgo_residual": r.riesgo_residual,
                "prioridad": r.prioridad,
            }
            for r in sorted_risks
        ]

    def _risk_summary(self, risks) -> str:
        if not risks:
            return "No se identificaron riesgos."
        stats = self._count_by_priority(risks)
        return (
            f"Total: {len(risks)} riesgos. "
            f"Críticos: {stats['Crítica']}, Altos: {stats['Alta']}, "
            f"Medios: {stats['Media']}, Bajos: {stats['Baja']}. "
            f"Residual promedio: {self._avg_residual(risks)}"
        )

    def _generate_heat_map_data(self, risks) -> list:
        matrix = self._heat_map.generate_matrix(risks)
        html = self._heat_map.generate_html_heatmap(risks)
        category_summary = self._heat_map.generate_category_summary(risks)
        return {
            "matrix": matrix,
            "html": html,
            "category_summary": category_summary,
        }

    def _get_output_summary(self) -> str:
        rm = self.context.risk_matrix
        return (
            f"Riesgos={rm.get('total_riesgos', 0)}, "
            f"Críticos={rm.get('por_prioridad', {}).get('Crítica', 0)}"
        )
