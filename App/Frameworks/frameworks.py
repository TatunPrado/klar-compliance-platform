"""
KLAR Compliance - Compliance Frameworks Module
Structured compliance frameworks with requirements and assessment criteria.
"""

from datetime import datetime
from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class FrameworkComponent:
    name: str
    description: str
    principles: List[str] = field(default_factory=list)
    requirements: List[str] = field(default_factory=list)
    assessment_criteria: List[str] = field(default_factory=list)
    maturity_levels: Dict[int, str] = field(default_factory=dict)


@dataclass
class ComplianceFramework:
    framework_id: str
    name: str
    description: str
    version: str
    scope: str
    regulatory_references: List[str]
    components: List[FrameworkComponent]
    total_principles: int = 0
    total_requirements: int = 0


class FrameworkManager:
    """Manages all compliance frameworks for KLAR platform."""

    def __init__(self):
        self.frameworks = self._load_frameworks()

    def _load_frameworks(self) -> dict:
        return {
            "coso": self._build_coso_framework(),
            "iso_37301": self._build_iso_37301_framework(),
            "iso_37001": self._build_iso_37001_framework(),
            "ley_27401": self._build_ley_27401_framework(),
            "three_lines": self._build_three_lines_framework(),
            "erm": self._build_erm_framework(),
            "maturity_model": self._build_maturity_model(),
        }

    def get_framework(self, framework_id: str) -> ComplianceFramework:
        if framework_id not in self.frameworks:
            raise ValueError(f"Framework '{framework_id}' not found. Available: {list(self.frameworks.keys())}")
        return self.frameworks[framework_id]

    def list_frameworks(self) -> list:
        return [
            {
                "id": fw.framework_id,
                "name": fw.name,
                "description": fw.description,
                "total_principles": fw.total_principles,
                "total_requirements": fw.total_requirements,
            }
            for fw in self.frameworks.values()
        ]

    def assess_compliance(self, framework_id: str, assessment_data: dict) -> dict:
        framework = self.get_framework(framework_id)
        results = {
            "framework": framework.name,
            "assessment_date": datetime.now().isoformat(),
            "components": {},
            "overall_score": 0,
            "total_controls": 0,
            "compliant_controls": 0,
        }
        total_score = 0
        total_reqs = 0
        compliant_reqs = 0
        for component in framework.components:
            comp_data = assessment_data.get(component.name, {})
            comp_score = 0
            comp_total = len(component.requirements)
            comp_compliant = 0
            req_results = []
            for req in component.requirements:
                is_compliant = comp_data.get(req, False)
                if is_compliant:
                    comp_compliant += 1
                    comp_score += 1
                req_results.append({"requirement": req, "compliant": is_compliant})
            comp_pct = (comp_compliant / comp_total * 100) if comp_total > 0 else 0
            results["components"][component.name] = {
                "score": comp_score,
                "total": comp_total,
                "compliant": comp_compliant,
                "percentage": round(comp_pct, 1),
                "requirements": req_results,
            }
            total_score += comp_score
            total_reqs += comp_total
            compliant_reqs += comp_compliant
        overall_pct = (compliant_reqs / total_reqs * 100) if total_reqs > 0 else 0
        results["overall_score"] = round(overall_pct, 1)
        results["total_controls"] = total_reqs
        results["compliant_controls"] = compliant_reqs
        return results

    def get_maturity_assessment(self, framework_id: str, scores: dict) -> dict:
        framework = self.get_framework(framework_id)
        component_maturities = {}
        for component in framework.components:
            score = scores.get(component.name, 0)
            if score >= 0.9:
                level = 5
                label = "Optimizado"
            elif score >= 0.75:
                level = 4
                label = "Gestionado"
            elif score >= 0.6:
                level = 3
                label = "Definido"
            elif score >= 0.4:
                level = 2
                label = "Repetible"
            else:
                level = 1
                label = "Inicial"
            component_maturities[component.name] = {
                "level": level,
                "label": label,
                "score": round(score * 100, 1),
                "description": component.maturity_levels.get(level, "N/A"),
            }
        avg_level = sum(c["level"] for c in component_maturities.values()) / len(component_maturities) if component_maturities else 0
        return {
            "framework": framework.name,
            "assessment_date": datetime.now().isoformat(),
            "overall_maturity_level": round(avg_level, 1),
            "components": component_maturities,
        }

    # =========================================================================
    # FRAMEWORK 1: COSO INTERNAL CONTROLS
    # =========================================================================
    def _build_coso_framework(self) -> ComplianceFramework:
        components = [
            FrameworkComponent(
                name="Ambiente de Control",
                description="Conjunto de estandares, procesos y estructuras que proporcionan la base para la ejecucion del control interno en toda la organizacion.",
                principles=[
                    "La organizacion demuestra compromiso con la integridad y valores eticos",
                    "El Directorio demuestra independencia del gerenciamiento y ejerce supervision",
                    "La estructura, autoridad y responsabilidad se establecen para lograr objetivos",
                    "La organizacion demuestra compromiso con la competencia",
                    "La organizacion impulsa la responsabilidad individual por el control interno",
                ],
                requirements=[
                    "Codigo de etica y conducta aprobado y comunicado",
                    "Estructura de gobernanza definida con roles y responsabilidades claros",
                    "Tono desde la cima documentado y demostrable",
                    "Politica de recursos humanos que promueva la competencia y la integridad",
                    "Evaluaciones periodicas del ambiente de control",
                    "Programa de capacitacion en cumplimiento y etica",
                    "Canales de denuncia disponibles y operativos",
                    "Declaraciones de conflictos de interes actualizadas",
                ],
                assessment_criteria=[
                    "Existe codigo de etica aprobado y actualizado",
                    "El Directorio tiene comites independientes (auditoria, nombramientos)",
                    "La carta organizativa esta actualizada y es conocida",
                    "Se realizan evaluaciones de desempeno etico anualmente",
                    "Hay evidencia de comunicaciones eticas desde la direccion",
                    "El canal de denuncias esta operativo y tiene casos registrados",
                ],
                maturity_levels={
                    1: "Ambiente de control informal, sin politicas documentadas",
                    2: "Politicas basicas establecidas pero no comunicadas uniformemente",
                    3: "Politicas documentadas, comunicadas y con capacitacion regular",
                    4: "Ambiente de control medido con indicadores y mejoras continuas",
                    5: "Cultura de cumplimiento integrada en la estrategia organizacional",
                },
            ),
            FrameworkComponent(
                name="Evaluacion de Riesgos",
                description="Proceso para identificar y analizar los riesgos relevantes que impiden el logro de los objetivos de la organizacion.",
                principles=[
                    "La organizacion define objetivos claros a nivel estrategico y operativo",
                    "La organizacion identifica y analiza los riesgos que impiden el logro de objetivos",
                    "La organizacion evalua los riesgos de fraude",
                    "La organizacion identifica y evalua los cambios significativos",
                ],
                requirements=[
                    "Metodologia de evaluacion de riesgos documentada y aplicada",
                    "Mapa de riesgos actualizado al menos anualmente",
                    "Riesgos de fraude incluidos en la evaluacion",
                    "Riesgos regulatorios evaluados por jurisdiccion",
                    "Riesgos de terceros evaluados en la cadena de valor",
                    "Proceso para identificar cambios en el entorno de riesgo",
                    "Riesgos clasificados por probabilidad e impacto",
                    "Planes de mitigacion para riesgos de alto nivel",
                ],
                assessment_criteria=[
                    "Existe un proceso formal de evaluacion de riesgos",
                    "El mapa de riesgos es revisado por el Directorio",
                    "Los riesgos estan cuantificados y priorizados",
                    "Se realizan evaluaciones ante cambios significativos",
                    "Los riesgos de corrupcion y fraude estan explicitamente evaluados",
                    "Hay planes de accion documentados para cada riesgo de alto nivel",
                ],
                maturity_levels={
                    1: "No existe evaluacion formal de riesgos",
                    2: "Evaluacion basica realizada esporadicamente",
                    3: "Evaluacion anual sistematica con metodologia definida",
                    4: "Evaluacion continua con indicadores y monitoreo en tiempo real",
                    5: "Evaluacion integrada con estrategia y toma de decisiones empresariales",
                },
            ),
            FrameworkComponent(
                name="Actividades de Control",
                description="Politicas y procedimientos que ayudan a asegurar que se esten tomando las acciones necesarias para mitigar los riesgos identificados.",
                principles=[
                    "La organizacion selecciona y desarrolla actividades de control que mitigan los riesgos",
                    "La organizacion selecciona y desarrolla controles generales de tecnologia",
                    "La organizacion establece politicas y procedimientos para objetivos especificos",
                ],
                requirements=[
                    "Politicas documentadas para areas criticas de negocio",
                    "Controles preventivos, detectivos y correctivos definidos",
                    "Segregacion de funciones en procesos criticos",
                    "Autorizaciones y aprobaciones definidas por niveles",
                    "Controles de acceso fisico y logico a activos criticos",
                    "Procedimientos de conciliacion y revision",
                    "Controles sobre procesamiento de transacciones",
                    "Politicas de seguridad de la informacion implementadas",
                ],
                assessment_criteria=[
                    "Existen politicas documentadas para procesos criticos",
                    "La segregacion de funciones esta implementada y monitoreada",
                    "Los controles son evaluados periodicamente",
                    "Las aprobaciones se realizan segun la matriz de autorizacion",
                    "Los controles de TI estan alineados con ISO 27001",
                    "Hay evidencia de revision y monitoreo de controles",
                ],
                maturity_levels={
                    1: "Controles ad-hoc, reactivos ante problemas",
                    2: "Controles basicos establecidos pero no documentados completamente",
                    3: "Controles documentados, implementados y con revision periodica",
                    4: "Controles automatizados donde es posible, medidos con KPIs",
                    5: "Controles optimizados con analisis predictivo y mejora continua",
                },
            ),
            FrameworkComponent(
                name="Informacion y Comunicacion",
                description="Informacion necesaria para identificar, capturar y comunicar informacion en tiempo util y formato adecuado para que las personas cumplan sus responsabilidades.",
                principles=[
                    "La organizacion genera o utiliza informacion relevante para el control interno",
                    "La organizacion comunica informacion de control interno internamente",
                    "La organizacion comunica informacion de control interno externamente",
                ],
                requirements=[
                    "Sistemas de informacion confiables y precisos",
                    "Reportes financieros exactos y oportunos",
                    "Comunicacion de politicas y procedimientos a todo el personal",
                    "Retroalimentacion sobre el control interno desde todas las areas",
                    "Comunicacion externa con stakeholders relevantes",
                    "Proteccion de la informacion confidencial",
                    "Registros suficientes para respaldar las transacciones",
                    "Canal de comunicacion para reportar fallas en el control",
                ],
                assessment_criteria=[
                    "Los sistemas de informacion producen datos confiables",
                    "Los reportes financieros son revisados y certificados",
                    "Las politicas se comunican y se confirma su recepcion",
                    "Existe un proceso para reportar fallas de control",
                    "La informacion confidencial esta protegida y clasificada",
                    "Los registros se mantienen segun la politica de retencion",
                ],
                maturity_levels={
                    1: "Informacion fragmentada, sin sistemas integrados",
                    2: "Sistemas basicos implementados, comunicacion esporadica",
                    3: "Sistemas integrados con reportes periodicos y comunicacion formal",
                    4: "Informacion en tiempo real con dashboards y KPIs",
                    5: "Informacion analitica predictiva integrada en la toma de decisiones",
                },
            ),
            FrameworkComponent(
                name="Actividades de Seguimiento",
                description="Evaluacion continua o separa del sistema de control interno para determinar si es efectivo y se mantiene en el tiempo.",
                principles=[
                    "La organizacion evalua y comunica las deficiencias del control interno de manera oportuna",
                ],
                requirements=[
                    "Auditoria interna independiente y competente",
                    "Evaluaciones continuas del control interno",
                    "Monitoreo de indicadores clave de control",
                    "Seguimiento de deficiencias identificadas y planes de accion",
                    "Revision del Directorio sobre la eficacia del control interno",
                    "Evaluaciones periodicas por parte de management",
                    "Proceso de seguimiento y cierre de hallazgos",
                    "Benchmarking con practicas del mercado",
                ],
                assessment_criteria=[
                    "La funcion de auditoria interna tiene independencia organizacional",
                    "Se realizan auditorias segun un plan anual basado en riesgos",
                    "Los hallazgos se documentan y se siguen planes de remediacion",
                    "El Directorio recibe reportes periodicos sobre el control interno",
                    "Las evaluaciones de control se realizan anualmente",
                    "Existe un proceso formal de seguimiento de deficiencias",
                ],
                maturity_levels={
                    1: "Sin actividades formales de seguimiento",
                    2: "Auditoria basica reactiva, sin plan anual",
                    3: "Auditoria interna con plan anual y seguimiento de hallazgos",
                    4: "Monitoreo continuo con indicadores automatizados",
                    5: "Seguimiento predictivo e integrado con la estrategia empresarial",
                },
            ),
        ]
        total_principles = sum(len(c.principles) for c in components)
        total_requirements = sum(len(c.requirements) for c in components)
        return ComplianceFramework(
            framework_id="coso",
            name="COSO Internal Control - Integrated Framework",
            description="Marco de referencia para el diseno, implementacion y evaluacion de sistemas de control interno, utilizado como base para el cumplimiento normativo y la gestion de riesgos corporativos.",
            version="2013",
            scope="Todas las areas y procesos de la organizacion",
            regulatory_references=[
                "Sarbanes-Oxley Act (SOX)",
                "Ley 27401 de Responsabilidad Penal Empresaria",
                "ISO 37301 - Sistemas de Gestion de Cumplimiento",
                "Basilea III (para entidades financieras)",
            ],
            components=components,
            total_principles=total_principles,
            total_requirements=total_requirements,
        )

    # =========================================================================
    # FRAMEWORK 2: ISO 37301 - COMPLIANCE MANAGEMENT SYSTEM
    # =========================================================================
    def _build_iso_37301_framework(self) -> ComplianceFramework:
        components = [
            FrameworkComponent(
                name="Contexto de la Organizacion",
                description="Comprension de la organizacion y su contexto, y las necesidades y expectativas de las partes interesadas.",
                principles=[
                    "Comprender la organizacion y su contexto externo e interno",
                    "Identificar las necesidades y expectativas de las partes interesadas",
                    "Determinar el alcance del sistema de gestion de cumplimiento",
                ],
                requirements=[
                    "Analisis del contexto externo (regulatorio, economico, social, tecnologico)",
                    "Analisis del contexto interno (cultura, estructura, capacidades)",
                    "Identificacion de partes interesadas y sus requisitos",
                    "Determinacion del alcance del SGCOM",
                    "Documentacion del alcance del SGCOM",
                ],
                assessment_criteria=[
                    "Existe un analisis documentado del contexto de la organizacion",
                    "Las partes interesadas estan identificadas y sus requisitos evaluados",
                    "El alcance del SGCOM esta definido y documentado",
                    "El contexto se actualiza periodicamente",
                ],
                maturity_levels={
                    1: "No se ha realizado analisis de contexto",
                    2: "Analisis basico realizado sin documentacion formal",
                    3: "Analisis documentado y actualizado anualmente",
                    4: "Analisis integrado con la planificacion estrategica",
                    5: "Analisis continuo con monitoreo del entorno en tiempo real",
                },
            ),
            FrameworkComponent(
                name="Liderazgo y Compromiso",
                description="Compromiso de la alta direccion con el sistema de gestion de cumplimiento, estableciendo politicas y asignando responsabilidades.",
                principles=[
                    "Compromiso de la alta direccion con el cumplimiento",
                    "Establecimiento de politicas de cumplimiento",
                    "Asignacion de roles, responsabilidades y autoridades",
                    "Comunicacion de la importancia del cumplimiento",
                ],
                requirements=[
                    "Politica de cumplimiento aprobada por la alta direccion",
                    "Nombramiento de oficial de cumplimiento con autoridad directa",
                    "Asignacion de recursos adecuados al programa de cumplimiento",
                    "Integracion del cumplimiento en procesos de negocio",
                    "Comunicacion del compromiso a toda la organizacion",
                    "Revision del sistema por parte de la alta direccion",
                ],
                assessment_criteria=[
                    "La politica de cumplimiento esta aprobada y comunicada",
                    "El oficial de cumplimiento reporta a la alta direccion",
                    "Los recursos asignados son adecuados para el alcance del programa",
                    "Hay evidencia de revision del sistema por la alta direccion",
                    "La politica se revisa al menos anualmente",
                ],
                maturity_levels={
                    1: "Sin compromiso formal de la alta direccion",
                    2: "Compromiso verbal sin asignacion formal de recursos",
                    3: "Politica aprobada, oficial designado con recursos definidos",
                    4: "Compromiso medido con indicadores y revisado por el Directorio",
                    5: "Compromiso integrado en la estrategia y cultura organizacional",
                },
            ),
            FrameworkComponent(
                name="Planificacion",
                description="Procesos para identificar riesgos y oportunidades de cumplimiento, establecer objetivos y planificar acciones.",
                principles=[
                    "Identificar riesgos y oportunidades de cumplimiento",
                    "Establecer objetivos de cumplimiento medibles",
                    "Planificar acciones para alcanzar los objetivos",
                ],
                requirements=[
                    "Evaluacion de riesgos de cumplimiento documentada",
                    "Objetivos de cumplimiento definidos por area y nivel jerarquico",
                    "Planes de accion con responsables, plazos y metricas",
                    "Planificacion ante cambios en el contexto o la organizacion",
                    "Evaluacion de riesgos de integridad en operaciones nuevas",
                ],
                assessment_criteria=[
                    "La evaluacion de riesgos de cumplimiento es periodica y sistematica",
                    "Los objetivos de cumplimiento son SMART (especificos, medibles, etc.)",
                    "Los planes de accion tienen seguimiento documentado",
                    "Se evaluan riesgos antes de iniciar operaciones nuevas",
                ],
                maturity_levels={
                    1: "Sin planificacion formal de cumplimiento",
                    2: "Planificacion basica sin evaluacion de riesgos",
                    3: "Evaluacion de riesgos anual con planes de accion documentados",
                    4: "Planificacion integrada con la gestion de riesgos empresariales",
                    5: "Planificacion predictiva con analisis de tendencias del entorno",
                },
            ),
            FrameworkComponent(
                name="Soporte",
                description="Recursos, competencias, toma de conciencia, comunicacion, documentacion e informacion necesarios para el SGCOM.",
                principles=[
                    "Proporcionar recursos adecuados",
                    "Asegurar competencia del personal",
                    "Generar toma de conciencia sobre cumplimiento",
                    "Establecer canales de comunicacion efectivos",
                    "Mantener documentacion controlada",
                ],
                requirements=[
                    "Presupuesto asignado para el programa de cumplimiento",
                    "Programa de capacitacion en cumplimiento anual",
                    "Evaluaciones de competencia en cumplimiento",
                    "Canal de denuncias operativo y comunicado",
                    "Sistema de gestion documental para cumplimiento",
                    "Indicadores de cumplimiento medidos y reportados",
                    "Politica de proteccion de denunciantes implementada",
                ],
                assessment_criteria=[
                    "El presupuesto de cumplimiento es adecuado para el tamano de la organizacion",
                    "Se realizan capacitaciones programadas con evaluacion de asimilacion",
                    "El canal de denuncias tiene disponibilidad 24/7",
                    "La documentacion de cumplimiento esta controlada y accesible",
                    "Los indicadores de cumplimiento se reportan a la gerencia",
                ],
                maturity_levels={
                    1: "Recursos insuficientes, sin capacitacion formal",
                    2: "Recursos basicos, capacitacion esporadica",
                    3: "Recursos adecuados, programa de capacitacion anual",
                    4: "Recursos optimizados, capacitacion continua con evaluacion",
                    5: "Recursos estrategicos, cultura de cumplimiento auto-sustentada",
                },
            ),
            FrameworkComponent(
                name="Evaluacion del Desempeno",
                description="Monitoreo, medicion, analisis y evaluacion del desempeno del sistema de gestion de cumplimiento.",
                principles=[
                    "Determinar que necesita ser monitoreado y medido",
                    "Realizar monitoreo y medicion del desempeno",
                    "Analizar y evaluar los resultados del monitoreo",
                ],
                requirements=[
                    "Indicadores clave de cumplimiento (KCI) definidos",
                    "Monitoreo continuo de indicadores de cumplimiento",
                    "Revisiones internas del SGCOM programadas",
                    "Auditorias de cumplimiento basadas en riesgos",
                    "Analisis de tendencias y patrones de incumplimiento",
                    "Revision del desempeno de terceros en cumplimiento",
                ],
                assessment_criteria=[
                    "Los KCI estan definidos, medidos y reportados",
                    "Se realizan revisiones internas al menos anualmente",
                    "Las auditorias cubren areas de alto riesgo",
                    "Se analizan tendencias de incumplimiento y se toman acciones",
                ],
                maturity_levels={
                    1: "Sin monitoreo formal del desempeno de cumplimiento",
                    2: "Monitoreo basico con indicadores simples",
                    3: "Monitoreo sistematico con KCI y revisiones internas",
                    4: "Monitoreo continuo con analisis predictivo",
                    5: "Monitoreo integrado con decisiones estrategicas en tiempo real",
                },
            ),
            FrameworkComponent(
                name="Mejora Continua",
                description="Procesos de retroalimentacion, no conformidades, acciones correctivas y mejora continua del SGCOM.",
                principles=[
                    "Identificar y gestionar no conformidades",
                    "Implementar acciones correctivas",
                    "Realizar mejoras continuas en el SGCOM",
                ],
                requirements=[
                    "Proceso documentado para gestionar no conformidades",
                    "Analisis de causa raiz para no conformidades significativas",
                    "Acciones correctivas con seguimiento de efectividad",
                    "Lecciones aprendidas incorporadas en el sistema",
                    "Retroalimentacion de partes interesadas gestionada",
                    "Revision continua de politicas y procedimientos",
                ],
                assessment_criteria=[
                    "Las no conformidades se registran y analizan sistematicamente",
                    "Las acciones correctivas tienen seguimiento de efectividad",
                    "Se incorporan lecciones aprendidas en procesos y politicas",
                    "Existe un proceso formal de mejora continua documentado",
                ],
                maturity_levels={
                    1: "Sin proceso formal de mejora continua",
                    2: "Gestion reactiva de no conformidades",
                    3: "Proceso formal con analisis de causa raiz y acciones correctivas",
                    4: "Mejora continua con indicadores y revision de efectividad",
                    5: "Cultura de mejora continua integrada en la organizacion",
                },
            ),
        ]
        total_principles = sum(len(c.principles) for c in components)
        total_requirements = sum(len(c.requirements) for c in components)
        return ComplianceFramework(
            framework_id="iso_37301",
            name="ISO 37301 - Sistema de Gestion de Cumplimiento (CMS)",
            description="Estandar internacional para sistemas de gestion de cumplimiento que proporciona un marco para establecer, implementar, mantener y mejorar un SGCOM efectivo.",
            version="2021",
            scope="Toda la organizacion y sus operaciones",
            regulatory_references=[
                "ISO 37301:2021",
                "ISO 37001:2016",
                "ISO 37002:2021",
                "Ley 27401 de Responsabilidad Penal Empresaria",
                "Guia ISO 37008",
            ],
            components=components,
            total_principles=total_principles,
            total_requirements=total_requirements,
        )

    # =========================================================================
    # FRAMEWORK 3: ISO 37001 - ANTI-BRIBERY MANAGEMENT SYSTEM
    # =========================================================================
    def _build_iso_37001_framework(self) -> ComplianceFramework:
        components = [
            FrameworkComponent(
                name="Contexto y Liderazgo",
                description="Comprension del contexto organizacional y compromiso de la alta direccion con la prevencion del soborno.",
                principles=[
                    "Comprender el contexto externo e interno relevante para el soborno",
                    "Establecer politica anti-soborno aprobada por la alta direccion",
                    "Asignar roles y responsabilidades para el sistema",
                    "Comunicar la importancia de prevenir el soborno",
                ],
                requirements=[
                    "Politica anti-soborno documentada y comunicada",
                    "Oficial de cumplimiento anti-soborno designado",
                    "Recursos adecuados para el sistema anti-soborno",
                    "Revision de la alta direccion sobre el sistema",
                    "Evaluacion de riesgos de soborno en la organizacion",
                    "Procedimientos para interactuar con funcionarios publicos",
                ],
                assessment_criteria=[
                    "La politica anti-soborno es conocida por todo el personal",
                    "El oficial de cumplimiento tiene autoridad y recursos suficientes",
                    "Se realizan revisiones de la alta direccion al menos anualmente",
                    "Los riesgos de soborno estan identificados y evaluados",
                ],
                maturity_levels={
                    1: "Sin politica anti-soborno formal",
                    2: "Politica basica sin implementacion completa",
                    3: "Politica implementada con oficial designado y evaluacion de riesgos",
                    4: "Sistema anti-soborno medido con indicadores y revision continua",
                    5: "Cultura anti-soborno integrada en la estrategia y operaciones",
                },
            ),
            FrameworkComponent(
                name="Gestion de Riesgos de Soborno",
                description="Evaluacion y tratamiento de riesgos de soborno en operaciones, sectores geograficos y relaciones comerciales.",
                principles=[
                    "Evaluar periocamente los riesgos de soborno",
                    "Aplicar controles proporcionales al riesgo",
                ],
                requirements=[
                    "Evaluacion de riesgos de soborno por area, proceso y geografia",
                    "Due diligence en terceros con riesgo de soborno",
                    "Controles diferenciados segun nivel de riesgo",
                    "Revision periocamente de la evaluacion de riesgos",
                    "Evaluacion de riesgos en adquisiciones y fusiones",
                    "Monitoreo continuo de factores de riesgo de soborno",
                ],
                assessment_criteria=[
                    "La evaluacion de riesgos cubre todas las areas de negocio",
                    "Los controles estan proporcionales al nivel de riesgo identificado",
                    "Se evaluan riesgos de soborno en operaciones internacionales",
                    "La evaluacion se actualiza ante cambios significativos",
                ],
                maturity_levels={
                    1: "Sin evaluacion formal de riesgos de soborno",
                    2: "Evaluacion basica sin diferenciacion por riesgo",
                    3: "Evaluacion sistematica con controles diferenciados",
                    4: "Evaluacion continua con monitoreo de factores de riesgo",
                    5: "Evaluacion predictiva integrada con analisis de negocio",
                },
            ),
            FrameworkComponent(
                name="Controles y Debida Diligencia",
                description="Controles operativos y procesos de debida diligencia para prevenir y detectar soborno en relaciones comerciales.",
                principles=[
                    "Aplicar debida diligencia a personas asociadas con la organizacion",
                    "Implementar controles financieros para prevenir el soborno",
                    "Aplicar controles no financieros",
                    "Gestionar donaciones, patrocinios y contribuciones beneficas",
                ],
                requirements=[
                    "Debida diligencia en clientes de alto riesgo",
                    "Debida diligencia en proveedores y contratistas",
                    "Debida diligencia en agentes e intermediarios",
                    "Debida diligencia en donaciones y patrocinios",
                    "Controles de pagos y apropiaciones financieras",
                    "Restricciones y controles sobre regalos y hospitalidades",
                    "Prohibicion de pagos de facilitacion",
                    "Controles sobre interacciones con funcionarios publicos",
                    "Registro de actividades y transacciones",
                    "Claramente definidos los limites de autorizacion",
                ],
                assessment_criteria=[
                    "La debida diligencia se aplica a todos los terceros de riesgo",
                    "Los controles financieros incluyen verificacion de pagos",
                    "Los limites de autorizacion estan documentados y respetados",
                    "Se mantienen registros de todas las actividades relevantes",
                    "Los pagos a funcionarios publicos tienen controles especiales",
                ],
                maturity_levels={
                    1: "Sin controles formales anti-soborno",
                    2: "Controles basicos en areas criticas",
                    3: "Controles completos con debida diligencia documentada",
                    4: "Controles automatizados con monitoreo continuo",
                    5: "Controles optimizados con analisis predictivo y deteccion avanzada",
                },
            ),
            FrameworkComponent(
                name="Monitoreo, Reportes y Mejora",
                description="Evaluacion continua, reporte de sospechas y mejora del sistema anti-soborno.",
                principles=[
                    "Evaluar periocamente la efectividad de las medidas anti-soborno",
                    "Investigar y reportar sospechas de soborno",
                    "Implementar mejoras continuas en el sistema",
                ],
                requirements=[
                    "Monitoreo continuo de actividades de riesgo",
                    "Auditorias internas del sistema anti-soborno",
                    "Canal de reporte de sospechas de soborno",
                    "Investigacion de sospechas documentada",
                    "Reporte a autoridades cuando sea obligatorio",
                    "Acciones correctivas y preventivas",
                    "Actualizacion de la evaluacion de riesgos",
                    "Revision por la alta direccion",
                ],
                assessment_criteria=[
                    "El monitoreo detecta actividades sospechosas",
                    "Las auditorias internas evaluan la efectividad de los controles",
                    "El canal de reporte esta operativo y protege al denunciante",
                    "Las investigaciones son oportunas y documentadas",
                    "La alta direccion revisa el sistema periodicamente",
                ],
                maturity_levels={
                    1: "Sin monitoreo ni reporte formal",
                    2: "Monitoreo basico con canal de reporte simple",
                    3: "Monitoreo sistematico con auditorias y canal operativo",
                    4: "Monitoreo continuo con analisis de datos y reportes automaticos",
                    5: "Monitoreo predictivo con inteligencia artificial y analisis avanzado",
                },
            ),
        ]
        total_principles = sum(len(c.principles) for c in components)
        total_requirements = sum(len(c.requirements) for c in components)
        return ComplianceFramework(
            framework_id="iso_37001",
            name="ISO 37001 - Sistema de Gestion Anti-Soborno",
            description="Estandar internacional que especifica los requisitos y proporciona orientacion para establecer, implementar, mantener y mejorar un sistema de gestion anti-soborno.",
            version="2016",
            scope="Operaciones con riesgo de soborno de la organizacion",
            regulatory_references=[
                "ISO 37001:2016",
                "ISO 37301:2021",
                "Ley 27401 de Responsabilidad Penal Empresaria",
                "FCPA (Foreign Corrupt Practices Act)",
                "UK Bribery Act 2010",
            ],
            components=components,
            total_principles=total_principles,
            total_requirements=total_requirements,
        )

    # =========================================================================
    # FRAMEWORK 4: LEY 27401 - RESPONSABILIDAD PENAL EMPRESARIA
    # =========================================================================
    def _build_ley_27401_framework(self) -> ComplianceFramework:
        components = [
            FrameworkComponent(
                name="Modelo de Gestion y Cumplimiento",
                description="Requisitos del programa de integridad segun la Ley 27401 para eximir de responsabilidad penal a la empresa.",
                principles=[
                    "Identificacion de riesgos penales de la actividad",
                    "Programa de integridad efectivo y adaptado",
                    "Supervision independiente del programa",
                    "Canal de denuncias y reporte adecuado",
                ],
                requirements=[
                    "Politicas y procedimientos de integridad",
                    "Programa de gestion y prevencion de riesgos penales",
                    "Supervision y auditoria independiente",
                    "Canal de denuncias y alertas",
                    "Mecanismos de respuesta ante irregularidades",
                    "Mapa de riesgos penales actualizado",
                    "Debida diligencia en terceros",
                    "Procedimientos para casos de investigacion penal",
                    "Evaluacion continua del programa",
                    "Adecuacion a las caracteristicas de la organizacion",
                ],
                assessment_criteria=[
                    "Existe un programa de integridad documentado y aprobado",
                    "El programa es proporcional a los riesgos de la empresa",
                    "Hay supervision independiente del programa",
                    "El canal de denuncias esta operativo y es conocido",
                    "Se realizan evaluaciones periodicas del programa",
                    "El programa considera el tamano y complejidad de la empresa",
                ],
                maturity_levels={
                    1: "Sin programa de integridad formal",
                    2: "Programa basico sin evaluar su efectividad",
                    3: "Programa documentado con evaluacion periodica",
                    4: "Programa efectivo medido con indicadores y mejorado continuamente",
                    5: "Programa integrado en la cultura y gestion de la empresa",
                },
            ),
            FrameworkComponent(
                name="Identificacion de Riesgos Penales",
                description="Proceso de identificacion, evaluacion y tratamiento de riesgos penales especificos de la actividad empresarial.",
                principles=[
                    "Identificar los riesgos penales especificos de la actividad",
                    "Evaluar la probabilidad e impacto de cada riesgo",
                    "Establecer controles proporcionales al riesgo",
                ],
                requirements=[
                    "Mapa de riesgos penales actualizado",
                    "Evaluacion de riesgos por tipo de delito (corrupcion, lavado, fraude)",
                    "Analisis de riesgos por area de negocio",
                    "Evaluacion de riesgos geograficos",
                    "Consideracion de riesgos en la cadena de valor",
                    "Actualizacion ante cambios en la operacion o el entorno",
                ],
                assessment_criteria=[
                    "El mapa de riesgos penales esta documentado y es revisado anualmente",
                    "Se consideran todos los tipos de delitos relevantes para la actividad",
                    "Los riesgos estan priorizados y clasificados",
                    "El mapa se actualiza ante cambios significativos",
                ],
                maturity_levels={
                    1: "Sin identificacion formal de riesgos penales",
                    2: "Identificacion basica sin clasificacion por riesgo",
                    3: "Identificacion sistematica con mapa documentado",
                    4: "Identificacion continua con monitoreo de cambios",
                    5: "Identificacion predictiva integrada con la gestion de riesgos",
                },
            ),
            FrameworkComponent(
                name="Canal de Denuncias y Respuesta",
                description="Mecanismos para recibir, investigar y responder a denuncias de irregularidades penales.",
                principles=[
                    "Disponer de canales accesibles y seguros para reportar",
                    "Proteger a los denunciantes de represalias",
                    "Investigar adecuadamente las denuncias",
                    "Responder oportunamente a las irregularidades",
                ],
                requirements=[
                    "Canal de denuncias multiple (telefono, email, web, presencial)",
                    "Politica de confidencialidad para denunciantes",
                    "Prohibicion de represalias contra denunciantes",
                    "Procedimiento de investigacion documentado",
                    "Registro y seguimiento de denuncias",
                    "Reporte a autoridades cuando sea obligatorio",
                    "Comunicacion de resultados al denunciante",
                    "Medidas correctivas derivadas de las investigaciones",
                ],
                assessment_criteria=[
                    "El canal de denuncias esta operativo 24/7",
                    "La politica de proteccion de denunciantes es conocida",
                    "Las denuncias se investigan en plazos definidos",
                    "Se reportan a las autoridades cuando corresponde",
                    "Las medidas correctivas se implementan y monitorean",
                ],
                maturity_levels={
                    1: "Sin canal de denuncias formal",
                    2: "Canal basico sin proceso de investigacion formal",
                    "3": "Canal operativo con proceso de investigacion documentado",
                    4: "Canal con monitoreo continuo y metricas de efectividad",
                    5: "Canal integrado con analisis de tendencias y mejora continua",
                },
            ),
            FrameworkComponent(
                name="Supervision y Auditoria",
                description="Mecanismos de supervision independiente y auditoria del programa de integridad.",
                principles=[
                    "Establecer supervision independiente del programa",
                    "Realizar auditorias periodicas del programa",
                    "Asegurar la independencia del auditor",
                ],
                requirements=[
                    "Nombramiento de supervisor independiente del programa",
                    "Funciones y atribuciones del supervisor documentadas",
                    "Auditoria interna del programa de integridad",
                    "Evaluacion de la efectividad de los controles",
                    "Reporte de hallazgos a la direccion y al Directorio",
                    "Seguimiento de recomendaciones de auditoria",
                ],
                assessment_criteria=[
                    "El supervisor tiene independencia funcional y reporte directo",
                    "Se realizan auditorias segun un plan basado en riesgos",
                    "Los hallazgos se reportan a niveles adecuados de direccion",
                    "Las recomendaciones se implementan en plazos definidos",
                ],
                maturity_levels={
                    1: "Sin supervision formal del programa",
                    2: "Supervision basica sin independencia formal",
                    3: "Supervision independiente con auditoria periodica",
                    4: "Supervision continua con metricas y reportes automaticos",
                    5: "Supervision integrada con analisis predictivo y benchmarking",
                },
            ),
        ]
        total_principles = sum(len(c.principles) for c in components)
        total_requirements = sum(len(c.requirements) for c in components)
        return ComplianceFramework(
            framework_id="ley_27401",
            name="Ley 27401 - Responsabilidad Penal Empresaria",
            description="Marco normativo argentino que establece las condiciones para eximir de responsabilidad penal a las personas juridicas mediante un programa de integridad efectivo.",
            version="2018 (Ley 27401)",
            scope="Toda la organizacion - requisitos legales obligatorios",
            regulatory_references=[
                "Ley 27401 de Responsabilidad Penal Empresaria",
                "Ley 27.372 de Derechos y Garantias de las Personas Detenidas",
                "Codigo Penal (arts. 82-90 bis)",
                "Directrices del Ministerio Publico Fiscal",
            ],
            components=components,
            total_principles=total_principles,
            total_requirements=total_requirements,
        )

    # =========================================================================
    # FRAMEWORK 5: THREE LINES MODEL
    # =========================================================================
    def _build_three_lines_framework(self) -> ComplianceFramework:
        components = [
            FrameworkComponent(
                name="Primera Linea - Gestion del Negocio",
                description="Propietarios y gestores de riesgo que poseen, gestionan y asumen el riesgo en las operaciones diarias del negocio.",
                principles=[
                    "Responsabilidad primaria de gestionar el riesgo en las propias operaciones",
                    "Implementacion de controles dentro de los procesos de negocio",
                    "Cumplimiento de politicas y procedimientos establecidos",
                    "Reporte de riesgos y controles a la segunda linea",
                ],
                requirements=[
                    "Gestores de negocio designados como propietarios del riesgo",
                    "Controles operativos implementados en procesos criticos",
                    "Seguimiento diario de riesgos dentro de las operaciones",
                    "Reporte periodico de riesgos a la segunda linea",
                    "Participacion en evaluaciones de riesgos",
                    "Implementacion de planes de mitigacion asignados",
                    "Colaboracion con auditoria interna y externa",
                ],
                assessment_criteria=[
                    "Cada area de negocio tiene propietarios de riesgo asignados",
                    "Los controles operativos se ejecutan y documentan",
                    "Los gestores de negocio participan activamente en la gestion de riesgos",
                    "Los reportes de riesgo se realizan segun la frecuencia definida",
                ],
                maturity_levels={
                    1: "Sin asignacion formal de responsabilidad de riesgo",
                    2: "Asignacion basica sin seguimiento formal",
                    3: "Responsabilidades documentadas con reportes periodicos",
                    4: "Gestion activa con indicadores y revision continua",
                    5: "Gestion integrada en la estrategia y cultura del negocio",
                },
            ),
            FrameworkComponent(
                name="Segunda Linea - Funciones de Cumplimiento y Riesgo",
                description="Funciones especializadas que establecen politicas, herramientas y supervisan la primera linea en la gestion de riesgos.",
                principles=[
                    "Establecer politicas y marcos de gestion de riesgos",
                    "Supervisar y asesorar a la primera linea",
                    "Proporcionar herramientas y metodologias de gestion de riesgos",
                    "Monitoreo especializado de areas de alto riesgo",
                ],
                requirements=[
                    "Departamento de Cumplimiento con autoridad y recursos adecuados",
                    "Politicas de gestion de riesgos establecidas y comunicadas",
                    "Metodologias de evaluacion de riesgos estandarizadas",
                    "Monitoreo especializado de areas criticas (AML, anticorrupcion)",
                    "Asesoramiento a la primera linea en gestion de riesgos",
                    "Capacitacion en gestion de riesgos para la primera linea",
                    "Reporte de tendencias de riesgo a la alta direccion",
                    "Actualizacion de politicas y herramientas de gestion de riesgos",
                ],
                assessment_criteria=[
                    "Las funciones de segunda linea tienen independencia organizacional",
                    "Las politicas de riesgo son revisadas y actualizadas",
                    "El monitoreo especializado cubre todas las areas de alto riesgo",
                    "Se brinda asesoramiento oportuno a la primera linea",
                    "Los reportes de riesgo llegan a niveles adecuados de direccion",
                ],
                maturity_levels={
                    1: "Sin funciones especializadas de segunda linea",
                    2: "Funciones basicas sin cubrimiento completo",
                    3: "Funciones establecidas con cubrimiento adecuado",
                    4: "Funciones optimizadas con monitoreo continuo y especializado",
                    5: "Funciones integradas con analisis predictivo y asesoramiento estrategico",
                },
            ),
            FrameworkComponent(
                name="Tercera Linea - Auditoria Interna",
                description="Aseguramiento independiente sobre la efectividad de la gestion de riesgos y controles de la organizacion.",
                principles=[
                    "Provid assurance independent on governance, risk management, and controls",
                    "Evaluar la efectividad de las primera y segunda lineas",
                    "Reportar hallazgos al Directorio o comite de auditoria",
                ],
                requirements=[
                    "Funcion de auditoria interna con independencia estructural y funcional",
                    "Plan anual de auditoria basado en riesgos de la organizacion",
                    "Cobertura de areas de alto riesgo en el plan de auditoria",
                    "Evaluacion de la efectividad de los controles de cumplimiento",
                    "Reporte de hallazgos y recomendaciones a niveles adecuados",
                    "Seguimiento de la implementacion de recomendaciones",
                    "Evaluacion de la gestion de riesgos de la organizacion",
                    "Coordinacion con auditores externos y regulatorios",
                ],
                assessment_criteria=[
                    "La funcion de auditoria interna tiene independencia del gerenciamiento",
                    "El plan de auditoria es aprobado por el comite de auditoria",
                    "Los hallazgos se reportan oportunamente al Directorio",
                    "Las recomendaciones se implementan en plazos definidos",
                    "La auditoria evalua la efectividad del programa de cumplimiento",
                ],
                maturity_levels={
                    1: "Sin funcion formal de auditoria interna",
                    2: "Auditoria basica sin independencia completa",
                    3: "Auditoria independiente con plan basado en riesgos",
                    4: "Auditoria continua con analisis de tendencias y reporting automatizado",
                    5: "Auditoria integrada con analisis predictivo y aseguramiento continuo",
                },
            ),
            FrameworkComponent(
                name="Gobernanza del Modelo de Tres Lineas",
                description="Estructura de gobernanza que coordina las tres lineas y asegura su efectividad.",
                principles=[
                    "Establecer claridad en los roles y responsabilidades de cada linea",
                    "Asegurar la comunicacion y coordinacion entre las lineas",
                    "Gobernanza efectiva supervisada por el Directorio",
                ],
                requirements=[
                    "Mapa de responsabilidades de las tres lineas documentado",
                    "Comite de riesgos o equivalente con participacion de las tres lineas",
                    "Comunicacion regular entre las lineas sobre riesgos y controles",
                    "Reporte consolidado de riesgos para el Directorio",
                    "Revision y actualizacion periodica del modelo",
                    "Evaluacion de la efectividad del modelo de tres lineas",
                ],
                assessment_criteria=[
                    "Las responsabilidades de cada linea estan claramente definidas",
                    "Existe un foro formal de coordinacion entre las lineas",
                    "El Directorio recibe reportes consolidados de riesgos",
                    "El modelo se revisa y actualiza periodicamente",
                ],
                maturity_levels={
                    1: "Sin modelo formal de tres lineas",
                    2: "Modelo basico sin coordinacion formal",
                    3: "Modelo documentado con foro de coordinacion",
                    4: "Modelo optimizado con reportes automatizados y revision continua",
                    5: "Modelo integrado en la estrategia con gobierno efectivo",
                },
            ),
        ]
        total_principles = sum(len(c.principles) for c in components)
        total_requirements = sum(len(c.requirements) for c in components)
        return ComplianceFramework(
            framework_id="three_lines",
            name="Modelo de Tres Lineas (IIA)",
            description="Modelo de gobernanza del Instituto de Auditores Internos (IIA) que define roles y responsabilidades en la gestion de riesgos y controles.",
            version="2020 (Update of the Three Lines Model)",
            scope="Toda la estructura de gobernanza de la organizacion",
            regulatory_references=[
                "IIA Global Internal Audit Standards",
                "ISO 31000 - Gestion de Riesgos",
                "COSO ERM",
                "Ley 27401 (para el programa de integridad)",
            ],
            components=components,
            total_principles=total_principles,
            total_requirements=total_requirements,
        )

    # =========================================================================
    # FRAMEWORK 6: ERM - ENTERPRISE RISK MANAGEMENT
    # =========================================================================
    def _build_erm_framework(self) -> ComplianceFramework:
        components = [
            FrameworkComponent(
                name="Gobernanza y Cultura de Riesgo",
                description="Estructura de gobernanza, asignacion de responsabilidades y cultura de gestion de riesgos en toda la organizacion.",
                principles=[
                    "Establecer una estructura de gobernanza de riesgos clara",
                    "Definir roles y responsabilidades en la gestion de riesgos",
                    "Promover una cultura organizacional que valora la gestion de riesgos",
                    "Asegurar la competencia en gestion de riesgos",
                ],
                requirements=[
                    "Politica de gestion de riesgos aprobada por el Directorio",
                    "Estructura de gobernanza de riesgos definida (comite, responsable, etc.)",
                    "Roles y responsabilidades en gestion de riesgos documentados",
                    "Programa de capacitacion en gestion de riesgos",
                    "Integracion de la gestion de riesgos en la planificacion estrategica",
                    "Evaluacion de la cultura de riesgo",
                    "Compromiso de la alta direccion con la gestion de riesgos",
                ],
                assessment_criteria=[
                    "La politica de gestion de riesgos esta aprobada y comunicada",
                    "El comite de riesgos funciona con regularidad",
                    "Los roles de gestion de riesgos estan asignados y documentados",
                    "Se realizan capacitaciones en gestion de riesgos",
                    "La gestion de riesgos esta integrada en la planificacion estrategica",
                ],
                maturity_levels={
                    1: "Sin gobernanza formal de riesgos",
                    2: "Gobernanza basica sin integracion estrategica",
                    3: "Gobernanza documentada con capacitacion y asignacion de roles",
                    4: "Gobernanza efectiva con cultura de riesgo medida",
                    5: "Gobernanza integrada con cultura de riesgo como ventaja competitiva",
                },
            ),
            FrameworkComponent(
                name="Estrategia y Establecimiento del Apetito de Riesgo",
                description="Definicion del apetito y tolerancia al riesgo alineados con la estrategia de la organizacion.",
                principles=[
                    "Considerar la gestion de riesgos en la formulacion de la estrategia",
                    "Definir el apetito y tolerancia al riesgo de la organizacion",
                    "Evaluar alternativas estrategicas considerando riesgos",
                ],
                requirements=[
                    "Declaracion de apetito de riesgo aprobada por el Directorio",
                    "Tolerancias al riesgo definidas por categoria yarea",
                    "Evaluacion de riesgos en la formulacion estrategica",
                    "Analisis de impacto en el valor de la organizacion",
                    "Revision de la estrategia ante cambios significativos de riesgo",
                    "Integracion del apetito de riesgo en la toma de decisiones",
                ],
                assessment_criteria=[
                    "Existe una declaracion de apetito de riesgo actualizada",
                    "Las tolerancias al riesgo son medibles y monitoreadas",
                    "Los riesgos se consideran en la planificacion estrategica",
                    "El Directorio aprueba y revisa el apetito de riesgo",
                ],
                maturity_levels={
                    1: "Sin declaracion formal de apetito de riesgo",
                    2: "Declaracion basica sin integracion estrategica",
                    3: "Apetito de riesgo definido con tolerancias por categoria",
                    4: "Apetito de riesgo integrado en la toma de decisiones estrategicas",
                    5: "Gestion de riesgo estrategico como diferenciador competitivo",
                },
            ),
            FrameworkComponent(
                name="Identificacion, Analisis y Valoracion de Riesgos",
                description="Procesos sistematicos para identificar, analizar y valorar los riesgos que afectan el logro de los objetivos.",
                principles=[
                    "Identificar los riesgos que afectan a la organizacion",
                    "Analizar la causa raiz, el impacto y la probabilidad de los riesgos",
                    "Valorar y priorizar los riesgos para decidir respuestas",
                ],
                requirements=[
                    "Metodologia de identificacion de riesgos documentada",
                    "Inventario de riesgos principal actualizado",
                    "Evaluacion de probabilidad e impacto para cada riesgo",
                    "Analisis de causa raiz para riesgos significativos",
                    "Valoracion cualitativa y cuantitativa de riesgos",
                    "Matriz de riesgos actualizada",
                    "Identificacion de riesgos emergentes y de negocio",
                    "Evaluacion de interdependencias entre riesgos",
                ],
                assessment_criteria=[
                    "La metodologia de identificacion es sistematica y documentada",
                    "El inventario de riesgos se actualiza al menos anualmente",
                    "Los riesgos estan cuantificados y priorizados",
                    "Se analizan las causas raices de los riesgos criticos",
                    "Se identifican riesgos emergentes y oportunidades",
                ],
                maturity_levels={
                    1: "Sin proceso formal de identificacion de riesgos",
                    2: "Identificacion basica sin analisis de causa raiz",
                    3: "Proceso sistematico con analisis de causa raiz y priorizacion",
                    4: "Proceso continuo con analisis cuantitativo y monitoreo",
                    5: "Proceso predictivo con analisis de escenarios y simulaciones",
                },
            ),
            FrameworkComponent(
                name="Respuesta al Riesgo y Valoracion del Impacto",
                description="Seleccion e implementacion de respuestas apropiadas al riesgo, monitoreo de la efectividad y revision del perfil de riesgo.",
                principles=[
                    "Evaluar alternativas de respuesta al riesgo",
                    "Seleccionar y evaluar las respuestas al riesgo",
                    "Evaluar el impacto acumulado del riesgo",
                    "Priorizar los riesgos para la revision por la alta direccion",
                ],
                requirements=[
                    "Estrategias de respuesta documentadas (aceptar, mitigar, transferir, evitar)",
                    "Planes de mitigacion con responsables y plazos",
                    "Transferencia de riesgos mediante seguros o contratos",
                    "Revision periodica de la efectividad de las respuestas",
                    "Consolidacion del perfil de riesgo de la organizacion",
                    "Evaluacion del impacto residual de los riesgos",
                    "Reporte del perfil de riesgo a la alta direccion",
                    "Revision del perfil ante cambios significativos",
                ],
                assessment_criteria=[
                    "Cada riesgo de alto nivel tiene una estrategia de respuesta definida",
                    "Los planes de mitigacion se implementan en los plazos establecidos",
                    "Se evalua la efectividad de las respuestas implementadas",
                    "El perfil de riesgo consolidado se reporta al Directorio",
                    "Se evalua el impacto residual de los riesgos",
                ],
                maturity_levels={
                    1: "Sin estrategias formales de respuesta al riesgo",
                    2: "Respuestas basicas sin seguimiento formal",
                    3: "Estrategias documentadas con planes de mitigacion y seguimiento",
                    4: "Respuestas optimizadas con evaluacion continua de efectividad",
                    5: "Respuestas integradas en la estrategia con monitoreo en tiempo real",
                },
            ),
            FrameworkComponent(
                name="Revision, Monitoreo y Aprendizaje",
                description="Monitoreo continuo de riesgos, revision de la efectividad del ERM y aprendizaje de la experiencia.",
                principles=[
                    "Monitorear continuamente los riesgos y la efectividad de las respuestas",
                    "Evaluar la efectividad del ERM y hacer mejoras",
                    "Aprender de la experiencia y comunicar los resultados",
                ],
                requirements=[
                    "Indicadores clave de riesgo (KRI) definidos y monitoreados",
                    "Monitoreo continuo de riesgos criticos",
                    "Revision periodica del ERM por la alta direccion",
                    "Evaluacion de la efectividad del proceso ERM",
                    "Aprendizaje de incidentes y near-misses",
                    "Mejora continua del proceso ERM",
                    "Benchmarking externo de practicas de gestion de riesgos",
                    "Revision del perfil de riesgo ante cambios en el entorno",
                ],
                assessment_criteria=[
                    "Los KRI estan definidos, medidos y monitoreados",
                    "El ERM se revisa por la alta direccion al menos trimestralmente",
                    "Se incorporan lecciones aprendidas de incidentes",
                    "Se realizan mejoras continuas en el proceso ERM",
                ],
                maturity_levels={
                    1: "Sin monitoreo formal de riesgos",
                    2: "Monitoreo basico sin revision periodica",
                    3: "Monitoreo sistematico con KRI y revision periodica",
                    4: "Monitoreo continuo con analisis de tendencias y mejoras",
                    5: "Monitoreo predictivo integrado con decisiones estrategicas",
                },
            ),
        ]
        total_principles = sum(len(c.principles) for c in components)
        total_requirements = sum(len(c.requirements) for c in components)
        return ComplianceFramework(
            framework_id="erm",
            name="ERM - Enterprise Risk Management (COSO)",
            description="Marco para la gestion integral de riesgos empresariales que permite a la organizacion gestionar el riesgo en el contexto de la estrategia y las operaciones.",
            version="2017 (COSO ERM)",
            scope="Toda la organizacion - riesgos estrategicos, operativos, financieros y de cumplimiento",
            regulatory_references=[
                "COSO ERM Framework 2017",
                "ISO 31000:2018",
                "Basilea III (para entidades financieras)",
                "Sarbanes-Oxley Act",
                "Ley 26.522 de Riesgos de lavado",
            ],
            components=components,
            total_principles=total_principles,
            total_requirements=total_requirements,
        )

    # =========================================================================
    # FRAMEWORK 7: COMPLIANCE MATURITY MODEL
    # =========================================================================
    def _build_maturity_model(self) -> ComplianceFramework:
        components = [
            FrameworkComponent(
                name="Nivel 1 - Inicial",
                description="Procesos de cumplimiento reactivos e informales. No existen politicas documentadas ni un programa estructurado.",
                principles=[
                    "Reaccion ante problemas de cumplimiento cuando surgen",
                    "Sin politicas ni procedimientos formales de cumplimiento",
                    "Cumplimiento basado en el criterio individual",
                    "Sin medicion ni seguimiento del desempeno de cumplimiento",
                ],
                requirements=[
                    "Reconocimiento de la necesidad de un programa de cumplimiento",
                    "Asignacion basica de responsabilidades de cumplimiento",
                    "Identificacion de riesgos de cumplimiento basicos",
                    "Primeras politicas documentadas de areas criticas",
                    "Canal de denuncias basico (si existe)",
                ],
                assessment_criteria=[
                    "No existen politicas de cumplimiento documentadas",
                    "No hay un responsable formal de cumplimiento",
                    "No existe evaluacion de riesgos de cumplimiento",
                    "El cumplimiento es reactivo ante incidentes",
                    "No hay capacitacion formal en cumplimiento",
                ],
                maturity_levels={1: "Nivel Inicial - Reactivo"},
            ),
            FrameworkComponent(
                name="Nivel 2 - Repetible",
                description="Procesos de cumplimiento basicos establecidos pero no documentados completamente. Politicas ad-hoc sin consistencia.",
                principles=[
                    "Establecimiento de politicas basicas de cumplimiento",
                    "Designacion de un responsable de cumplimiento",
                    "Evaluacion basica de riesgos de cumplimiento",
                    "Canal de denuncias disponible",
                ],
                requirements=[
                    "Politicas de cumplimiento documentadas para areas criticas",
                    "Responsable de cumplimiento designado con autoridad basica",
                    "Evaluacion de riesgos de cumplimiento realizada",
                    "Canal de denuncias operativo y comunicado",
                    "Capacitacion basica en cumplimiento para areas criticas",
                    "Procedimientos basicos para gestionar incumplimientos",
                ],
                assessment_criteria=[
                    "Existen politicas de cumplimiento documentadas",
                    "Hay un responsable designado de cumplimiento",
                    "Se realizo una evaluacion de riesgos basica",
                    "El canal de denuncias esta disponible",
                    "Se realizan capacitaciones basicas en cumplimiento",
                    "Los incumplimientos se gestionan de manera basica",
                ],
                maturity_levels={2: "Nivel Repetible - Reactivo estructurado"},
            ),
            FrameworkComponent(
                name="Nivel 3 - Definido",
                description="Politicas y procedimientos de cumplimiento documentados, comunicados y con capacitacion regular. Procesos estandarizados en toda la organizacion.",
                principles=[
                    "Politicas de cumplimiento documentadas y comunicadas a toda la organizacion",
                    "Programa de cumplimiento con recursos adecuados",
                    "Evaluacion de riesgos sistematica y documentada",
                    "Monitoreo periodico de controles de cumplimiento",
                    "Capacitacion regular y obligatoria en cumplimiento",
                ],
                requirements=[
                    "Politicas de cumplimiento completas para todas las areas criticas",
                    "Programa de cumplimiento documentado con presupuesto asignado",
                    "Evaluacion de riesgos anual con metodologia definida",
                    "Mapa de riesgos de cumplimiento actualizado",
                    "Auditorias internas de cumplimiento programadas",
                    "Canal de denuncias con proceso de investigacion documentado",
                    "Capacitacion anual obligatoria en cumplimiento",
                    "Metricas basicas de cumplimiento definidas y medidas",
                    "Proceso de debida diligencia en terceros de riesgo",
                    "Declaraciones periodicas de conflictos de interes",
                ],
                assessment_criteria=[
                    "Las politicas cubren todas las areas criticas de cumplimiento",
                    "El programa de cumplimiento tiene presupuesto formal",
                    "La evaluacion de riesgos se realiza anualmente",
                    "Se realizan auditorias internas de cumplimiento",
                    "La capacitacion es obligatoria y se mide la asistencia",
                    "Los indicadores de cumplimiento se reportan a la gerencia",
                    "La debida diligencia se aplica a todos los terceros de riesgo",
                ],
                maturity_levels={3: "Nivel Definido - Estandarizado"},
            ),
            FrameworkComponent(
                name="Nivel 4 - Gestionado",
                description="Programa de cumplimiento medido con indicadores, monitoreo continuo y mejoras continuas. Integracion con la gestion de riesgos.",
                principles=[
                    "Monitoreo continuo de indicadores clave de cumplimiento (KCI)",
                    "Medicion del desempeno del programa de cumplimiento",
                    "Integracion del cumplimiento en la gestion de riesgos empresariales",
                    "Mejora continua basada en datos y analisis",
                    "Comunicacion efectiva sobre cumplimiento a stakeholders",
                ],
                requirements=[
                    "Indicadores clave de cumplimiento (KCI) definidos y medidos",
                    "Dashboard de cumplimiento para la gerencia y el Directorio",
                    "Monitoreo automatizado de alertas de cumplimiento",
                    "Integracion del cumplimiento en la planificacion estrategica",
                    "Evaluaciones de cultura de cumplimiento realizadas",
                    "Proceso formal de aprendizaje de incidentes y lecciones",
                    "Benchmarking con practicas del mercado",
                    "Comunicacion periodica del estado de cumplimiento al Directorio",
                    "Revision de la efectividad del programa por expertos externos",
                    "Seguimiento automatizado de planes de accion",
                ],
                assessment_criteria=[
                    "Los KCI estan definidos y se miden continuamente",
                    "Existe un dashboard de cumplimiento actualizado",
                    "El cumplimiento esta integrado en la gestion de riesgos",
                    "Se realizan evaluaciones de cultura de cumplimiento",
                    "El Directorio recibe reportes periodicos de cumplimiento",
                    "Se realizan mejoras continuas basadas en datos",
                ],
                maturity_levels={4: "Nivel Gestionado - Medido y mejorado"},
            ),
            FrameworkComponent(
                name="Nivel 5 - Optimizado",
                description="Cultura de cumplimiento integrada en la estrategia y operaciones. Cumplimiento como ventaja competitiva y valor para stakeholders.",
                principles=[
                    "Cultura de cumplimiento como parte integral de la identidad organizacional",
                    "Cumplimiento como diferenciador competitivo y generador de valor",
                    "Liderazgo en practicas de cumplimiento en el sector",
                    "Innovacion continua en gestion de cumplimiento",
                    "Creacion de valor a traves del cumplimiento",
                ],
                requirements=[
                    "Cultura de cumplimiento medida y reconocida externamente",
                    "Certificaciones de cumplimiento reconocidas (ISO 37301, etc.)",
                    "Programa de cumplimiento como referencia del sector",
                    "Innovacion en herramientas y tecnologias de cumplimiento",
                    "Creacion de valor a traves de la prevencion de sanciones y perdidas",
                    "Colaboracion con organismos reguladores y sectoriales",
                    "Liderazgo en promocion de integridad en el sector",
                    "Integracion completa del cumplimiento en la estrategia empresarial",
                    "Programa de cumplimiento auto-sustentable y en mejora continua",
                    "Reconocimiento externo del programa de cumplimiento",
                ],
                assessment_criteria=[
                    "La empresa tiene certificaciones de cumplimiento reconocidas",
                    "El programa es referente en el sector",
                    "Se demuestra creacion de valor a traves del cumplimiento",
                    "La cultura de cumplimiento es reconocida externamente",
                    "Hay colaboracion activa con autoridades y sector",
                    "El programa se auto-evalua y mejora continuamente",
                ],
                maturity_levels={5: "Nivel Optimizado - Liderazgo y valor"},
            ),
        ]
        total_principles = sum(len(c.principles) for c in components)
        total_requirements = sum(len(c.requirements) for c in components)
        return ComplianceFramework(
            framework_id="maturity_model",
            name="Modelo de Madurez de Cumplimiento - 5 Niveles",
            description="Modelo de evaluacion de madurez del programa de cumplimiento con 5 niveles progresivos, desde reactivo hasta optimizado.",
            version="KLAR Custom",
            scope="Evaluacion integral del programa de cumplimiento de la organizacion",
            regulatory_references=[
                "COSO Internal Control",
                "ISO 37301:2021",
                "Ley 27401 de Responsabilidad Penal Empresaria",
                "Guia de mejores practicas en cumplimiento",
            ],
            components=components,
            total_principles=total_principles,
            total_requirements=total_requirements,
        )
