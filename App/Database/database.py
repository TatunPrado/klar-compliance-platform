"""
Klar Compliance Platform - Database Layer
SQLAlchemy ORM with SQLite and PostgreSQL support.
"""
import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from sqlalchemy import (
    Column,
    DateTime,
    Float,
    Integer,
    String,
    Text,
    create_engine,
    event,
)
from sqlalchemy.orm import Session, declarative_base, sessionmaker

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from Config.settings import config, db_config
from Utils.helpers import generate_id, format_datetime, safe_json_parse, truncate_text

Base = declarative_base()


# ---------------------------------------------------------------------------
# ORM Models
# ---------------------------------------------------------------------------

class ClientRecord(Base):
    __tablename__ = "clients"

    id = Column(String, primary_key=True)
    razon_social = Column(String, nullable=False)
    cuit = Column(String, default="")
    industria = Column(String, default="")
    sector = Column(String, default="")
    tamano = Column(String, default="")
    empleados = Column(Integer, default=0)
    facturacion = Column(Float, default=0.0)
    jurisdiccion = Column(String, default="CABA")
    pais = Column(String, default="Argentina")
    created_at = Column(String, default="")


class DueDiligenceRecord(Base):
    __tablename__ = "due_diligence"

    id = Column(String, primary_key=True)
    client_id = Column(String, nullable=False, index=True)
    fecha = Column(String, default="")
    estado = Column(String, default="pendiente")
    puntuacion_total = Column(Float, default=0.0)
    nivel_riesgo = Column(String, default="")
    datos_json = Column(Text, default="{}")
    reporte_text = Column(Text, default="")


class ComplianceAssessmentRecord(Base):
    __tablename__ = "compliance_assessments"

    id = Column(String, primary_key=True)
    client_id = Column(String, nullable=False, index=True)
    dd_id = Column(String, default="")
    compliance_score = Column(Float, default=0.0)
    maturity_level = Column(Integer, default=1)
    maturity_description = Column(String, default="")
    fecha = Column(String, default="")


class RiskRecord(Base):
    __tablename__ = "risks"

    id = Column(String, primary_key=True)
    client_id = Column(String, nullable=False, index=True)
    assessment_id = Column(String, default="")
    risk_id = Column(String, default="")
    categoria = Column(String, default="")
    proceso = Column(String, default="")
    area = Column(String, default="")
    tipo = Column(String, default="")
    descripcion = Column(Text, default="")
    probabilidad = Column(Float, default=0.0)
    impacto = Column(Float, default=0.0)
    riesgo_inherente = Column(Float, default=0.0)
    riesgo_residual = Column(Float, default=0.0)
    prioridad = Column(String, default="")
    controles = Column(Text, default="")
    normativa = Column(Text, default="")
    estado = Column(String, default="identificado")


class PolicyRecord(Base):
    __tablename__ = "policies"

    id = Column(String, primary_key=True)
    client_id = Column(String, nullable=False, index=True)
    titulo = Column(String, default="")
    tipo = Column(String, default="")
    version = Column(String, default="1.0")
    contenido = Column(Text, default="")
    fecha_generacion = Column(String, default="")
    tags_json = Column(Text, default="[]")


class ProcedureRecord(Base):
    __tablename__ = "procedures"

    id = Column(String, primary_key=True)
    client_id = Column(String, nullable=False, index=True)
    titulo = Column(String, default="")
    tipo = Column(String, default="")
    version = Column(String, default="1.0")
    contenido = Column(Text, default="")
    fecha_generacion = Column(String, default="")


class CourseRecord(Base):
    __tablename__ = "courses"

    id = Column(String, primary_key=True)
    client_id = Column(String, nullable=False, index=True)
    titulo = Column(String, default="")
    descripcion = Column(String, default="")
    duracion = Column(Integer, default=0)
    contenido = Column(Text, default="")
    evaluacion_json = Column(Text, default="{}")
    fecha_generacion = Column(String, default="")


class EvidenceRecord(Base):
    __tablename__ = "evidence_records"

    id = Column(String, primary_key=True)
    client_id = Column(String, nullable=False, index=True)
    tipo = Column(String, default="")
    descripcion = Column(Text, default="")
    fecha = Column(String, default="")
    responsable = Column(String, default="")
    archivo_path = Column(String, default="")
    version = Column(String, default="1.0")
    estado = Column(String, default="activo")


