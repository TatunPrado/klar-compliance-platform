"""
Klar Compliance Platform - Heat Map Generator
Generates risk heat maps for visualization.
"""
from typing import List, Dict
import json

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from Shared.models import RiskItem


class HeatMapGenerator:
    """Generate heat map data for risk visualization."""
    
    def __init__(self):
        self.probability_labels = ["Baja", "Media", "Alta", "Muy Alta"]
        self.impact_labels = ["Bajo", "Medio", "Mayor", "Crítico"]
    
    def generate_matrix(self, risks: List[RiskItem]) -> Dict:
        matrix = [[0 for _ in range(4)] for _ in range(4)]
        
        for risk in risks:
            p_idx = self._get_probability_index(risk.probabilidad)
            i_idx = self._get_impact_index(risk.impacto)
            matrix[p_idx][i_idx] += 1
        
        return {
            "labels_probabilidad": self.probability_labels,
            "labels_impacto": self.impact_labels,
            "data": matrix,
            "total_risks": len(risks),
        }
    
    def _get_probability_index(self, prob: float) -> int:
        if prob >= 0.8:
            return 3
        elif prob >= 0.5:
            return 2
        elif prob >= 0.3:
            return 1
        return 0
    
    def _get_impact_index(self, impact: float) -> int:
        if impact >= 0.7:
            return 3
        elif impact >= 0.4:
            return 2
        elif impact >= 0.2:
            return 1
        return 0
    
    def generate_html_heatmap(self, risks: List[RiskItem]) -> str:
        matrix = self.generate_matrix(risks)
        
        cell_colors = {
            (0, 0): "#22c55e", (0, 1): "#22c55e", (0, 2): "#eab308", (0, 3): "#eab308",
            (1, 0): "#22c55e", (1, 1): "#eab308", (1, 2): "#eab308", (1, 3): "#f97316",
            (2, 0): "#eab308", (2, 1): "#eab308", (2, 2): "#f97316", (2, 3): "#ef4444",
            (3, 0): "#eab308", (3, 1): "#f97316", (3, 2): "#ef4444", (3, 3): "#ef4444",
        }
        
        rows = ""
        for p_idx in range(3, -1, -1):
            cells = ""
            for i_idx in range(4):
                count = matrix["data"][p_idx][i_idx]
                color = cell_colors.get((p_idx, i_idx), "#eab308")
                cells += f'<td style="background-color:{color};padding:12px;text-align:center;font-weight:bold;border:1px solid #374151;color:#fff">{count}</td>'
            rows += f'<tr><td style="padding:8px;font-weight:600;color:#94a3b8;border:1px solid #374151">{self.probability_labels[p_idx]}</td>{cells}</tr>'
        
        header = "".join(f'<th style="padding:8px;font-weight:600;color:#94a3b8;border:1px solid #374151">{label}</th>' for label in self.impact_labels)
        
        html = f"""
        <div style="background:#0f172a;padding:20px;border-radius:12px;font-family:Inter,sans-serif">
            <h3 style="color:#e2e8f0;margin-bottom:15px">Mapa de Calor de Riesgos</h3>
            <table style="width:100%;border-collapse:collapse;border:1px solid #374151">
                <thead>
                    <tr>
                        <th style="padding:8px;color:#64748b;border:1px solid #374151">Probabilidad \\ Impacto</th>
                        {header}
                    </tr>
                </thead>
                <tbody>
                    {rows}
                </tbody>
            </table>
            <div style="margin-top:15px;color:#94a3b8;font-size:13px">
                Total de riesgos identificados: <strong style="color:#e2e8f0">{matrix['total_risks']}</strong>
            </div>
        </div>
        """
        return html
    
    def generate_category_summary(self, risks: List[RiskItem]) -> List[Dict]:
        categories = {}
        for risk in risks:
            cat = risk.categoria
            if cat not in categories:
                categories[cat] = {"categoria": cat, "total": 0, "criticos": 0, "altos": 0, "medios": 0, "bajos": 0}
            categories[cat]["total"] += 1
            if risk.prioridad == "Crítica":
                categories[cat]["criticos"] += 1
            elif risk.prioridad == "Alta":
                categories[cat]["altos"] += 1
            elif risk.prioridad == "Media":
                categories[cat]["medios"] += 1
            else:
                categories[cat]["bajos"] += 1
        
        return sorted(categories.values(), key=lambda x: x["criticos"] + x["altos"], reverse=True)
