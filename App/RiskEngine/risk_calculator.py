"""
Klar Compliance Platform - Risk Calculator
Calculates inherent risk, residual risk, and priority.
"""
from typing import List, Optional

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from Shared.models import RiskItem, RiskLevel


PROBABILITY_SCALE = {
    "baja": 0.2,
    "media": 0.5,
    "alta": 0.8,
    "muy_alta": 1.0,
}

IMPACT_SCALE = {
    "bajo": 0.1,
    "medio": 0.3,
    "mayor": 0.7,
    "critico": 1.0,
}


class RiskCalculator:
    """Calculate risk scores and classify risk levels."""
    
    def __init__(self):
        self.probability_scale = PROBABILITY_SCALE
        self.impact_scale = IMPACT_SCALE
    
    def calculate_inherent_risk(self, probabilidad: float, impacto: float) -> float:
        return round(probabilidad * impacto, 2)
    
    def calculate_residual_risk(self, inherent_risk: float, control_effectiveness: float) -> float:
        effectiveness = min(max(control_effectiveness, 0.0), 1.0)
        return round(inherent_risk * (1 - effectiveness), 2)
    
    def classify_risk_level(self, score: float) -> RiskLevel:
        if score >= 0.7:
            return RiskLevel.CRITICAL
        elif score >= 0.4:
            return RiskLevel.HIGH
        elif score >= 0.15:
            return RiskLevel.MEDIUM
        else:
            return RiskLevel.LOW
    
    def calculate_priority(self, risk_level: RiskLevel, residual_risk: float) -> str:
        priority_map = {
            RiskLevel.CRITICAL: "Crítica",
            RiskLevel.HIGH: "Alta",
            RiskLevel.MEDIUM: "Media",
            RiskLevel.LOW: "Baja",
        }
        return priority_map.get(risk_level, "Media")
    
    def calculate_risk_item(self, risk_item: RiskItem) -> RiskItem:
        risk_item.riesgo_inherente = self.calculate_inherent_risk(
            risk_item.probabilidad, risk_item.impacto
        )
        risk_item.riesgo_residual = self.calculate_residual_risk(
            risk_item.riesgo_inherente, risk_item.efectividad_controles
        )
        risk_level = self.classify_risk_level(risk_item.riesgo_residual)
        risk_item.prioridad = self.calculate_priority(risk_level, risk_item.riesgo_residual)
        return risk_item
    
    def calculate_all_risks(self, risks: List[RiskItem]) -> List[RiskItem]:
        for risk in risks:
            self.calculate_risk_item(risk)
        return risks
    
    def generate_summary(self, risks: List[RiskItem]) -> dict:
        if not risks:
            return {"total": 0}
        
        critical = sum(1 for r in risks if r.prioridad == "Crítica")
        high = sum(1 for r in risks if r.prioridad == "Alta")
        medium = sum(1 for r in risks if r.prioridad == "Media")
        low = sum(1 for r in risks if r.prioridad == "Baja")
        
        avg_residual = sum(r.riesgo_residual for r in risks) / len(risks)
        
        return {
            "total": len(risks),
            "criticos": critical,
            "altos": high,
            "medios": medium,
            "bajos": low,
            "riesgo_residual_promedio": round(avg_residual, 2),
            "nivel_general": self.classify_risk_level(avg_residual).value,
        }
    
    def calculate_compliance_score(self, risks: List[RiskItem], 
                                    completed_controls: int, total_controls: int) -> float:
        if not risks:
            return 0.0
        
        avg_residual = sum(r.riesgo_residual for r in risks) / len(risks)
        risk_score = (1 - avg_residual) * 50
        
        control_score = 0.0
        if total_controls > 0:
            control_score = (completed_controls / total_controls) * 50
        
        return round(risk_score + control_score, 1)