class AgentExecutionRecord(Base):
    __tablename__ = "agent_executions"

    id = Column(String, primary_key=True)
    client_id = Column(String, nullable=False, index=True)
    agent_name = Column(String, default="")
    status = Column(String, default="pendiente")
    started_at = Column(String, default="")
    completed_at = Column(String, default="")
    input_summary = Column(Text, default="")
    output_summary = Column(Text, default="")
    error_message = Column(Text, default="")


class MonitoringAlertRecord(Base):
    __tablename__ = "monitoring_alerts"

    id = Column(String, primary_key=True)
    client_id = Column(String, nullable=False, index=True)
    tipo = Column(String, default="")
    severidad = Column(String, default="")
    titulo = Column(String, default="")
    descripcion = Column(Text, default="")
    fuente = Column(String, default="")
    fecha_deteccion = Column(String, default="")
    accion_requerida = Column(Text, default="")
    estado = Column(String, default="nueva")


class ReportRecord(Base):
    __tablename__ = "reports"

    id = Column(String, primary_key=True)
    client_id = Column(String, nullable=False, index=True)
    tipo = Column(String, default="")
    titulo = Column(String, default="")
    contenido = Column(Text, default="")
    formato = Column(String, default="json")
    fecha_generacion = Column(String, default="")


# ---------------------------------------------------------------------------
# Table registry for dynamic CRUD
# ---------------------------------------------------------------------------

TABLE_MAP = {
    "clients": ClientRecord,
    "due_diligence": DueDiligenceRecord,
    "compliance_assessments": ComplianceAssessmentRecord,
    "risks": RiskRecord,
    "policies": PolicyRecord,
    "procedures": ProcedureRecord,
    "courses": CourseRecord,
    "evidence_records": EvidenceRecord,
    "agent_executions": AgentExecutionRecord,
    "monitoring_alerts": MonitoringAlertRecord,
    "reports": ReportRecord,
}


# ---------------------------------------------------------------------------
# DatabaseManager
# ---------------------------------------------------------------------------

