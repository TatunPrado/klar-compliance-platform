"""
KLAR Compliance - Compliance Skills Module
Specialized compliance skills with objectives, methodology, inputs, outputs, checklists and KPIs.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class ComplianceSkill:
    skill_id: str
    name: str
    objective: str
    methodology: List[str]
    inputs: List[str]
    outputs: List[str]
    checklist: List[str]
    kpis: Dict[str, str]
    tools: List[str] = field(default_factory=list)
    regulatory_references: List[str] = field(default_factory=list)
    risk_level: str = "medio"
    frequency: str = "segun necesidad"


class SkillsManager:
    """Manages all compliance skills for KLAR platform."""

    def __init__(self):
        self.skills = self._load_skills()

    def _load_skills(self) -> dict:
        return {
            "risk_assessment": self._build_risk_assessment_skill(),
            "aml": self._build_aml_skill(),
            "kyc": self._build_kyc_skill(),
            "corporate_governance": self._build_corporate_governance_skill(),
            "fraud_detection": self._build_fraud_detection_skill(),
            "anti_corruption": self._build_anti_corruption_skill(),
            "third_party_due_diligence": self._build_third_party_due_diligence_skill(),
            "whistleblowing": self._build_whistleblowing_skill(),
            "data_protection": self._build_data_protection_skill(),
            "cybersecurity": self._build_cybersecurity_skill(),
        }

    def get_skill(self, skill_id: str) -> ComplianceSkill:
        if skill_id not in self.skills:
            raise ValueError(f"Skill '{skill_id}' not found. Available: {list(self.skills.keys())}")
        return self.skills[skill_id]

    def list_skills(self) -> list:
        return [
            {
                "id": skill.skill_id,
                "name": skill.name,
                "objective": skill.objective[:100] + "..." if len(skill.objective) > 100 else skill.objective,
                "risk_level": skill.risk_level,
                "frequency": skill.frequency,
                "checklist_items": len(skill.checklist),
                "kpi_count": len(skill.kpis),
            }
            for skill in self.skills.values()
        ]

    # =========================================================================
    # SKILL 1: RISK ASSESSMENT
    # =========================================================================
    def _build_risk_assessment_skill(self) -> ComplianceSkill:
        return ComplianceSkill(
            skill_id="risk_assessment",
            name="Evaluacion de Riesgos de Cumplimiento",
            objective="Identificar, evaluar y priorizar los riesgos de cumplimiento normativo de la organizacion, estableciendo un mapa de riesgos actualizado y planes de mitigacion efectivos para reducir la exposicion a sanciones, perdidas financieras y danos reputacionales.",
            methodology=[
                "Paso 1 - Planeacion: Definir el alcance, los participantes, la metodologia y el calendario de la evaluacion de riesgos",
                "Paso 2 - Identificacion de Riesgos: Mapear procesos criticos, identificar amenazas y vulnerabilidades en cada area de negocio",
                "Paso 3 - Analisis de Probabilidad: Evaluar la probabilidad de que cada riesgo se materialice usando escala cualitativa (1-5) o cuantitativa",
                "Paso 4 - Analisis de Impacto: Evaluar el impacto potencial en la organizacion (financiero, legal, reputacional, operativo)",
                "Paso 5 - Evaluacion del Riesgo Inherente: Calcular riesgo inherente = Probabilidad x Impacto para cada riesgo identificado",
                "Paso 6 - Identificacion de Controles: Documentar los controles existentes para cada riesgo identificado",
                "Paso 7 - Evaluacion de Efectividad de Controles: Evaluar la eficacia de los controles existentes",
                "Paso 8 - Calculo de Riesgo Residual: Riesgo residual = Riesgo inherente x (1 - Efectividad del control)",
                "Paso 9 - Priorizacion: Clasificar riesgos por nivel de riesgo residual (Critico, Alto, Medio, Bajo)",
                "Paso 10 - Plan de Mitigacion: Desarrollar planes de accion para riesgos de nivel Alto y Critico",
                "Paso 11 - Documentacion y Reporte: Elaborar el informe de evaluacion de riesgos para el Directorio",
                "Paso 12 - Seguimiento: Establecer indicadores clave de riesgo (KRI) y calendar de revision",
            ],
            inputs=[
                "Estructura organizativa y cartas organizativas",
                "Inventario de procesos de negocio",
                "Politicas y procedimientos existentes",
                "Resultados de auditorias internas y externas",
                "Historial de incidentes y no conformidades",
                "Legislacion y regulaciones aplicables por jurisdiccion",
                "Mapa de riesgos anterior",
                "Informes de benchmarking del sector",
                "Resultados de evaluaciones de terceros",
                "Data de transacciones y operaciones",
                "Feedback de empleados y stakeholders",
                "Cambios en el entorno regulatorio",
            ],
            outputs=[
                "Mapa de Riesgos de Cumplimiento actualizado",
                "Inventario de Riesgos con clasificacion de probabilidad e impacto",
                "Matriz de Riesgos (Heat Map) visual",
                "Evaluacion de efectividad de controles existentes",
                "Planes de Mitigacion con responsables, plazos y metricas",
                "Informe de Evaluacion de Riesgos para el Directorio",
                "Indicadores Clave de Riesgo (KRI) definidos",
                "Calendario de Revision y Actualizacion del Mapa de Riesgos",
                "Dashboard de Riesgos para monitoreo continuo",
            ],
            checklist=[
                "Se definio el alcance y metodologia de la evaluacion",
                "Se identificaron todos los procesos criticos de negocio",
                "Se mapearon las amenazas y vulnerabilidades por proceso",
                "Se evaluo la probabilidad de cada riesgo con criterios consistentes",
                "Se evaluo el impacto en todas las dimensiones (financiera, legal, reputacional, operativa)",
                "Se calculo el riesgo inherente para cada riesgo",
                "Se identificaron y documentaron los controles existentes",
                "Se evaluo la efectividad de cada control",
                "Se calculo el riesgo residual",
                "Se clasificaron los riesgos por nivel de criticidad",
                "Se desarrollaron planes de mitigacion para riesgos Alto y Critico",
                "Se asignaron responsables y plazos para cada plan de mitigacion",
                "Se definieron indicadores clave de riesgo (KRI)",
                "Se preparo el informe para el Directorio",
                "Se establecio calendario de revision y actualizacion",
                "Se comunicaron los resultados a las partes interesadas",
            ],
            kpis={
                "evaluaciones_completadas": "% de areas evaluadas vs programadas",
                "riesgos_identificados": "Numero total de riesgos identificados por nivel",
                "planes_mitigacion_implementados": "% de planes de mitigacion completados en tiempo",
                "riesgos_residualmente_altos": "Numero de riesgos con nivel residual Alto o Critico",
                "tiempo_evaluacion": "Dias promedio para completar una evaluacion de area",
                "efectividad_controles": "Promedio de efectividad de controles evaluados",
                "actualizacion_mapa": "Frecuencia de actualizacion del mapa de riesgos",
                "seguimiento_kri": "% de KRI monitoreados mensualmente",
            },
            tools=[
                "Matriz de Probabilidad e Impacto",
                "Heat Map de Riesgos",
                "Herramienta de Evaluacion de Controles",
                "Dashboard de Riesgos",
                "Plantilla de Plan de Mitigacion",
                "Software de Gestion de Riesgos (GRC)",
            ],
            regulatory_references=[
                "COSO ERM Framework",
                "ISO 31000:2018 - Gestion de Riesgos",
                "ISO 37301:2021 - Sistemas de Gestion de Cumplimiento",
                "Ley 27401 - Responsabilidad Penal Empresaria",
            ],
            risk_level="alto",
            frequency="anual o ante cambios significativos",
        )

    # =========================================================================
    # SKILL 2: AML (ANTI-MONEY LAUNDERING)
    # =========================================================================
    def _build_aml_skill(self) -> ComplianceSkill:
        return ComplianceSkill(
            skill_id="aml",
            name="Prevencion de Lavado de Activos (AML)",
            objective="Prevenir, detectar y reportar operaciones de lavado de activos y financiamiento del terrorismo en todas las transacciones y actividades de la organizacion, asegurando el cumplimiento de la Ley 26.683 y demas normativa AML aplicable.",
            methodology=[
                "Paso 1 - Evaluacion de Riesgos AML: Evaluar el riesgo de LA/FT por tipo de cliente, producto, canal y geografia",
                "Paso 2 - KYC/EDD: Aplicar los procesos de Know Your Customer y Debida Diligencia Reforzada segun el nivel de riesgo",
                "Paso 3 - Monitoreo de Transacciones: Operar el sistema de monitoreo continuo con reglas de deteccion basadas en perfil de riesgo",
                "Paso 4 - Analisis de Alertas: Investigar y resolver alertas del sistema de monitoreo dentro de los plazos establecidos",
                "Paso 5 - Reportes: Presentar STR ante la UI cuando corresponda y CTR por transacciones en efectivo que superen umbrales",
                "Paso 6 - Gestion de PEPs: Identificar, evaluar y monitorear Personas Expuestas Politicamente",
                "Paso 7 - Capacitacion: Capacitar al personal en prevencion de LA/FT y senales de alerta",
                "Paso 8 - Auditoria: Realizar revisiones y auditorias del programa AML",
                "Paso 9 - Reporte a Direccion: Reportar metricas y tendencias AML a la gerencia y al Directorio",
            ],
            inputs=[
                "Informacion de clientes y beneficiarios finales",
                "Datos de transacciones (monto, tipo, frecuencia, canal)",
                "Listas de sanciones nacionales e internacionales (OFAC, EU, ONU)",
                "Bases de datos de PEPs",
                "Perfil de riesgo del cliente",
                "Historial de transacciones del cliente",
                "Alertas del sistema de monitoreo",
                "Denuncias y reportes recibidos",
                "Normativa AML aplicable (Ley 26.683, FATF, GAFISUD)",
                "Informes de auditoria AML previos",
            ],
            outputs=[
                "Reportes de Operacion Sospechosa (STR) ante la UI",
                "Reportes de Transaccion en Efectivo (CTR)",
                "Alertas investigadas y resueltas",
                "Perfiles de riesgo de clientes actualizados",
                "Listado de PEPs monitoreados",
                "Informe de resultados AML para la gerencia",
                "Dashboard de metricas AML",
                "Registros de capacitacion AML",
            ],
            checklist=[
                "Los clientes estan clasificados por nivel de riesgo AML",
                "La identificacion y verificacion de clientes se realiza segun KYC",
                "La EDD se aplica a clientes de alto riesgo y PEPs",
                "El sistema de monitoreo esta operativo con reglas actualizadas",
                "Las alertas se investigan y resuelven dentro de los plazos",
                "Los STR se presentan ante la UI dentro de los plazos legales",
                "Los CTR se presentan por transacciones en efectivo que superen umbrales",
                "Los PEPs estan identificados y monitoreados",
                "La capacitacion AML se realiza segun el programa anual",
                "Los registros AML se mantienen segun la politica de retencion",
                "El Oficial de Cumplimiento tiene acceso directo a la Gerencia",
                "Se reportan metricas AML a la gerencia y al Directorio",
                "Se realizan auditorias del programa AML segun el plan",
                "La debida diligencia se documenta para cada tercero de riesgo",
            ],
            kpis={
                "str_presentados": "Numero de STR presentados ante la UI",
                "tiempo_resolucion_alertas": "Dias promedio para resolver alertas",
                "alertas_pendientes": "Numero de alertas pendientes de investigacion",
                "ctr_presentados": "Numero de CTR presentados",
                "clientes_riesgo_alto": "% de clientes clasificados como riesgo alto",
                "peps_monitoreados": "Numero de PEPs monitoreados activamente",
                "capacitacion_aml": "% de empleados capacitados en AML",
                "efectividad_deteccion": "% de alertas que resultaron en STR validos",
            },
            tools=[
                "Sistema de Monitoreo de Transacciones (TMS)",
                "Base de Datos de Clientes (KYC)",
                "Sistema de Gestion de Alertas AML",
                "Herramienta de Screening de Sanciones",
                "Plataforma de Reportes AML",
                "Base de Datos de PEPs",
            ],
            regulatory_references=[
                "Ley 26.683 de Prevencion de LA/FT",
                "Ley 27.401 de Responsabilidad Penal Empresaria",
                "Resoluciones de la UIF Argentina",
                "FATF 40 Recomendaciones",
                "GAFISUD",
            ],
            risk_level="critico",
            frequency="continuo",
        )

    # =========================================================================
    # SKILL 3: KYC (KNOW YOUR CUSTOMER)
    # =========================================================================
    def _build_kyc_skill(self) -> ComplianceSkill:
        return ComplianceSkill(
            skill_id="kyc",
            name="Know Your Customer (KYC)",
            objective="Identificar, verificar y mantener actualizada la informacion de clientes, beneficiarios finales y partes relacionadas, clasificandolos por nivel de riesgo para aplicar las medidas de debida diligencia correspondientes.",
            methodology=[
                "Paso 1 - Identificacion del Cliente: Recopilar documentacion que identifique al cliente (persona fisica o juridica)",
                "Paso 2 - Verificacion de Identidad: Verificar la autenticidad de los documentos presentados mediante al menos 3 metodos",
                "Paso 3 - Verificacion de Beneficiarios Finales: Identificar y verificar la identidad de las personas que poseen o controlan al cliente (personas juridicas)",
                "Paso 4 - Evaluacion de Riesgo: Clasificar al cliente en nivel de riesgo (Bajo, Medio, Alto, Muy Alto) segun perfil, actividad, geografia",
                "Paso 5 - Debida Diligencia: Aplicar medidas de CDD o EDD segun el nivel de riesgo clasificado",
                "Paso 6 - Screening: Verificar al cliente contra listas de sanciones, PEPs y listas de exclusion",
                "Paso 7 - Aprobacion: Obtener aprobacion del oficial de cumplimiento para clientes de Alto y Muy Alto riesgo",
                "Paso 8 - Registro: Documentar toda la informacion en el sistema KYC",
                "Paso 9 - Revision Periodica: Programar y ejecutar revisiones segun la frecuencia del nivel de riesgo",
            ],
            inputs=[
                "Documentos de identidad del cliente (DNI, pasaporte, cedula)",
                "Comprobante de domicilio actualizado",
                "Documentacion de la persona juridica (estatuto, actas, composicion accionaria)",
                "Declaracion jurada de actividad y origen de fondos",
                "Referencias comerciales y bancarias",
                "Informacion de beneficiarios finales",
                "Resultado de screening contra listas de sanciones",
                "Evaluacion de riesgo del perfil del cliente",
                "Historial de transacciones (para revisiones periodicas)",
                "Cambio en las circunstancias del cliente",
            ],
            outputs=[
                "Expediente KYC completo del cliente",
                "Clasificacion de nivel de riesgo del cliente",
                "Reporte de screening contra sanciones y PEPs",
                "Documento de debida diligencia (CDD o EDD)",
                "Aprobacion del oficial de cumplimiento (clientes de alto riesgo)",
                "Programa de revisiones periodicas",
                "Alertas por cambios en el perfil del cliente",
                "Dashboard de estado del KYC por cartera",
            ],
            checklist=[
                "Se recopilo documentacion completa de identidad del cliente",
                "Se verifico la identidad con al menos 3 metodos",
                "Se identificaron y verificaron los beneficiarios finales (personas juridicas)",
                "Se realizo screening contra listas de sanciones (OFAC, EU, ONU)",
                "Se verifico si el cliente es PEP o familiar de PEP",
                "Se evaluo el riesgo del cliente con la metodologia definida",
                "Se clasifico al cliente en el nivel de riesgo correcto",
                "Se aplico CDD o EDD segun el nivel de riesgo",
                "Se obtuvo aprobacion del oficial de cumplimiento (si aplica)",
                "Se documento todo en el sistema KYC",
                "Se programo la revision periodica segun la frecuencia del riesgo",
                "Se notifico al cliente sobre el tratamiento de sus datos (si aplica)",
                "Se actualizo el KYC ante cambios en la informacion del cliente",
            ],
            kpis={
                "kyc_completados": "% de clientes con KYC completo y actualizado",
                "tiempo_kyc": "Dias promedio para completar un KYC nuevo",
                "clientes_alto_riesgo": "% de clientes clasificados Alto/Muy Alto riesgo",
                "revisiones_pendientes": "Numero de revisiones periodicas pendientes",
                "alertas_screening": "Numero de alertas de screening generadas",
                "aprobaciones_pendientes": "Numero de KYCs pendientes de aprobacion",
                "documentacion_pendiente": "% de clientes con documentacion vencida",
            },
            tools=[
                "Sistema de Gestion KYC",
                "Herramienta de Screening de Sanciones",
                "Base de Datos de PEPs",
                "Sistema de Verificacion Documental",
                "Plataforma de Gestion de Aprobaciones",
            ],
            regulatory_references=[
                "Ley 26.683 - Prevencion de LA/FT",
                "Ley 25.326 - Proteccion de Datos Personales",
                "Resoluciones de la UIF",
                "FATF Recomendacion 10 - KYC",
            ],
            risk_level="critico",
            frequency="continuo",
        )

    # =========================================================================
    # SKILL 4: CORPORATE GOVERNANCE
    # =========================================================================
    def _build_corporate_governance_skill(self) -> ComplianceSkill:
        return ComplianceSkill(
            skill_id="corporate_governance",
            name="Gobierno Corporativo",
            objective="Asegurar una estructura de gobernanza efectiva que promueva la transparencia, la rendicion de cuentas, la proteccion de los derechos de los accionistas y la toma de decisiones informada en la organizacion.",
            methodology=[
                "Paso 1 - Diagnostico: Evaluar la estructura de gobernanza actual contra estandares y mejores practicas",
                "Paso 2 - Diseno: Definir la estructura optima de gobernanza (Directorio, comites, gerencia)",
                "Paso 3 - Politicas: Desarrollar politicas de gobierno corporativo (estatuto, reglamentos de comites, codigo de gobierno)",
                "Paso 4 - Implementacion: Implementar la estructura y politicas aprobadas",
                "Paso 5 - Capacitacion: Capacitar a miembros del Directorio y comites en sus responsabilidades",
                "Paso 6 - Monitoreo: Establecer indicadores de efectividad del gobierno corporativo",
                "Paso 7 - Evaluacion: Realizar evaluaciones periodicas de la efectividad del gobierno",
                "Paso 8 - Mejora Continua: Implementar mejoras basadas en evaluaciones y benchmarking",
            ],
            inputs=[
                "Estatuto social vigente",
                "Reglamentos de comites existentes",
                "Carta organizativa actual",
                "Politicas de gobierno corporativo",
                "Resultados de evaluaciones de gobierno previas",
                "Normas y regulaciones de gobierno corporativo aplicables",
                "Benchmarking de mejores practicas del sector",
                "Feedback de accionistas y stakeholders",
                "Informes de auditoria",
                "Informacion sobre conflictos de interes",
            ],
            outputs=[
                "Politica de Gobierno Corporativo actualizada",
                "Reglamentos de comites del Directorio",
                "Carta organizativa actualizada",
                "Matriz de responsabilidades y autoridades",
                "Informe de gobierno corporativo para accionistas",
                "Evaluacion de independencia de miembros del Directorio",
                "Registro de conflictos de interes actualizado",
                "Calendario de reuniones del Directorio y comites",
                "Dashboard de indicadores de gobierno corporativo",
            ],
            checklist=[
                "El estatuto social esta actualizado y cumple con la normativa",
                "Los comites del Directorio estan constituidos segun los reglamentos",
                "Los miembros del Directorio cumplen con los requisitos de independencia",
                "Las reuniones del Directorio se realizan con la frecuencia establecida",
                "Los conflictos de interes se identifican, declaran y gestionan",
                "Las actas del Directorio y comites se documentan correctamente",
                "Los accionistas ejercen sus derechos de informacion y voto",
                "Las remuneraciones de la direccion se aprueban segun el proceso definido",
                "Los informes financieros se presentan oportunamente",
                "Se realizan evaluaciones periodicas de gobierno corporativo",
                "La politica de gobierno corporativo esta comunicada",
                "Los procesos de nombramiento y remocion estan documentados",
            ],
            kpis={
                "reuniones_directorio": "Numero de reuniones del Directorio realizadas",
                "asistencia_directorio": "% de asistencia de miembros del Directorio",
                "conflictos_declarados": "Numero de conflictos de interes declarados",
                "comites_activos": "Numero de comites del Directorio operativos",
                "tiempo_informes": "Dias de retraso en la entrega de informes al Directorio",
                "evaluaciones_gobierno": "Numero de evaluaciones de gobierno realizadas",
                "independientes": "% de miembros independientes del Directorio",
            },
            tools=[
                "Estatuto Social y Reglamentos",
                "Sistema de Gestion de Actas del Directorio",
                "Registro de Conflictos de Interes",
                "Dashboard de Gobierno Corporativo",
                "Plantilla de Evaluacion de Gobierno",
            ],
            regulatory_references=[
                "Ley 19.550 de Sociedades Comerciales",
                "Ley 26.573 de RSE",
                "Recomendaciones CNV",
                "Código de Gobierno Corporativo (CNV RG 622/2013)",
                "ISO 37000 - Gobernanza de Organizaciones",
            ],
            risk_level="alto",
            frequency="anual y continua",
        )

    # =========================================================================
    # SKILL 5: FRAUD DETECTION
    # =========================================================================
    def _build_fraud_detection_skill(self) -> ComplianceSkill:
        return ComplianceSkill(
            skill_id="fraud_detection",
            name="Deteccion y Prevencion de Fraude",
            objective="Identificar, prevenir, detectar y responder a actos de fraude internos y externos que puedan afectar los activos, la informacion o las operaciones de la organizacion.",
            methodology=[
                "Paso 1 - Evaluacion de Riesgos de Fraude: Identificar areas y procesos vulnerables a fraude interno y externo",
                "Paso 2 - Diseno de Controles Preventivos: Implementar controles para prevenir la ocurrencia de fraude",
                "Paso 3 - Monitoreo y Deteccion: Operar herramientas de deteccion continua (analisis de datos, alertas, anomalias)",
                "Paso 4 - Investigacion: Investigar sospechas de fraude de manera confidencial y profesional",
                "Paso 5 - Respuesta y Recuperacion: Tomar acciones correctivas y recuperar activos perdidos",
                "Paso 6 - Reporte: Reportar hallazgos a la direccion y, cuando corresponda, a autoridades",
                "Paso 7 - Lecciones Aprendidas: Analizar incidentes y mejorar controles",
                "Paso 8 - Capacitacion: Capacitar al personal en prevencion y deteccion de fraude",
            ],
            inputs=[
                "Datos transaccionales del ERP y sistemas operativos",
                "Informes de auditoria interna y externa",
                "Denuncias recibidas por el canal de etica",
                "Alertas de sistemas de monitoreo",
                "Informacion de clientes, proveedores y empleados",
                "Resultados de investigaciones previas",
                "Evaluaciones de riesgos de cumplimiento",
                "Tendencias del sector y reports de fraude",
                "Feedback de areas operativas",
                "Informacion de acceso a sistemas y datos",
            ],
            outputs=[
                "Informe de evaluacion de riesgos de fraude",
                "Mapa de fraude actualizado por area y proceso",
                "Investigaciones de fraude documentadas",
                "Reporte de hallazgos a la gerencia y Directorio",
                "Plan de mejora de controles post-fraude",
                "Dashboard de indicadores de fraude",
                "Reportes a autoridades (cuando sea obligatorio)",
                "Casos de fraude cerrados con lecciones aprendidas",
            ],
            checklist=[
                "Se identificaron los procesos vulnerables a fraude",
                "Se implementaron controles preventivos en areas criticas",
                "Se operan herramientas de deteccion continua",
                "Las denuncias de fraude se investigan oportunamente",
                "Las investigaciones son confidenciales y profesionales",
                "Se reportan hallazgos a niveles adecuados de direccion",
                "Se toman acciones correctivas y recuperativas",
                "Se capacita al personal en prevencion de fraude",
                "Se documentan lecciones aprendidas de cada incidente",
                "Se actualizan controles despues de cada incidente",
                "Se reportan a autoridades cuando la ley lo requiere",
                "Se realizan revisiones de efectividad de controles contra fraude",
            ],
            kpis={
                "fraudes_detectados": "Numero de casos de fraude detectados",
                "tiempo_respuesta": "Dias promedio para iniciar investigacion de fraude",
                "perdida_estimada": "Monto estimado de perdida por fraude",
                "recuperacion": "% de perdidas recuperadas",
                "controles_fraude": "% de procesos criticos con controles anti-fraude",
                "denuncias_recibidas": "Numero de denuncias relacionadas con fraude",
                "capacitacion_fraude": "% de empleados capacitados en deteccion de fraude",
                "tiempo_resolucion": "Dias promedio para cerrar investigaciones de fraude",
            },
            tools=[
                "Herramienta de Analisis de Datos para Deteccion de Anomalias",
                "Software de Gestion de Casos de Fraude",
                "Sistema de Alertas Transaccionales",
                "Herramienta de Link Analysis",
                "Plataforma de Reportes de Fraude",
            ],
            regulatory_references=[
                "Ley 27401 - Responsabilidad Penal Empresaria",
                "Ley 26.388 - Fraude Informatico",
                "COSO - Control Interno",
                "ISO 37001 - Anti-Soborno",
                "PCAOB (para entidades cotizantes)",
            ],
            risk_level="critico",
            frequency="continuo",
        )

    # =========================================================================
    # SKILL 6: ANTI-CORRUPTION
    # =========================================================================
    def _build_anti_corruption_skill(self) -> ComplianceSkill:
        return ComplianceSkill(
            skill_id="anti_corruption",
            name="Programa Anticorrupcion y Anti-Soborno",
            objective="Prevenir, detectar y responder a actos de corrupcion y soborno en todas las formas, asegurando el cumplimiento de la Ley 27401, ISO 37001 y demas normativa anticorrupcion aplicable.",
            methodology=[
                "Paso 1 - Evaluacion de Riesgos Anticorrupcion: Identificar actividades con riesgo de corrupcion por area, geografia y tipo de operacion",
                "Paso 2 - Diseno de Politicas: Desarrollar politicas anticorrupcion completas (regalos, hospitalidades, donaciones, facilitacion)",
                "Paso 3 - Debida Diligencia en Terceros: Evaluar proveedores, agentes y otros terceros antes de establecer relaciones",
                "Paso 4 - Controles Operativos: Implementar controles en procesos de contratacion, pagos, interacciones con gobierno",
                "Paso 5 - Capacitacion: Capacitar a todo el personal en principios anticorrupcion y senales de alerta",
                "Paso 6 - Monitoreo: Monitorear transacciones, interacciones con funcionarios publicos y gastos de representacion",
                "Paso 7 - Investigacion: Investigar sospechas de corrupcion de manera confidencial y profesional",
                "Paso 8 - Reporte: Reportar a autoridades cuando sea legalmente obligatorio",
                "Paso 9 - Revision del Programa: Evaluar anualmente la efectividad del programa anticorrupcion",
            ],
            inputs=[
                "Evaluacion de riesgos anticorrupcion por area y geografia",
                "Politicas anticorrupcion existentes",
                "Historial de investigaciones y denuncias",
                "Informacion de transacciones con funcionarios publicos",
                "Registros de regalos y hospitalidades",
                "Informacion de agentes e intermediarios",
                "Resultados de debida diligencia en terceros",
                "Normativa anticorrupcion aplicable (Ley 27401, FCPA, UK Bribery Act)",
                "Tendencias del sector y reports de transparencia",
            ],
            outputs=[
                "Politica Anticorrupcion actualizada",
                "Mapa de riesgos anticorrupcion",
                "Due diligence completados para terceros de riesgo",
                "Registros de regalos y hospitalidades",
                "Investigaciones de corrupcion documentadas",
                "Informe de efectividad del programa para el Directorio",
                "Reportes a autoridades (cuando corresponda)",
                "Dashboard de metricas anticorrupcion",
            ],
            checklist=[
                "La politica anticorrupcion esta aprobada y comunicada",
                "El mapa de riesgos anticorrupcion esta actualizado",
                "La debida diligencia se aplica a todos los terceros de alto riesgo",
                "Los regalos y hospitalidades se registran segun la politica",
                "Las interacciones con funcionarios publicos se documentan",
                "La capacitacion anticorrupcion se realiza segun el programa",
                "Las donaciones y patrocinios se evaluan y aprueban",
                "Los pagos de facilitacion estan prohibidos y monitoreados",
                "El canal de denuncias esta operativo para reportar corrupcion",
                "Las investigaciones de corrupcion se realizan oportunamente",
                "Se reporta a autoridades cuando la ley lo requiere",
                "El programa se revisa y mejora anualmente",
            ],
            kpis={
                "denuncias_corrupcion": "Numero de denuncias de corrupcion recibidas",
                "investigaciones_activas": "Numero de investigaciones activas",
                "tiempo_resolucion": "Dias promedio para resolver casos de corrupcion",
                "third_party_dd": "% de terceros de riesgo con DD completada",
                "capacitacion_anti": "% de personal capacitado en anticorrupcion",
                "regalos_registrados": "Numero de regalos registrados",
                "multas_sanciones": "Monto de multas o sanciones recibidas",
                "controles_efectivos": "% de controles anticorrupcion evaluados como efectivos",
            },
            tools=[
                "Sistema de Gestion de Regalos y Hospitalidades",
                "Herramienta de Due Diligence en Terceros",
                "Sistema de Gestion de Investigaciones",
                "Dashboard Anticorrupcion",
                "Plataforma de Capacitacion en Cumplimiento",
            ],
            regulatory_references=[
                "Ley 27401 - Responsabilidad Penal Empresaria",
                "ISO 37001:2016 - Anti-Bribery Management Systems",
                "FCPA - Foreign Corrupt Practices Act",
                "UK Bribery Act 2010",
                "Convencion UNCAC",
            ],
            risk_level="critico",
            frequency="continuo y anual",
        )

    # =========================================================================
    # SKILL 7: THIRD PARTY DUE DILIGENCE
    # =========================================================================
    def _build_third_party_due_diligence_skill(self) -> ComplianceSkill:
        return ComplianceSkill(
            skill_id="third_party_due_diligence",
            name="Debida Diligencia en Terceros",
            objective="Evaluar y monitorear a proveedores, agentes, consultores y otros terceros antes de establecer o mantener una relacion comercial, identificando riesgos de corrupcion, lavado de activos, fraude y cumplimiento normativo.",
            methodology=[
                "Paso 1 - Clasificacion del Tercero: Determinar el tipo de tercero, el valor de la relacion y el nivel de riesgo inicial",
                "Paso 2 - Recopilacion de Informacion: Solicitar documentacion legal, financiera y de cumplimiento del tercero",
                "Paso 3 - Verificacion de Identidad: Confirmar la existencia legal, inscripciones y representantes autorizados",
                "Paso 4 - Screening: Verificar al tercero contra listas de sanciones, PEPs, medios negativos y registros judiciales",
                "Paso 5 - Analisis de Riesgo: Evaluar el riesgo del tercero considerando geografia, sector, tipo de servicio y vinculos",
                "Paso 6 - Debida Diligencia Profunda: Para terceros de alto riesgo, realizar analisis financiero, entrevistas e inspeccion in situ",
                "Paso 7 - Aprobacion: Obtener aprobacion del oficial de cumplimiento o comite segun la matriz de autorizacion",
                "Paso 8 - Monitoreo Continuo: Establecer revisiones periodicas y monitoreo continuo de alertas",
                "Paso 9 - Renovacion: Actualizar la debida diligencia segun la frecuencia del nivel de riesgo",
            ],
            inputs=[
                "Informacion del tercero (razon social, CUIT, representantes, actividad)",
                "Documentacion legal del tercero (estatuto, inscripcion, autorizaciones)",
                "Estados financieros y referencias comerciales",
                "Politicas de cumplimiento del tercero",
                "Contrato o propuesta comercial",
                "Historial de relaciones comerciales previas",
                "Informacion de vinculos con PEPs",
                "Resultados de screening (sanciones, medios, judiciales)",
                "Evaluacion de riesgo del tipo de servicio y geografia",
            ],
            outputs=[
                "Expediente de Debida Diligencia completo",
                "Reporte de screening (sanciones, PEPs, medios negativos)",
                "Evaluacion de riesgo del tercero con clasificacion",
                "Informe de debida diligencia para aprobacion",
                "Decision de aprobacion/rechazo/condicional documentada",
                "Plan de monitoreo continuo",
                "Alertas de cambios en el perfil del tercero",
                "Registro historico de todas las evaluaciones realizadas",
            ],
            checklist=[
                "Se clasifico al tercero por tipo y nivel de riesgo",
                "Se recopilo documentacion legal completa del tercero",
                "Se verifico la existencia legal e inscripciones",
                "Se identificaron los beneficiarios finales",
                "Se realizo screening contra listas de sanciones",
                "Se verifico vinculos con PEPs",
                "Se realizo busqueda en medios de comunicacion",
                "Se evaluo el riesgo segun la metodologia definida",
                "Se aplico debida diligencia profunda (si aplica)",
                "Se obtuvo aprobacion del tercero segun matriz",
                "Se establecio calendario de revision periodica",
                "Se documento todo en el sistema de gestion",
                "Se notifico al tercero sobre obligaciones de cumplimiento",
                "Se firmo codigo de conducta o declaracion de cumplimiento",
            ],
            kpis={
                "dd_completados": "Numero de DD completados en el periodo",
                "tiempo_dd": "Dias promedio para completar un DD",
                "terceros_rechazados": "% de terceros rechazados por resultados del DD",
                "alertas_generadas": "Numero de alertas generadas en screening",
                "revisiones_pendientes": "Numero de revisiones periodicas pendientes",
                "terceros_alto_riesgo": "% de terceros clasificados Alto/Muy Alto riesgo",
                "dd_actualizados": "% de terceros con DD actualizado segun calendario",
                "aprobaciones_tiempo": "% de DD aprobados dentro del SLA",
            },
            tools=[
                "Sistema de Gestion de Debida Diligencia",
                "Herramienta de Screening Multifuente",
                "Base de Datos de Sanciones y PEPs",
                "Plataforma de Gestion de Aprobaciones",
                "Herramienta de Monitoreo Continuo",
            ],
            regulatory_references=[
                "Ley 27401 - Responsabilidad Penal Empresaria",
                "ISO 37001 - Anti-Bribery Management",
                "Ley 26.683 - Prevencion de LA/FT",
                "FATF Recomendacion 12 - PEPs",
                "Best Practices de la OECD",
            ],
            risk_level="alto",
            frequency="por evento y periodica",
        )

    # =========================================================================
    # SKILL 8: WHISTLEBLOWING
    # =========================================================================
    def _build_whistleblowing_skill(self) -> ComplianceSkill:
        return ComplianceSkill(
            skill_id="whistleblowing",
            name="Gestion del Canal de Denuncias y Alertas",
            objective="Operar un canal seguro, confidencial y accesible para reportar irregularidades, gestionar las denuncias recibidas de manera profesional y proteger a los denunciantes de represalias.",
            methodology=[
                "Paso 1 - Disponibilidad del Canal: Asegurar la disponibilidad 24/7 de multiples canales de reporte (telefono, email, web, presencial)",
                "Paso 2 - Recepcion y Registro: Recibir, registrar y clasificar cada denuncia con numero de caso unico",
                "Paso 3 - Evaluacion Preliminar: Evaluar la verosimilitud, gravedad y urgencia de cada denuncia dentro de los plazos establecidos",
                "Paso 4 - Investigacion: Designar investigador independiente, recopilar evidencias, realizar entrevistas y documentar hallazgos",
                "Paso 5 - Proteccion del Denunciante: Asegurar la confidencialidad e identidad del denunciante y prohibir represalias",
                "Paso 6 - Acciones Correctivas: Determinar y implementar medidas disciplinarias y/o correctivas segun la gravedad",
                "Paso 7 - Comunicacion: Informar al denunciante sobre el resultado (sin perjuicio de la confidencialidad)",
                "Paso 8 - Cierre y Archivo: Cerrar el caso, documentar lecciones aprendidas y archivar registros",
                "Paso 9 - Metricas y Reportes: Generar reportes estadisticos y de tendencias para la gerencia y el Directorio",
            ],
            inputs=[
                "Denuncias recibidas por cualquier canal",
                "Informacion y evidencias proporcionadas por el denunciante",
                "Documentacion de la empresa relevante al caso",
                "Informacion de empleados y terceros involucrados",
                "Politicas y procedimientos internos",
                "Legislacion aplicable sobre proteccion de denunciantes",
                "Resultados de investigaciones previas",
                "Requerimientos de autoridades judiciales o administrativas",
            ],
            outputs=[
                "Registro de denuncias con numero de caso unico",
                "Evaluacion preliminar de cada denuncia",
                "Informe de investigacion con hallazgos y evidencias",
                "Decisiones de acciones correctivas documentadas",
                "Notificacion al denunciante del resultado",
                "Reportes estadisticos periodicos",
                "Dashboard de metricas del canal",
                "Registros archivados segun la politica de retencion",
                "Reportes a autoridades (cuando sea obligatorio)",
            ],
            checklist=[
                "Todos los canales de denuncia estan operativos",
                "Las denuncias se registran con numero de caso unico",
                "La evaluacion preliminar se realiza dentro del plazo establecido",
                "El investigador designado es independiente del caso",
                "La identidad del denunciante se mantiene confidencial",
                "No hay evidencia de represalias contra el denunciante",
                "Las entrevistas se documentan adecuadamente",
                "Las evidencias se preservan de manera segura",
                "Las acciones correctivas se implementan en los plazos definidos",
                "El denunciante es informado del resultado",
                "Los registros se archivan segun la politica de retencion",
                "Se generan reportes estadisticos periodicos",
                "Se reportan casos criticos a la gerencia y Directorio inmediatamente",
                "Se evaluan tendencias y patrones de denuncias",
            ],
            kpis={
                "denuncias_recibidas": "Numero total de denuncias recibidas por periodo",
                "tiempo_evaluacion": "Dias promedio para completar evaluacion preliminar",
                "tiempo_investigacion": "Dias promedio para cerrar investigaciones",
                "casos_resueltos": "% de casos cerrados con accion correctiva",
                "denuncias_anonimas": "% de denuncias recibidas de forma anonima",
                "represalias_reportadas": "Numero de represalias reportadas",
                "satisfaccion_denunciantes": "Encuesta de satisfaccion del proceso (si aplica)",
                "tendencias_categorias": "Distribucion de denuncias por categoria",
            },
            tools=[
                "Plataforma de Gestion de Denuncias",
                "Sistema de Atencion Telefonica 24/7",
                "Herramienta de Gestion de Casos",
                "Sistema de Alertas para Casos Criticos",
                "Dashboard de Metricas del Canal",
            ],
            regulatory_references=[
                "Ley 27401 - Responsabilidad Penal Empresaria",
                "ISO 37301 - Sistemas de Gestion de Cumplimiento",
                "ISO 37002 - Sistemas de Gestion de Alertas",
                "Directiva Europea 2019/1937 (referencia)",
                "Ley 27.555 - Teletrabajo (proteccion de datos)",
            ],
            risk_level="alto",
            frequency="continuo",
        )

    # =========================================================================
    # SKILL 9: DATA PROTECTION
    # =========================================================================
    def _build_data_protection_skill(self) -> ComplianceSkill:
        return ComplianceSkill(
            skill_id="data_protection",
            name="Proteccion de Datos Personales y Privacidad",
            objective="Proteger los datos personales de titulares, asegurar el cumplimiento de la Ley 25.326 (Habeas Data) y RGPD (donde aplique), y gestionar los derechos ARCO de los titulares.",
            methodology=[
                "Paso 1 - Inventario de Datos: Identificar y catalogar todos los datos personales tratados por la organizacion",
                "Paso 2 - Evaluacion de Base Legal: Determinar la base legal para cada tratamiento de datos",
                "Paso 3 - Gestion de Consentimientos: Obtener, registrar y gestionar consentimientos de los titulares",
                "Paso 4 - Medidas de Seguridad: Implementar medidas tecnicas y organizativas para proteger los datos",
                "Paso 5 - Gestion de Derechos ARCO: Procesar solicitudes de acceso, rectificacion, cancelacion y oposicion",
                "Paso 6 - Transferencias Internacionales: Evaluar y documentar transferencias internacionales de datos",
                "Paso 7 - Respuesta a Brechas: Detectar, contener y notificar brechas de seguridad de datos",
                "Paso 8 - Capacitacion: Capacitar al personal en proteccion de datos y tratamiento seguro",
                "Paso 9 - Auditoria: Realizar revisiones periodicas de cumplimiento de la normativa de datos",
            ],
            inputs=[
                "Inventario de datos personales tratados",
                "Bases de datos de clientes, empleados y proveedores",
                "Politicas de privacidad existentes",
                "Consentimientos de titulares",
                "Contratos con encargados de tratamiento",
                "Registro de tratamientos",
                "Informacion de incidentes de seguridad",
                "Requerimientos de titulares (solicitudes ARCO)",
                "Normativa de proteccion de datos aplicable",
                "Evaluaciones de impacto de privacidad (DPIA)",
            ],
            outputs=[
                "Politica de Proteccion de Datos actualizada",
                "Inventario de tratamientos de datos personales",
                "Registro de consentimientos",
                "Respuestas a solicitudes ARCO",
                "Evaluaciones de Impacto de Privacidad (DPIA)",
                "Acuerdos de transferencia internacional",
                "Reportes de incidentes de seguridad de datos",
                "Dashboard de cumplimiento de proteccion de datos",
                "Informes de auditoria de privacidad",
            ],
            checklist=[
                "El inventario de datos personales esta actualizado",
                "Cada tratamiento tiene una base legal identificada",
                "Los consentimientos se obtienen y registran correctamente",
                "Las medidas de seguridad tecnica estan implementadas",
                "Las politicas de privacidad estan publicadas y accesibles",
                "Las solicitudes ARCO se procesan dentro del plazo legal",
                "Los encargados de tratamiento tienen acuerdos vigentes",
                "Las transferencias internacionales tienen garantias adecuadas",
                "El personal esta capacitado en proteccion de datos",
                "Los incidentes de seguridad se notifican segun la normativa",
                "Se realizan evaluaciones de impacto de privacidad",
                "El Registro de Tratamientos esta actualizado",
            ],
            kpis={
                "solicitudes_arco": "Numero de solicitudes ARCO recibidas y procesadas",
                "tiempo_respuesta_arco": "Dias promedio para responder solicitudes ARCO",
                "incidentes_notificados": "Numero de incidentes notificados a la autoridad",
                "capacitacion_datos": "% de personal capacitado en proteccion de datos",
                "inventario_actualizado": "% de tratamientos con inventario actualizado",
                "consentimientos_obtenidos": "% de tratamientos con consentimiento valido",
                "dpo_asignado": "Indicador de designacion de RPD",
                "dpia_completadas": "Numero de DPIA completadas en el periodo",
            },
            tools=[
                "Sistema de Gestion de Consentimientos",
                "Herramienta de Gestion de Solicitudes ARCO",
                "Plataforma de Registro de Tratamientos",
                "Herramienta de Evaluacion de Impacto de Privacidad (DPIA)",
                "Sistema de Notificacion de Incidentes",
            ],
            regulatory_references=[
                "Ley 25.326 - Proteccion de Datos Personales",
                "Ley 27.264 - Habeas Data",
                "RGPD - Reglamento (UE) 2016/679",
                "CCPA (California)",
                "ISO 27701 - Gestion de Privacidad",
            ],
            risk_level="critico",
            frequency="continuo",
        )

    # =========================================================================
    # SKILL 10: CYBERSECURITY
    # =========================================================================
    def _build_cybersecurity_skill(self) -> ComplianceSkill:
        return ComplianceSkill(
            skill_id="cybersecurity",
            name="Ciberseguridad y Proteccion de la Informacion",
            objective="Proteger la confidencialidad, integridad y disponibilidad de la informacion y los sistemas de la organizacion contra amenazas ciberneticas, garantizando la continuidad del negocio y el cumplimiento normativo.",
            methodology=[
                "Paso 1 - Evaluacion de Postura de Seguridad: Realizar un diagnostico del estado actual de ciberseguridad de la organizacion",
                "Paso 2 - Politicas y Normativas: Desarrollar y mantener politicas de ciberseguridad alineadas con ISO 27001 y NIST CSF",
                "Paso 3 - Control de Acceso: Implementar y monitorear controles de acceso basados en principios de minimo privilegio y segregacion de funciones",
                "Paso 4 - Proteccion de Activos: Clasificar la informacion y aplicar controles de seguridad proporcionales al nivel de criticidad",
                "Paso 5 - Deteccion de Amenazas: Operar sistemas de monitoreo, IDS/IPS y analisis de seguridad continuo",
                "Paso 6 - Respuesta a Incidentes: Detectar, contener, erradicar y recuperarse de incidentes de seguridad",
                "Paso 7 - Recuperacion: Restaurar sistemas y datos desde copias de seguridad verificadas",
                "Paso 8 - Concienciacion: Capacitar a todo el personal en ciberseguridad y simulacros de phishing",
                "Paso 9 - Revision Continua: Evaluar y mejorar continuamente la postura de seguridad",
            ],
            inputs=[
                "Inventario de activos de informacion y sistemas",
                "Politicas de seguridad existentes",
                "Resultados de escaneos de vulnerabilidades",
                "Logs de sistemas y redes",
                "Alertas de sistemas de deteccion de intrusiones",
                "Reportes de incidentes de seguridad",
                "Resultados de pruebas de penetracion",
                "Informes de auditoria de seguridad",
                "Normativa de ciberseguridad aplicable",
                "Inteligencia de amenazas externa",
            ],
            outputs=[
                "Politica de Ciberseguridad actualizada",
                "Inventario de activos clasificados",
                "Matriz de control de acceso actualizada",
                "Registros de monitoreo y alertas",
                "Reportes de incidentes de seguridad",
                "Plan de respuesta a incidentes actualizado",
                "Plan de continuidad del negocio (BCP/DRP)",
                "Dashboard de postura de seguridad",
                "Reportes de vulnerabilidades y remediacion",
            ],
            checklist=[
                "El inventario de activos esta actualizado",
                "La politica de ciberseguridad esta comunicada",
                "El control de acceso se rige por minimo privilegio",
                "La informacion esta clasificada y etiquetada",
                "Los sistemas de deteccion de intrusiones estan operativos",
                "Las vulnerabilidades se remedian dentro de los plazos definidos",
                "Las copias de seguridad se realizan y verifican periodicamente",
                "El plan de respuesta a incidentes esta documentado y probado",
                "El personal recibe capacitacion en ciberseguridad",
                "Los simulacros de phishing se realizan periodicamente",
                "Las pruebas de penetracion se realizan segun el plan",
                "Los incidentes se reportan y notifican segun la normativa",
                "El BCP/DRP se revisa y prueba al menos anualmente",
                "El MFA esta habilitado para sistemas criticos",
            ],
            kpis={
                "incidentes_detectados": "Numero de incidentes de seguridad detectados",
                "tiempo_respuesta": "Tiempo promedio de respuesta a incidentes",
                "tiempo_contencion": "Tiempo promedio de contencion de incidentes",
                "vulnerabilidades_abiertas": "Numero de vulnerabilidades criticas/altas abiertas",
                "tiempo_remediacion": "Dias promedio para remedian vulnerabilidades criticas",
                "phishing_click_rate": "% de empleados que clickean en simulacros de phishing",
                "capacitacion_seguridad": "% de personal capacitado en ciberseguridad",
                "backups_verificados": "% de backups verificados exitosamente",
                "acceso_mfa": "% de accesos criticos protegidos con MFA",
                "uptime_sistemas": "% de disponibilidad de sistemas criticos",
            },
            tools=[
                "Sistema de Gestion de Vulnerabilidades (VMS)",
                "Herramienta de Monitoreo de Seguridad (SIEM)",
                "Sistema de Deteccion de Intrusiones (IDS/IPS)",
                "Herramienta de Gestion de Acceso (IAM)",
                "Plataforma de Respuesta a Incidentes",
                "Herramienta de Simulacros de Phishing",
                "Software de Cifrado de Datos",
            ],
            regulatory_references=[
                "ISO/IEC 27001:2013 - ISMS",
                "NIST Cybersecurity Framework",
                "Ley 26.388 - Fraude Informatico",
                "Ley 25.326 - Proteccion de Datos Personales",
                "PCI DSS (si procesa pagos)",
                "SOC 2 Type II",
            ],
            risk_level="critico",
            frequency="continuo",
        )
