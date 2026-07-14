"""
Klar Compliance Platform - Regulatory Intelligence Agent
Monitors regulations, recalculates affected policies.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import json
import uuid
from datetime import datetime, timedelta

import google.generativeai as genai

from Shared.models import (
    ComplianceContext, MonitoringAlert, PolicyDocument, DocumentType
)
from Agents.base_agent import BaseComplianceAgent
from PromptLibrary.prompts import PromptLibrary
from Config.settings import ai_config


KEY_REGULATIONS = [
    {
        "id": "LEY-27401",
        "nombre": "Ley 27401 - Responsabilidad Penal Empresaria",
        "tipo": "anticorrupcion",
        "impacto": "critico",
        "resumen": "Establece responsabilidad penal para personas jurídicas por delitos de corrupción.",
        "obligaciones": [
            "Programa de integridad",
            "Debida diligencia",
            "Capacitación obligatoria",
            "Canal de denuncias",
        ],
        "fuentes_monitoreo": ["BOLETÍN OFICIAL", "Senado", "Diputados"],
    },
    {
        "id": "ISO-37301",
        "nombre": "ISO 37301 - Sistema de Gestión de Compliance",
        "tipo": "framework",
        "impacto": "alto",
        "resumen": "Estándar internacional para sistemas de gestión de cumplimiento normativo.",
        "obligaciones": [
            "Liderazgo y compromiso",
            "Planificación del sistema",
            "Soporte operativo",
            "Evaluación del desempeño",
            "Mejora continua",
        ],
        "fuentes_monitoreo": ["ISO", "IRAM"],
    },
    {
        "id": "LEY-25326",
        "nombre": "Ley 25326 - Protección de Datos Personales",
        "tipo": "datos",
        "impacto": "alto",
        "resumen": "Regula el tratamiento de datos personales y derechos ARCO.",
        "obligaciones": [
            "Consentimiento informado",
            "Medidas de seguridad",
            "Derechos ARCO",
            "Notificación de incidentes (72h)",
        ],
        "fuentes_monitoreo": ["AAIP", "BOLETÍN OFICIAL"],
    },
    {
        "id": "LEY-25246",
        "nombre": "Ley 25246 - Prevención de Lavado de Activos",
        "tipo": "aml",
        "impacto": "critico",
        "resumen": "Marco legal para prevención de lavado de activos y financiamiento del terrorismo.",
        "obligaciones": [
            "KYC/CDD",
            "Reporte de operaciones sospechosas",
            "Capacitación AML",
            "Conservación de registros",
        ],
        "fuentes_monitoreo": ["UIF", "BOLETÍN OFICIAL"],
    },
    {
        "id": "LEY-27442",
        "nombre": "Ley 27442 - Defensa de la Competencia",
        "tipo": "competencia",
        "impacto": "alto",
        "resumen": "Ley de defensa de la competencia y prácticas anticompetitivas.",
        "obligaciones": [
            "Programa de cumplimiento antitrust",
            "Capacitación",
            "Monitoreo de prácticas",
        ],
        "fuentes_monitoreo": ["CNCE", "BOLETÍN OFICIAL"],
    },
    {
        "id": "LEY-19550",
        "nombre": "Ley 19550 - Ley de Sociedades Comerciales",
        "tipo": "corporativo",
        "impacto": "medio",
        "resumen": "Normativa societaria fundamental para empresas argentinas.",
        "obligaciones": [
            "Obligaciones de directorio",
            "Actas y registros",
            "Presentaciones ante IGJ",
        ],
        "fuentes_monitoreo": ["IGJ", "BOLETÍN OFICIAL"],
    },
    {
        "id": "LEY-24013",
        "nombre": "Ley 24013 - Ley de Contrato de Trabajo",
        "tipo": "laboral",
        "impacto": "alto",
        "resumen": "Normativa laboral aplicable a la relación de dependencia.",
        "obligaciones": [
            "Contratos formales",
            "Registro de empleados",
            "Convenios colectivos",
            "Seguridad e higiene",
        ],
        "fuentes_monitoreo": ["Ministerio de Trabajo", "BOLETÍN OFICIAL"],
    },
]


class RegulatoryIntelligenceAgent(BaseComplianceAgent):
    AGENT_NAME = "regulatory_intelligence_agent"
    AGENT_DESCRIPTION = "Monitorea regulaciones, recalcula políticas afectadas y actualiza alertas regulatorias"
    REQUIRED_DEPENDENCIES = ["company", "policies"]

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
        risks = self.context.risks
        dd = self.context.due_diligence

        regulatory_analysis = self._analyze_regulatory_landscape(company, policies, risks)
        self.context.regulatory_changes = regulatory_analysis["changes"]

        affected_policies = self._identify_affected_policies(regulatory_analysis, policies)
        self.context.shared_knowledge["affected_policies"] = affected_policies

        regulatory_impact = self._calculate_regulatory_impact(company, regulatory_analysis, risks, dd)
        self.context.shared_knowledge["regulatory_impact"] = regulatory_impact

        self._generate_regulatory_alerts(regulatory_analysis, company)

    def produce_output(self):
        self.context.shared_knowledge["regulatory_intelligence"] = {
            "total_regulations": len(KEY_REGULATIONS),
            "changes_detected": len(self.context.regulatory_changes),
            "last_scan": datetime.now().isoformat(),
            "next_scan": (datetime.now() + timedelta(days=30)).isoformat(),
        }

    def _analyze_regulatory_landscape(self, company, policies, risks) -> dict:
        changes = []
        industry_relevant = self._get_industry_regulations(company.industria)

        for reg in KEY_REGULATIONS + industry_relevant:
            risk_level = self._assess_regulatory_risk(reg, company, risks)

            policy_coverage = self._check_policy_coverage(reg, policies)

            change = {
                "regulation_id": reg["id"],
                "regulation_name": reg["nombre"],
                "tipo": reg["tipo"],
                "impacto_estimado": risk_level,
                "resumen": reg["resumen"],
                "obligaciones": reg["obligaciones"],
                "cobertura_politicas": policy_coverage,
                "nivel_cumplimiento": self._estimate_compliance_level(reg, policies, company),
                "fecha_evaluacion": datetime.now().isoformat(),
                "requiere_accion": risk_level in ("critico", "alto") and policy_coverage["porcentaje"] < 80,
                "acciones_requeridas": self._determine_required_actions(reg, policy_coverage, company),
            }
            changes.append(change)

        changes.sort(key=lambda x: self._impact_to_score(x["impacto_estimado"]), reverse=True)

        return {
            "changes": changes,
            "summary": {
                "total": len(changes),
                "criticos": sum(1 for c in changes if c["impacto_estimado"] == "critico"),
                "altos": sum(1 for c in changes if c["impacto_estimado"] == "alto"),
                "medios": sum(1 for c in changes if c["impacto_estimado"] == "medio"),
                "bajos": sum(1 for c in changes if c["impacto_estimado"] == "bajo"),
                "con_accion_requerida": sum(1 for c in changes if c["requiere_accion"]),
            }
        }

    def _get_industry_regulations(self, industria) -> list:
        industry_regs = {
            "Finanzas": [
                {"id": "BCRA-RES", "nombre": "Resoluciones BCRA", "tipo": "financiero",
                 "impacto": "critico", "resumen": "Normativa del Banco Central para entidades financieras",
                 "obligaciones": ["Reportes periódicos", "Límites de exposición", "AML sectorial"],
                 "fuentes_monitoreo": ["BCRA"]},
                {"id": "CNV-NORM", "nombre": "Normativa CNV", "tipo": "mercado_capitales",
                 "impacto": "alto", "resumen": "Regulación de mercados de valores",
                 "obligaciones": ["Compliance officer CNV", "Reportes", "Gobierno corporativo"],
                 "fuentes_monitoreo": ["CNV"]},
            ],
            "Salud": [
                {"id": "ANMAT", "nombre": "Normativa ANMAT", "tipo": "salud",
                 "impacto": "alto", "resumen": "Regulación de productos farmacéuticos y salud",
                 "obligaciones": ["Registro de productos", "Buenas prácticas", "Trazabilidad"],
                 "fuentes_monitoreo": ["ANMAT"]},
            ],
            "Minería": [
                {"id": "LEY-MIN", "nombre": "Ley de Minería 24196", "tipo": "ambiental",
                 "impacto": "alto", "resumen": "Marco normativo para actividad minera",
                 "obligaciones": ["EIA", "Permisos ambientales", "Relación comunitaria"],
                 "fuentes_monitoreo": ["Secretaría de Minería"]},
            ],
            "Energía": [
                {"id": "ENERGIA", "nombre": "Regulación Energética", "tipo": "energia",
                 "impacto": "alto", "resumen": "Normativa del sector energético",
                 "obligaciones": ["Permisos", "Seguridad", "Medio ambiente"],
                 "fuentes_monitoreo": ["Enargas", "SE"]},
            ],
        }
        return industry_regs.get(industria, [])

    def _assess_regulatory_risk(self, reg, company, risks) -> str:
        related_risks = [r for r in risks if reg["tipo"] in r.normativa_relacionada.lower()
                         or reg["tipo"] in r.categoria.lower()]

        critical_related = sum(1 for r in related_risks if r.prioridad == "Crítica")

        if critical_related > 0 or reg["impacto"] == "critico":
            return "critico"
        elif len(related_risks) > 3 or reg["impacto"] == "alto":
            return "alto"
        elif len(related_risks) > 1 or reg["impacto"] == "medio":
            return "medio"
        return "bajo"

    def _check_policy_coverage(self, reg, policies) -> dict:
        tipo = reg["tipo"]
        policy_type_map = {
            "anticorrupcion": ["politica_anticorrupcion", "politica_regalos", "politica_conflictos_intereses"],
            "aml": ["politica_lavado_activos"],
            "datos": ["politica_proteccion_datos"],
            "competencia": ["politica_competencia"],
            "corporativo": ["politica_conflictos_intereses"],
            "laboral": [],
            "framework": ["politica_anticorrupcion", "politica_conflictos_intereses"],
        }

        expected_types = policy_type_map.get(tipo, [])
        covered = [p for p in policies if p.tipo in expected_types]

        if not expected_types:
            return {"porcentaje": 100, "cubiertas": [], "faltantes": [], "mensaje": "No se requiere cobertura de política específica"}

        pct = (len(covered) / len(expected_types) * 100) if expected_types else 0
        covered_types = [p.tipo for p in covered]
        missing = [t for t in expected_types if t not in covered_types]

        return {
            "porcentaje": round(pct, 1),
            "cubiertas": covered_types,
            "faltantes": missing,
        }

    def _estimate_compliance_level(self, reg, policies, company) -> float:
        base = 30.0
        coverage = self._check_policy_coverage(reg, policies)
        base += coverage["porcentaje"] * 0.4

        if company.empleados > 100:
            base += 10
        if company.industria in ("Finanzas", "Bancos") and reg["tipo"] == "aml":
            base += 15

        return min(round(base, 1), 100.0)

    def _determine_required_actions(self, reg, policy_coverage, company) -> list:
        actions = []
        if policy_coverage["porcentaje"] < 50:
            actions.append(f"Generar políticas de {reg['tipo']} prioritarias")
        if policy_coverage["porcentaje"] < 100 and policy_coverage["faltantes"]:
            actions.append(f"Completar políticas faltantes: {', '.join(policy_coverage['faltantes'])}")
        actions.append(f"Verificar cumplimiento de obligaciones de {reg['nombre']}")
        actions.append("Programar auditoría de cumplimiento normativo")
        return actions

    def _identify_affected_policies(self, analysis, policies) -> list:
        affected = []
        for change in analysis["changes"]:
            if change["requiere_accion"]:
                for policy_type in change["cobertura_politicas"].get("faltantes", []):
                    existing = [p for p in policies if p.tipo == policy_type]
                    if existing:
                        affected.append({
                            "policy_id": existing[0].policy_id,
                            "titulo": existing[0].titulo,
                            "regulacion": change["regulation_name"],
                            "tipo": "actualizacion_requerida",
                            "impacto": change["impacto_estimado"],
                        })
                    else:
                        affected.append({
                            "policy_id": None,
                            "titulo": f"Política de {policy_type}",
                            "regulacion": change["regulation_name"],
                            "tipo": "generacion_requerida",
                            "impacto": change["impacto_estimado"],
                        })
        return affected

    def _calculate_regulatory_impact(self, company, analysis, risks, dd) -> dict:
        summary = analysis.get("summary", {})
        critical = summary.get("criticos", 0)
        high = summary.get("altos", 0)
        action_needed = summary.get("con_accion_requerida", 0)

        if critical > 3 or action_needed > 5:
            nivel_exposicion = "critico"
            score_impact = -20
        elif critical > 1 or high > 3:
            nivel_exposicion = "alto"
            score_impact = -15
        elif high > 0 or action_needed > 2:
            nivel_exposicion = "medio"
            score_impact = -10
        else:
            nivel_exposicion = "bajo"
            score_impact = -5

        adjusted_score = max(self.context.compliance_score + score_impact, 0)

        return {
            "nivel_exposicion_regulatoria": nivel_exposicion,
            "score_impacto": score_impact,
            "compliance_score_ajustado": round(adjusted_score, 1),
            "regulaciones_criticas_pendientes": critical,
            "regulaciones_altas_pendientes": high,
            "acciones_requeridas": action_needed,
            "resumen": (
                f"Exposición regulatoria {nivel_exposicion}: "
                f"{critical} regulaciones críticas, {high} altas. "
                f"Score ajustado: {adjusted_score}/100"
            ),
        }

    def _generate_regulatory_alerts(self, analysis, company):
        for change in analysis["changes"]:
            if change["requiere_accion"]:
                self.context.monitoring_alerts.append(MonitoringAlert(
                    alert_id=f"ALT-REG-{uuid.uuid4().hex[:6].upper()}",
                    tipo="regulacion_pendiente",
                    severidad=change["impacto_estimado"],
                    titulo=f"Regulación sin cobertura: {change['regulation_name'][:70]}",
                    descripcion=(
                        f"La regulación {change['regulation_name']} requiere acciones. "
                        f"Cobertura de políticas: {change['cobertura_politicas']['porcentaje']}%. "
                        f"Acciones: {'; '.join(change['acciones_requeridas'][:2])}"
                    ),
                    fuente="Inteligencia Regulatoria",
                    fecha_deteccion=datetime.now().isoformat(),
                    accion_requerida=change["acciones_requeridas"][0] if change["acciones_requeridas"] else "Evaluar impacto",
                    estado="nueva",
                ))

    def _impact_to_score(self, impact: str) -> float:
        return {"critico": 4, "alto": 3, "medio": 2, "bajo": 1}.get(impact, 0)

    def _get_output_summary(self) -> str:
        ri = self.context.shared_knowledge.get("regulatory_intelligence", {})
        return (
            f"Regulaciones: {ri.get('total_regulations', 0)}, "
            f"Cambios: {ri.get('changes_detected', 0)}"
        )