class DatabaseManager:
    """Central database manager with CRUD operations, multi-tenant filtering,
    migration support, and JSON export."""

    def __init__(self, database_url: Optional[str] = None):
        if database_url:
            self._url = database_url
        else:
            self._url = self._resolve_url()

        self._engine = create_engine(
            self._url,
            echo=False,
            pool_pre_ping=True,
            **self._pool_kwargs(),
        )
        if "sqlite" in self._url:
            event.listen(self._engine, "connect", self._set_sqlite_pragma)

        self._SessionFactory = sessionmaker(bind=self._engine)
        self._session: Optional[Session] = None

    # -- lifecycle ----------------------------------------------------------

    def create_tables(self) -> None:
        Base.metadata.create_all(self._engine)

    def get_session(self) -> Session:
        if self._session is None or self._session.is_active is False:
            self._session = self._SessionFactory()
        return self._session

    def close(self) -> None:
        if self._session and self._session.is_active:
            self._session.close()
        self._session = None

    def drop_tables(self) -> None:
        Base.metadata.drop_all(self._engine)

    # -- internal helpers ---------------------------------------------------

    def _resolve_url(self) -> str:
        if db_config.ENGINE == "postgresql" and db_config.POSTGRESQL_URL:
            return db_config.POSTGRESQL_URL
        db_path = config.DB_PATH
        db_path.parent.mkdir(parents=True, exist_ok=True)
        return f"sqlite:///{db_path}"

    def _pool_kwargs(self) -> dict:
        if "sqlite" in self._url:
            return {}
        return {"pool_size": db_config.POOL_SIZE}

    @staticmethod
    def _set_sqlite_pragma(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA journal_mode=WAL")
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    @staticmethod
    def _now() -> str:
        return format_datetime()

    # ======================================================================
    # Generic CRUD
    # ======================================================================

    def _record_to_dict(self, record: Base) -> dict:
        data = {}
        for col in record.__table__.columns:
            val = getattr(record, col.name)
            if col.name.endswith("_json") and isinstance(val, str):
                val = safe_json_parse(val, val)
            data[col.name] = val
        return data

    # -- clients ------------------------------------------------------------

    def create_client(self, data: dict) -> dict:
        session = self.get_session()
        record = ClientRecord(
            id=data.get("id", generate_id()),
            razon_social=data.get("razon_social", ""),
            cuit=data.get("cuit", ""),
            industria=data.get("industria", ""),
            sector=data.get("sector", ""),
            tamano=data.get("tamano", ""),
            empleados=data.get("empleados", 0),
            facturacion=data.get("facturacion", 0.0),
            jurisdiccion=data.get("jurisdiccion", "CABA"),
            pais=data.get("pais", "Argentina"),
            created_at=data.get("created_at", self._now()),
        )
        session.add(record)
        session.commit()
        session.refresh(record)
        return self._record_to_dict(record)

    def get_client(self, client_id: str) -> Optional[dict]:
        session = self.get_session()
        record = session.query(ClientRecord).filter_by(id=client_id).first()
        return self._record_to_dict(record) if record else None

    def list_clients(self) -> List[dict]:
        session = self.get_session()
        records = session.query(ClientRecord).all()
        return [self._record_to_dict(r) for r in records]

    def update_client(self, client_id: str, data: dict) -> Optional[dict]:
        session = self.get_session()
        record = session.query(ClientRecord).filter_by(id=client_id).first()
        if not record:
            return None
        for key, val in data.items():
            if hasattr(record, key) and key != "id":
                setattr(record, key, val)
        session.commit()
        session.refresh(record)
        return self._record_to_dict(record)

    def delete_client(self, client_id: str) -> bool:
        session = self.get_session()
        record = session.query(ClientRecord).filter_by(id=client_id).first()
        if not record:
            return False
        session.delete(record)
        session.commit()
        return True

    # -- due diligence ------------------------------------------------------

    def create_due_diligence(self, data: dict) -> dict:
        session = self.get_session()
        datos = data.get("datos_json", {})
        if isinstance(datos, dict):
            datos = json.dumps(datos, ensure_ascii=False)
        record = DueDiligenceRecord(
            id=data.get("id", generate_id()),
            client_id=data.get("client_id", ""),
            fecha=data.get("fecha", self._now()),
            estado=data.get("estado", "pendiente"),
            puntuacion_total=data.get("puntuacion_total", 0.0),
            nivel_riesgo=data.get("nivel_riesgo", ""),
            datos_json=datos,
            reporte_text=data.get("reporte_text", ""),
        )
        session.add(record)
        session.commit()
        session.refresh(record)
        return self._record_to_dict(record)

    def get_due_diligence(self, dd_id: str) -> Optional[dict]:
        session = self.get_session()
        record = session.query(DueDiligenceRecord).filter_by(id=dd_id).first()
        return self._record_to_dict(record) if record else None

    def list_due_diligence(self, client_id: str) -> List[dict]:
        session = self.get_session()
        records = session.query(DueDiligenceRecord).filter_by(client_id=client_id).all()
        return [self._record_to_dict(r) for r in records]

    def update_due_diligence(self, dd_id: str, data: dict) -> Optional[dict]:
        session = self.get_session()
        record = session.query(DueDiligenceRecord).filter_by(id=dd_id).first()
        if not record:
            return None
        for key, val in data.items():
            if hasattr(record, key) and key != "id":
                if key == "datos_json" and isinstance(val, dict):
                    val = json.dumps(val, ensure_ascii=False)
                setattr(record, key, val)
        session.commit()
        session.refresh(record)
        return self._record_to_dict(record)

    def delete_due_diligence(self, dd_id: str) -> bool:
        session = self.get_session()
        record = session.query(DueDiligenceRecord).filter_by(id=dd_id).first()
        if not record:
            return False
        session.delete(record)
        session.commit()
        return True

    # -- compliance assessments ---------------------------------------------

    def create_assessment(self, data: dict) -> dict:
        session = self.get_session()
        record = ComplianceAssessmentRecord(
            id=data.get("id", generate_id()),
            client_id=data.get("client_id", ""),
            dd_id=data.get("dd_id", ""),
            compliance_score=data.get("compliance_score", 0.0),
            maturity_level=data.get("maturity_level", 1),
            maturity_description=data.get("maturity_description", ""),
            fecha=data.get("fecha", self._now()),
        )
        session.add(record)
        session.commit()
        session.refresh(record)
        return self._record_to_dict(record)

    def get_assessment(self, assessment_id: str) -> Optional[dict]:
        session = self.get_session()
        record = session.query(ComplianceAssessmentRecord).filter_by(id=assessment_id).first()
        return self._record_to_dict(record) if record else None

    def list_assessments(self, client_id: str) -> List[dict]:
        session = self.get_session()
        records = session.query(ComplianceAssessmentRecord).filter_by(client_id=client_id).all()
        return [self._record_to_dict(r) for r in records]

    def update_assessment(self, assessment_id: str, data: dict) -> Optional[dict]:
        session = self.get_session()
        record = session.query(ComplianceAssessmentRecord).filter_by(id=assessment_id).first()
        if not record:
            return None
        for key, val in data.items():
            if hasattr(record, key) and key != "id":
                setattr(record, key, val)
        session.commit()
        session.refresh(record)
        return self._record_to_dict(record)

    def delete_assessment(self, assessment_id: str) -> bool:
        session = self.get_session()
        record = session.query(ComplianceAssessmentRecord).filter_by(id=assessment_id).first()
        if not record:
            return False
        session.delete(record)
        session.commit()
        return True

    # -- risks --------------------------------------------------------------

    def create_risk(self, data: dict) -> dict:
        session = self.get_session()
        record = RiskRecord(
            id=data.get("id", generate_id()),
            client_id=data.get("client_id", ""),
            assessment_id=data.get("assessment_id", ""),
            risk_id=data.get("risk_id", ""),
            categoria=data.get("categoria", ""),
            proceso=data.get("proceso", ""),
            area=data.get("area", ""),
            tipo=data.get("tipo", ""),
            descripcion=data.get("descripcion", ""),
            probabilidad=data.get("probabilidad", 0.0),
            impacto=data.get("impacto", 0.0),
            riesgo_inherente=data.get("riesgo_inherente", 0.0),
            riesgo_residual=data.get("riesgo_residual", 0.0),
            prioridad=data.get("prioridad", ""),
            controles=data.get("controles", ""),
            normativa=data.get("normativa", ""),
            estado=data.get("estado", "identificado"),
        )
        session.add(record)
        session.commit()
        session.refresh(record)
        return self._record_to_dict(record)

    def get_risk(self, risk_id: str) -> Optional[dict]:
        session = self.get_session()
        record = session.query(RiskRecord).filter_by(id=risk_id).first()
        return self._record_to_dict(record) if record else None

    def list_risks(self, client_id: str, assessment_id: Optional[str] = None) -> List[dict]:
        session = self.get_session()
        query = session.query(RiskRecord).filter_by(client_id=client_id)
        if assessment_id:
            query = query.filter_by(assessment_id=assessment_id)
        return [self._record_to_dict(r) for r in query.all()]

    def update_risk(self, risk_db_id: str, data: dict) -> Optional[dict]:
        session = self.get_session()
        record = session.query(RiskRecord).filter_by(id=risk_db_id).first()
        if not record:
            return None
        for key, val in data.items():
            if hasattr(record, key) and key != "id":
                setattr(record, key, val)
        session.commit()
        session.refresh(record)
        return self._record_to_dict(record)

    def delete_risk(self, risk_db_id: str) -> bool:
        session = self.get_session()
        record = session.query(RiskRecord).filter_by(id=risk_db_id).first()
        if not record:
            return False
        session.delete(record)
        session.commit()
        return True

    # -- policies -----------------------------------------------------------

    def create_policy(self, data: dict) -> dict:
        session = self.get_session()
        tags = data.get("tags_json", [])
        if isinstance(tags, list):
            tags = json.dumps(tags, ensure_ascii=False)
        record = PolicyRecord(
            id=data.get("id", generate_id()),
            client_id=data.get("client_id", ""),
            titulo=data.get("titulo", ""),
            tipo=data.get("tipo", ""),
            version=data.get("version", "1.0"),
            contenido=data.get("contenido", ""),
            fecha_generacion=data.get("fecha_generacion", self._now()),
            tags_json=tags,
        )
        session.add(record)
        session.commit()
        session.refresh(record)
        return self._record_to_dict(record)

    def get_policy(self, policy_id: str) -> Optional[dict]:
        session = self.get_session()
        record = session.query(PolicyRecord).filter_by(id=policy_id).first()
        return self._record_to_dict(record) if record else None

    def list_policies(self, client_id: str) -> List[dict]:
        session = self.get_session()
        records = session.query(PolicyRecord).filter_by(client_id=client_id).all()
        return [self._record_to_dict(r) for r in records]

    def update_policy(self, policy_id: str, data: dict) -> Optional[dict]:
        session = self.get_session()
        record = session.query(PolicyRecord).filter_by(id=policy_id).first()
        if not record:
            return None
        for key, val in data.items():
            if hasattr(record, key) and key != "id":
                if key == "tags_json" and isinstance(val, list):
                    val = json.dumps(val, ensure_ascii=False)
                setattr(record, key, val)
        session.commit()
        session.refresh(record)
        return self._record_to_dict(record)

    def delete_policy(self, policy_id: str) -> bool:
        session = self.get_session()
        record = session.query(PolicyRecord).filter_by(id=policy_id).first()
        if not record:
            return False
        session.delete(record)
        session.commit()
        return True

    # -- procedures ---------------------------------------------------------

    def create_procedure(self, data: dict) -> dict:
        session = self.get_session()
        record = ProcedureRecord(
            id=data.get("id", generate_id()),
            client_id=data.get("client_id", ""),
            titulo=data.get("titulo", ""),
            tipo=data.get("tipo", ""),
            version=data.get("version", "1.0"),
            contenido=data.get("contenido", ""),
            fecha_generacion=data.get("fecha_generacion", self._now()),
        )
        session.add(record)
        session.commit()
        session.refresh(record)
        return self._record_to_dict(record)

    def get_procedure(self, procedure_id: str) -> Optional[dict]:
        session = self.get_session()
        record = session.query(ProcedureRecord).filter_by(id=procedure_id).first()
        return self._record_to_dict(record) if record else None

    def list_procedures(self, client_id: str) -> List[dict]:
        session = self.get_session()
        records = session.query(ProcedureRecord).filter_by(client_id=client_id).all()
        return [self._record_to_dict(r) for r in records]

    def update_procedure(self, procedure_id: str, data: dict) -> Optional[dict]:
        session = self.get_session()
        record = session.query(ProcedureRecord).filter_by(id=procedure_id).first()
        if not record:
            return None
        for key, val in data.items():
            if hasattr(record, key) and key != "id":
                setattr(record, key, val)
        session.commit()
        session.refresh(record)
        return self._record_to_dict(record)

    def delete_procedure(self, procedure_id: str) -> bool:
        session = self.get_session()
        record = session.query(ProcedureRecord).filter_by(id=procedure_id).first()
        if not record:
            return False
        session.delete(record)
        session.commit()
        return True

    # -- courses ------------------------------------------------------------

    def create_course(self, data: dict) -> dict:
        session = self.get_session()
        evaluacion = data.get("evaluacion_json", {})
        if isinstance(evaluacion, dict):
            evaluacion = json.dumps(evaluacion, ensure_ascii=False)
        record = CourseRecord(
            id=data.get("id", generate_id()),
            client_id=data.get("client_id", ""),
            titulo=data.get("titulo", ""),
            descripcion=data.get("descripcion", ""),
            duracion=data.get("duracion", 0),
            contenido=data.get("contenido", ""),
            evaluacion_json=evaluacion,
            fecha_generacion=data.get("fecha_generacion", self._now()),
        )
        session.add(record)
        session.commit()
        session.refresh(record)
        return self._record_to_dict(record)

    def get_course(self, course_id: str) -> Optional[dict]:
        session = self.get_session()
        record = session.query(CourseRecord).filter_by(id=course_id).first()
        return self._record_to_dict(record) if record else None

    def list_courses(self, client_id: str) -> List[dict]:
        session = self.get_session()
        records = session.query(CourseRecord).filter_by(client_id=client_id).all()
        return [self._record_to_dict(r) for r in records]

    def update_course(self, course_id: str, data: dict) -> Optional[dict]:
        session = self.get_session()
        record = session.query(CourseRecord).filter_by(id=course_id).first()
        if not record:
            return None
        for key, val in data.items():
            if hasattr(record, key) and key != "id":
                if key == "evaluacion_json" and isinstance(val, dict):
                    val = json.dumps(val, ensure_ascii=False)
                setattr(record, key, val)
        session.commit()
        session.refresh(record)
        return self._record_to_dict(record)

    def delete_course(self, course_id: str) -> bool:
        session = self.get_session()
        record = session.query(CourseRecord).filter_by(id=course_id).first()
        if not record:
            return False
        session.delete(record)
        session.commit()
        return True

    # -- evidence records ---------------------------------------------------

    def create_evidence(self, data: dict) -> dict:
        session = self.get_session()
        record = EvidenceRecord(
            id=data.get("id", generate_id()),
            client_id=data.get("client_id", ""),
            tipo=data.get("tipo", ""),
            descripcion=data.get("descripcion", ""),
            fecha=data.get("fecha", self._now()),
            responsable=data.get("responsable", ""),
            archivo_path=data.get("archivo_path", ""),
            version=data.get("version", "1.0"),
            estado=data.get("estado", "activo"),
        )
        session.add(record)
        session.commit()
        session.refresh(record)
        return self._record_to_dict(record)

    def get_evidence(self, evidence_id: str) -> Optional[dict]:
        session = self.get_session()
        record = session.query(EvidenceRecord).filter_by(id=evidence_id).first()
        return self._record_to_dict(record) if record else None

    def list_evidence(self, client_id: str) -> List[dict]:
        session = self.get_session()
        records = session.query(EvidenceRecord).filter_by(client_id=client_id).all()
        return [self._record_to_dict(r) for r in records]

    def update_evidence(self, evidence_id: str, data: dict) -> Optional[dict]:
        session = self.get_session()
        record = session.query(EvidenceRecord).filter_by(id=evidence_id).first()
        if not record:
            return None
        for key, val in data.items():
            if hasattr(record, key) and key != "id":
                setattr(record, key, val)
        session.commit()
        session.refresh(record)
        return self._record_to_dict(record)

    def delete_evidence(self, evidence_id: str) -> bool:
        session = self.get_session()
        record = session.query(EvidenceRecord).filter_by(id=evidence_id).first()
        if not record:
            return False
        session.delete(record)
        session.commit()
        return True

    # -- agent executions ---------------------------------------------------

    def create_agent_execution(self, data: dict) -> dict:
        session = self.get_session()
        record = AgentExecutionRecord(
            id=data.get("id", generate_id()),
            client_id=data.get("client_id", ""),
            agent_name=data.get("agent_name", ""),
            status=data.get("status", "pendiente"),
            started_at=data.get("started_at", self._now()),
            completed_at=data.get("completed_at", ""),
            input_summary=data.get("input_summary", ""),
            output_summary=data.get("output_summary", ""),
            error_message=data.get("error_message", ""),
        )
        session.add(record)
        session.commit()
        session.refresh(record)
        return self._record_to_dict(record)

    def get_agent_execution(self, execution_id: str) -> Optional[dict]:
        session = self.get_session()
        record = session.query(AgentExecutionRecord).filter_by(id=execution_id).first()
        return self._record_to_dict(record) if record else None

    def list_agent_executions(self, client_id: str) -> List[dict]:
        session = self.get_session()
        records = session.query(AgentExecutionRecord).filter_by(client_id=client_id).all()
        return [self._record_to_dict(r) for r in records]

    def update_agent_execution(self, execution_id: str, data: dict) -> Optional[dict]:
        session = self.get_session()
        record = session.query(AgentExecutionRecord).filter_by(id=execution_id).first()
        if not record:
            return None
        for key, val in data.items():
            if hasattr(record, key) and key != "id":
                setattr(record, key, val)
        session.commit()
        session.refresh(record)
        return self._record_to_dict(record)

    def delete_agent_execution(self, execution_id: str) -> bool:
        session = self.get_session()
        record = session.query(AgentExecutionRecord).filter_by(id=execution_id).first()
        if not record:
            return False
        session.delete(record)
        session.commit()
        return True

    # -- monitoring alerts --------------------------------------------------

    def create_alert(self, data: dict) -> dict:
        session = self.get_session()
        record = MonitoringAlertRecord(
            id=data.get("id", generate_id()),
            client_id=data.get("client_id", ""),
            tipo=data.get("tipo", ""),
            severidad=data.get("severidad", ""),
            titulo=data.get("titulo", ""),
            descripcion=data.get("descripcion", ""),
            fuente=data.get("fuente", ""),
            fecha_deteccion=data.get("fecha_deteccion", self._now()),
            accion_requerida=data.get("accion_requerida", ""),
            estado=data.get("estado", "nueva"),
        )
        session.add(record)
        session.commit()
        session.refresh(record)
        return self._record_to_dict(record)

    def get_alert(self, alert_id: str) -> Optional[dict]:
        session = self.get_session()
        record = session.query(MonitoringAlertRecord).filter_by(id=alert_id).first()
        return self._record_to_dict(record) if record else None

    def list_alerts(self, client_id: str) -> List[dict]:
        session = self.get_session()
        records = session.query(MonitoringAlertRecord).filter_by(client_id=client_id).all()
        return [self._record_to_dict(r) for r in records]

    def update_alert(self, alert_id: str, data: dict) -> Optional[dict]:
        session = self.get_session()
        record = session.query(MonitoringAlertRecord).filter_by(id=alert_id).first()
        if not record:
            return None
        for key, val in data.items():
            if hasattr(record, key) and key != "id":
                setattr(record, key, val)
        session.commit()
        session.refresh(record)
        return self._record_to_dict(record)

    def delete_alert(self, alert_id: str) -> bool:
        session = self.get_session()
        record = session.query(MonitoringAlertRecord).filter_by(id=alert_id).first()
        if not record:
            return False
        session.delete(record)
        session.commit()
        return True

    # -- reports ------------------------------------------------------------

    def create_report(self, data: dict) -> dict:
        session = self.get_session()
        record = ReportRecord(
            id=data.get("id", generate_id()),
            client_id=data.get("client_id", ""),
            tipo=data.get("tipo", ""),
            titulo=data.get("titulo", ""),
            contenido=data.get("contenido", ""),
            formato=data.get("formato", "json"),
            fecha_generacion=data.get("fecha_generacion", self._now()),
        )
        session.add(record)
        session.commit()
        session.refresh(record)
        return self._record_to_dict(record)

    def get_report(self, report_id: str) -> Optional[dict]:
        session = self.get_session()
        record = session.query(ReportRecord).filter_by(id=report_id).first()
        return self._record_to_dict(record) if record else None

    def list_reports(self, client_id: str) -> List[dict]:
        session = self.get_session()
        records = session.query(ReportRecord).filter_by(client_id=client_id).all()
        return [self._record_to_dict(r) for r in records]

    def update_report(self, report_id: str, data: dict) -> Optional[dict]:
        session = self.get_session()
        record = session.query(ReportRecord).filter_by(id=report_id).first()
        if not record:
            return None
        for key, val in data.items():
            if hasattr(record, key) and key != "id":
                setattr(record, key, val)
        session.commit()
        session.refresh(record)
        return self._record_to_dict(record)

    def delete_report(self, report_id: str) -> bool:
        session = self.get_session()
        record = session.query(ReportRecord).filter_by(id=report_id).first()
        if not record:
            return False
        session.delete(record)
        session.commit()
        return True

    # ======================================================================
    # JSON Export
    # ======================================================================

    def export_table_json(self, table_name: str, client_id: Optional[str] = None) -> str:
        if table_name not in TABLE_MAP:
            return json.dumps({"error": f"Unknown table: {table_name}"})
        session = self.get_session()
        model = TABLE_MAP[table_name]
        query = session.query(model)
        if hasattr(model, "client_id") and client_id:
            query = query.filter_by(client_id=client_id)
        records = query.all()
        data = [self._record_to_dict(r) for r in records]
        return json.dumps(data, indent=2, ensure_ascii=False, default=str)

    def export_client_data(self, client_id: str) -> dict:
        result = {}
        for table_name in TABLE_MAP:
            session = self.get_session()
            model = TABLE_MAP[table_name]
            query = session.query(model)
            if hasattr(model, "client_id"):
                query = query.filter_by(client_id=client_id)
            result[table_name] = [self._record_to_dict(r) for r in query.all()]
        return result

    def export_client_json(self, client_id: str) -> str:
        data = self.export_client_data(client_id)
        return json.dumps(data, indent=2, ensure_ascii=False, default=str)
