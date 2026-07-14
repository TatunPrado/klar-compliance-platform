"""
Klar Compliance Platform - Shared Data Models
ComplianceContext: The single source of truth for all agents.
"""
from dataclasses import dataclass, field
from typing import Any, Optional
from datetime import datetime
from enum import Enum
import json


class ComplianceMaturity(Enum):
    INITIAL = 1
    DEVELOPING = 2
    DEFINED = 3
    MANAGED = 4
    OPTIMIZED = 5


class RiskLevel(Enum):
    LOW = "bajo"
    MEDIUM = "medio"
    HIGH = "alto"
    CRITICAL = "critico"


class AgentStatus(Enum):
    PENDING = "pendiente"
    RUNNING = "ejecutando"
    COMPLETED = "completado"
    FAILED = "fallido"
    SKIPPED = "omitido"


class DocumentType(Enum):
    CODE_OF_ETHICS = "codigo_etica"
    POLICY = "politica"
    PROCEDURE = "procedimiento"
    COURSE = "curso"
    RISK_MATRIX = "matriz_riesgos"
    ACTION_PLAN = "plan_accion"
    TRAINING = "capacitacion"
    EVIDENCE = "evidencia"
    REPORT = "reporte"
    REGULATION = "normativa"


@dataclass
class CompanyProfile:
    """Complete company information."""
    company_id: str = ""
    razon_social: str = ""
    cuit: str = ""
    industria: str = ""
    sector: str = ""
    tamano: str = ""
    empleados: int = 0
    facturacion_anual: float = 0.0
    jurisdiccion: str = "CABA"
    pais: str = "Argentina"
    provincia: str = ""
    direccion: str = ""
    website: str = ""
    actividad_principal: str = ""
    clientes_tipo: str = ""
    proveedores_tipo: str = ""
    sucursales: int = 1
    exportaciones: bool = False
    importaciones: bool = False
    datos_adicionales: dict = field(default_factory=dict)


@dataclass
class DueDiligenceResult:
    """Results from the Due Diligence process."""
    dd_id: str = ""
    fecha_ejecucion: str = ""
    estado: str = "completado"
    
    bcra_cheques: dict = field(default_factory=dict)
    bcra_deudas: dict = field(default_factory=dict)
    datos_fiscales: dict = field(default_factory=dict)
    
    puntuacion_financiera: float = 0.0
    puntuacion_fiscal: float = 0.0
    puntuacion_legal: float = 0.0
    puntuacion_aml: float = 0.0
    puntuacion_reputacional: float = 0.0
    puntuacion_operacional: float = 0.0
    puntuacion_compliance: float = 0.0
    
    puntuacion_total: float = 0.0
    nivel_riesgo: str = ""
    
    hallazgos: list = field(default_factory=list)
    recomendaciones: list = field(default_factory=list)
    reporte_completo: str = ""
    datos_crudos: dict = field(default_factory=dict)


@dataclass
class RiskItem:
    """Individual risk item."""
    risk_id: str = ""
    categoria: str = ""
    proceso: str = ""
    area: str = ""
    industria: str = ""
    tipo: str = ""
    descripcion: str = ""
    probabilidad: float = 0.0
    impacto: float = 0.0
    riesgo_inherente: float = 0.0
    controles_existentes: str = ""
    efectividad_controles: float = 0.0
    riesgo_residual: float = 0.0
    prioridad: str = ""
    normativa_relacionada: str = ""
    controles_sugeridos: str = ""
    responsable: str = ""
    estado: str = "identificado"


@dataclass
class PolicyDocument:
    """Generated policy document."""
    policy_id: str = ""
    titulo: str = ""
    tipo: str = ""
    version: str = "1.0"
    fecha_generacion: str = ""
    contenido: str = ""
    personalizado: bool = False
    empresa_aplicable: str = ""
    sector_aplicable: str = ""
    tags: list = field(default_factory=list)


@dataclass
class ProcedureDocument:
    """Generated procedure document."""
    procedure_id: str = ""
    titulo: str = ""
    tipo: str = ""
    version: str = "1.0"
    fecha_generacion: str = ""
    contenido: str = ""
    pasos: list = field(default_factory=list)
    responsables: list = field(default_factory=list)
    evidencia_requerida: list = field(default_factory=list)


@dataclass
class CourseModule:
    """Training course module."""
    course_id: str = ""
    titulo: str = ""
    descripcion: str = ""
    duracion_minutos: int = 0
    objetivos: list = field(default_factory=list)
    contenido: str = ""
    evaluacion: dict = field(default_factory=dict)
    certificado_template: str = ""
    political_policy_id: str = ""


@dataclass
class EvidenceRecord:
    """Evidence tracking record."""
    evidence_id: str = ""
    tipo: str = ""
    descripcion: str = ""
    fecha_creacion: str = ""
    responsable: str = ""
    archivo_path: str = ""
    version: str = "1.0"
    estado: str = "activo"
    metadata: dict = field(default_factory=dict)


@dataclass
class MonitoringAlert:
    """Monitoring alert."""
    alert_id: str = ""
    tipo: str = ""
    severidad: str = ""
    titulo: str = ""
    descripcion: str = ""
    fuente: str = ""
    fecha_deteccion: str = ""
    accion_requerida: str = ""
    estado: str = "nueva"


@dataclass
class AgentExecution:
    """Track agent execution."""
    agent_name: str = ""
    status: AgentStatus = AgentStatus.PENDING
    started_at: str = ""
    completed_at: str = ""
    input_summary: str = ""
    output_summary: str = ""
    error_message: str = ""
    execution_time_seconds: float = 0.0


@dataclass
class ComplianceContext:
    """
    The single source of truth shared across all agents.
    Every agent reads from and writes to this context.
    No agent should re-fetch data already present here.
    """
    context_id: str = ""
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat())
    
    company: CompanyProfile = field(default_factory=CompanyProfile)
    due_diligence: DueDiligenceResult = field(default_factory=DueDiligenceResult)
    
    compliance_score: float = 0.0
    maturity_level: ComplianceMaturity = ComplianceMaturity.INITIAL
    maturity_description: str = ""
    
    risks: list = field(default_factory=list)
    risk_matrix: dict = field(default_factory=dict)
    heat_map_data: list = field(default_factory=list)
    
    policies: list = field(default_factory=list)
    procedures: list = field(default_factory=list)
    code_of_ethics: Optional[PolicyDocument] = None
    
    courses: list = field(default_factory=list)
    training_evaluation_results: dict = field(default_factory=dict)
    
    evidence_records: list = field(default_factory=list)
    
    action_plan: list = field(default_factory=list)
    gap_analysis: dict = field(default_factory=dict)
    
    monitoring_alerts: list = field(default_factory=list)
    regulatory_changes: list = field(default_factory=list)
    
    agent_executions: list = field(default_factory=list)
    
    reports: dict = field(default_factory=dict)
    
    knowledge_context: str = ""
    shared_knowledge: dict = field(default_factory=dict)
    
    def get_agent_execution(self, agent_name: str) -> Optional[AgentExecution]:
        for ex in self.agent_executions:
            if ex.agent_name == agent_name:
                return ex
        return None
    
    def mark_agent_completed(self, agent_name: str, output_summary: str = ""):
        ex = self.get_agent_execution(agent_name)
        if ex:
            ex.status = AgentStatus.COMPLETED
            ex.completed_at = datetime.now().isoformat()
            ex.output_summary = output_summary
        else:
            self.agent_executions.append(AgentExecution(
                agent_name=agent_name,
                status=AgentStatus.COMPLETED,
                completed_at=datetime.now().isoformat(),
                output_summary=output_summary
            ))
    
    def is_agent_completed(self, agent_name: str) -> bool:
        ex = self.get_agent_execution(agent_name)
        return ex is not None and ex.status == AgentStatus.COMPLETED
    
    def get_completed_agents(self) -> list:
        return [ex.agent_name for ex in self.agent_executions if ex.status == AgentStatus.COMPLETED]
    
    def to_dict(self) -> dict:
        return {
            "context_id": self.context_id,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "company": {
                "razon_social": self.company.razon_social,
                "cuit": self.company.cuit,
                "industria": self.company.industria,
                "sector": self.company.sector,
                "tamano": self.company.tamano,
                "empleados": self.company.empleados,
                "facturacion_anual": self.company.facturacion_anual,
                "jurisdiccion": self.company.jurisdiccion,
                "pais": self.company.pais,
            },
            "compliance_score": self.compliance_score,
            "maturity_level": self.maturity_level.value,
            "risks_count": len(self.risks),
            "policies_count": len(self.policies),
            "procedures_count": len(self.procedures),
            "courses_count": len(self.courses),
            "evidence_count": len(self.evidence_records),
            "alerts_count": len(self.monitoring_alerts),
            "completed_agents": self.get_completed_agents(),
        }
    
    def to_json(self) -> str:
        return json.dumps(self.to_dict(), indent=2, ensure_ascii=False)
