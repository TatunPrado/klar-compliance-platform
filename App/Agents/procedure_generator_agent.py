"""
Klar Compliance Platform - Procedure Generator Agent
Generates internal procedures (procurement, complaints, AML, etc.).
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import json
import uuid
from datetime import datetime

import google.generativeai as genai

from Shared.models import (
    ComplianceContext, ProcedureDocument, DocumentType
)
from Agents.base_agent import BaseComplianceAgent
from PromptLibrary.prompts import PromptLibrary
from Config.settings import ai_config


PROCEDURE_TYPES = [
    ("proc_compras", "Procedimiento de Compras y Adquisiciones"),
    ("proc_denuncias", "Procedimiento de Gestión de Denuncias"),
    ("proc_aml", "Procedimiento de Reporte AML/FT"),
    ("proc_dd_proveedores", "Procedimiento de Due Diligence a Proveedores"),
    ("proc_conflictos", "Procedimiento de Gestión de Conflictos de Interés"),
    ("proc_datos", "Procedimiento de Protección de Datos"),
    ("proc_incidentes", "Procedimiento de Respuesta a Incidentes"),
]


class ProcedureGeneratorAgent(BaseComplianceAgent):
    AGENT_NAME = "procedure_generator_agent"
    AGENT_DESCRIPTION = "Genera procedimientos internos de compliance detallados y operativos"
    REQUIRED_DEPENDENCIES = ["company", "risks", "policies"]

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
        risks = self.context.risks
        policies = self.context.policies
        knowledge = self.context.knowledge_context[:2000] if self.context.knowledge_context else ""

        procedures = []
        for proc_id, proc_title in PROCEDURE_TYPES:
            related_policies = self._get_related_policies(policies, proc_id)
            related_risks = self._get_related_risks(risks, proc_id)

            if self._model:
                proc = self._llm_procedure(company, proc_id, proc_title, related_policies, related_risks, knowledge)
            else:
                proc = self._fallback_procedure(company, proc_id, proc_title, related_policies, related_risks)

            if proc:
                procedures.append(proc)

        self.context.procedures = procedures

    def produce_output(self):
        self.context.shared_knowledge["procedures_generated"] = len(self.context.procedures)
        self.context.shared_knowledge["procedure_types"] = [
            p.tipo for p in self.context.procedures
        ]

    def _get_related_policies(self, policies, proc_id) -> str:
        policy_map = {
            "proc_compras": ["politica_dd_proveedores", "politica_anticorrupcion"],
            "proc_denuncias": ["politica_canales_denuncias"],
            "proc_aml": ["politica_lavado_activos"],
            "proc_dd_proveedores": ["politica_dd_proveedores"],
            "proc_conflictos": ["politica_conflictos_intereses"],
            "proc_datos": ["politica_proteccion_datos"],
            "proc_incidentes": ["politica_proteccion_datos", "politica_canales_denuncias"],
        }
        relevant_types = policy_map.get(proc_id, [])
        relevant = [p for p in policies if p.tipo in relevant_types]

        return json.dumps([{
            "titulo": p.titulo,
            "tipo": p.tipo,
            "contenido_preview": p.contenido[:500]
        } for p in relevant], ensure_ascii=False, indent=2) if relevant else "No hay políticas relacionadas aún."

    def _get_related_risks(self, risks, proc_id) -> str:
        risk_map = {
            "proc_compras": ["Corrupción", "Terceros", "Fraude"],
            "proc_denuncias": ["RRHH", "Controles Internos"],
            "proc_aml": ["Lavado de Activos"],
            "proc_dd_proveedores": ["Terceros", "Lavado de Activos"],
            "proc_conflictos": ["Gobernanza", "RRHH"],
            "proc_datos": ["Protección de Datos"],
            "proc_incidentes": ["Ciberseguridad", "Protección de Datos"],
        }
        relevant_cats = risk_map.get(proc_id, [])
        relevant = [r for r in risks if r.categoria in relevant_cats]

        return json.dumps([{
            "risk_id": r.risk_id,
            "descripcion": r.descripcion,
            "riesgo_residual": r.riesgo_residual,
            "controles_sugeridos": r.controles_sugeridos,
        } for r in relevant[:8]], ensure_ascii=False, indent=2) if relevant else "Sin riesgos específicos identificados."

    def _llm_procedure(self, company, proc_id, proc_title, related_policies, related_risks, knowledge) -> ProcedureDocument:
        try:
            prompts = self._prompt_lib.build_prompt(
                "procedure_generator",
                razon_social=company.razon_social,
                industria=company.industria,
                tamano=company.tamano,
                empleados=str(company.empleados),
                jurisdiccion=company.jurisdiccion,
                procedure_type=proc_title,
                related_policies=related_policies[:2000],
                related_risks=related_risks[:2000],
                knowledge_context=knowledge,
            )

            response = self._model.generate_content([
                prompts["system"],
                prompts["user"]
            ])

            return ProcedureDocument(
                procedure_id=f"PROC-{uuid.uuid4().hex[:8].upper()}",
                titulo=proc_title,
                tipo=proc_id,
                version="1.0",
                fecha_generacion=datetime.now().isoformat(),
                contenido=response.text,
                pasos=self._extract_steps(response.text),
                responsables=self._extract_responsibles(response.text),
                evidencia_requerida=self._extract_evidence(response.text),
            )

        except Exception as e:
            self.add_warning(f"LLM no disponible para {proc_title}: {str(e)}")
            return self._fallback_procedure(company, proc_id, proc_title, related_policies, related_risks)

    def _fallback_procedure(self, company, proc_id, proc_title, related_policies, related_risks) -> ProcedureDocument:
        builders = {
            "proc_compras": self._build_proc_compras,
            "proc_denuncias": self._build_proc_denuncias,
            "proc_aml": self._build_proc_aml,
            "proc_dd_proveedores": self._build_proc_dd_proveedores,
            "proc_conflictos": self._build_proc_conflictos,
            "proc_datos": self._build_proc_datos,
            "proc_incidentes": self._build_proc_incidentes,
        }
        builder = builders.get(proc_id, self._build_generic)
        content = builder(company)

        return ProcedureDocument(
            procedure_id=f"PROC-{uuid.uuid4().hex[:8].upper()}",
            titulo=proc_title,
            tipo=proc_id,
            version="1.0",
            fecha_generacion=datetime.now().isoformat(),
            contenido=content,
            pasos=self._extract_steps(content),
            responsables=["Compliance Officer", "Gerencia"],
            evidencia_requerida=["Acta de aprobación", "Registros de implementación"],
        )

    def _build_proc_compras(self, c):
        return f"""PROCEDIMIENTO DE COMPRAS Y ADQUISICIONES
Empresa: {c.razon_social}

1. OBJETIVO
Asegurar que todas las compras se realicen de forma transparente, competitiva y conforme a la normativa anticorrupción.

2. ALCANCE
Todas las adquisiciones de bienes, servicios y obras por valor superior a ${self._threshold(c)} ARS.

3. RESPONSABLES
- Solicitante: inicia la necesidad de compra
- Jefe de Área: aprueba la solicitud
- Departamento de Compras: gestiona el proceso
- Compliance Officer: supervisa el cumplimiento
- Dirección: autoriza compras de alto valor

4. PROCEDIMIENTO

PASO 1: IDENTIFICACIÓN DE NECESIDAD
4.1.1 El área solicitante completa el Formulario de Solicitud de Compra.
4.1.2 Se especifica: descripción, cantidad, presupuesto estimado, urgencia.

PASO 2: VERIFICACIÓN PRESUPUESTARIA
4.2.1 Finanzas verifica la disponibilidad presupuestaria.
4.2.2 Si no hay presupuesto, se canaliza a aprobación especial.

PASO 3: SELECCIÓN DE PROVEEDORES
4.3.1 Se identifican al menos 3 proveedores elegibles.
4.3.2 Para cada proveedor se realiza verificación básica (habilitaciones, estado).
4.3.3 Se solicitan cotizaciones formalmente.

PASO 4: EVALUACIÓN Y ADJUDICACIÓN
4.4.1 Se evalúa: precio, calidad, plazo, condiciones.
4.4.2 La adjudicación se documenta con Acta de Adjudicación.
4.4.3 Para compras > ${self._high_threshold(c)} ARS: conformación de comisión evaluadora.

PASO 5: DUE DILIGENCE A PROVEEDOR GANADOR
4.5.1 Se realiza Due Diligence al proveedor seleccionado.
4.5.2 Verificación: antecedentes, listas internacionales, situación fiscal.
4.5.3 Si hay hallazgos negativos: se evalúa el siguiente mejor postor.

PASO 6: CONTRATACIÓN Y PAGO
4.6.1 Se formaliza con contrato/orden de compra.
4.6.2 El pago requiere: factura, remito, conformidad del área.
4.6.3 Conciliación triple: OC - Remito - Factura.

5. CONTROLES
5.1 Segregación de funciones: solicitante ≠ adjudicador ≠ pagador.
5.2 Auditoría de muestras al 10% de compras mensuales.
5.3 Reporte trimestral de compras a Compliance.

6. EVIDENCIA
- Formularios de solicitud
- Cotizaciones recibidas
- Actas de adjudicación
- Due Diligence de proveedores
- Contratos/órdenes de compra
- Facturas y conciliaciones

7. FRECUENCIA
- Operativo: continuo
- Auditoría: trimestral
- Revisión del procedimiento: anual

8. REFERENCIAS NORMATIVAS
- Ley 27401 (anticorrupción)
- Ley 19550 (sociedades)
- ISO 37001

Fecha: {datetime.now().strftime('%d/%m/%Y')} | Versión: 1.0"""

    def _build_proc_denuncias(self, c):
        return f"""PROCEDIMIENTO DE GESTIÓN DE DENUNCIAS
Empresa: {c.razon_social}

1. OBJETIVO
Establecer un proceso estandarizado para recibir, evaluar, investigar y resolver denuncias de irregularidades.

2. ALCANCE
Empleados, proveedores, clientes, accionistas y cualquier tercero.

3. RESPONSABLES
- Compliance Officer: gestor principal
- Equipo de Investigación: conformado según la denuncia
- Dirección: escalamiento de casos críticos

4. PROCEDIMIENTO

PASO 1: RECEPCIÓN
4.1.1 Recepción por cualquiera de los canales (email, teléfono, web, presencial).
4.1.2 Registro en Sistema de Gestión de Denuncias.
4.1.3 Asignación de número de expediente.
4.1.4 Confirmación de recepción al denunciante (si aplica).

PASO 2: EVALUACIÓN PRELIMINAR (48 horas)
4.2.1 Clasificación: Anónima / Identificada.
4.2.2 Evaluación de credibilidad y gravedad.
4.2.3 Clasificación por tipo: Corrupción, Fraude, AML, RRHH, Otros.
4.2.4 Decisión: Investigar / Archivar / Derivar.

PASO 3: INVESTIGACIÓN (hasta 60 días hábiles)
4.3.1 Designación del investigador (independencia garantizada).
4.3.2 Plan de investigación: alcance, fuentes, plazos.
4.3.3 Recolección de evidencia: documentos, entrevistas, sistemas.
4.3.4 Análisis y determinación de hechos.
4.3.5 Informe de investigación.

PASO 4: RESOLUCIÓN (10 días hábiles tras informe)
4.4.1 Evaluación de hallazgos por Compliance Officer.
4.4.2 Recomendaciones: acciones disciplinarias, legales, correctivas.
4.4.3 Aprobación de la Dirección (para sanciones).
4.4.4 Implementación de acciones correctivas.

PASO 5: COMUNICACIÓN
4.5.1 Al denunciante (si aplica): resultado general.
4.5.2 A los afectados: notificación formal.
4.5.3 A autoridades: si hay obligación legal.

PASO 6: SEGUIMIENTO
4.6.1 Verificación de implementación de acciones.
4.6.2 Monitoreo de 90 días post-resolución.
4.6.3 Actualización del registro.

5. PLAZOS
- Recepción a registro: 24 horas
- Evaluación preliminar: 48 horas
- Investigación: hasta 60 días hábiles
- Resolución: 10 días hábiles tras informe
- Seguimiento: 90 días

6. PROTECCIÓN DEL DENUNCIANTE
- Confidencialidad absoluta
- Prohibición de represalias
- Presunción de buena fe
- Registro aislado de la denuncia

7. EVIDENCIA
- Registro de denuncias
- Actas de evaluación preliminar
- Planes e informes de investigación
- Actas de resolución
- Registros de seguimiento

Fecha: {datetime.now().strftime('%d/%m/%Y')} | Versión: 1.0"""

    def _build_proc_aml(self, c):
        return f"""PROCEDIMIENTO DE REPORTE AML/FT
Empresa: {c.razon_social}

1. OBJETIVO
Cumplir con las obligaciones de reporte de operaciones sospechosas ante la UIF y ARCA.

2. ALCANCE
Todas las transacciones y operaciones de la empresa.

3. RESPONSABLES
- Oficial de Cumplimiento AML: detección y reporte
- Compliance Officer: supervisión
- Dirección: autorización de reportes

4. PROCEDIMIENTO

PASO 1: IDENTIFICACIÓN DE SEÑALES DE ALERTA
4.1.1 Monitoreo continuo de transacciones.
4.1.2 Señales de alerta: pagos inusuales, estructuración, clientes de alto riesgo, PEPs.
4.1.3 Registro de la señal de alerta en el sistema.

PASO 2: ANÁLISIS Y DILIGENCIA (48 horas)
4.2.1 Análisis de la transacción o relación.
4.2.2 Verificación de antecedentes del cliente.
4.2.3 Consulta a listas internacionales (OFAC, ONU, UE).
4.2.4 Documentación del análisis.

PASO 3: DECISIÓN DE REPORTE
4.3.1 El Oficial de Cumplimiento decide si hay indicios razonables.
4.3.2 Si SÍ: se prepara la Declaración Jurada de Operación Sospechosa.
4.3.3 Si NO: se registra la decisión y el fundamento.

PASO 4: ENVÍO DEL REPORTE
4.4.1 Compleción del formulario de la UIF.
4.4.2 Aprobación del Compliance Officer.
4.4.3 Envío electrónico a UIF dentro de los plazos legales.
4.4.4 Resguardo del comprobante de recepción.

PASO 5: SECRETO BANCARIO / PROFESIONAL
4.5.1 Prohibición absoluta de alertar al investigado.
4.5.2 Solo acceso al expediente a personas autorizadas.
4.5.3 Registro confidencial.

6. REPORTES OBLIGATORIOS
6.1 Operaciones Sospechosas (DDJJ): dentro de los plazos de la UIF.
6.2 Operaciones en Efectivo: reporte automático.
6.3 Transferencias Internacionales: documentación completa.

7. SANCIONES POR INCUMPLIMIENTO
- Multas de la UIF
- Responsabilidad penal
- Sanciones internas hasta el despido

8. EVIDENCIA
- Registros de señales de alerta
- Análisis de diligencia
- DDJJ de Operación Sospechosa
- Comprobantes de envío
- Registros de capacitación AML

Fecha: {datetime.now().strftime('%d/%m/%Y')} | Versión: 1.0"""

    def _build_proc_dd_proveedores(self, c):
        return f"""PROCEDIMIENTO DE DUE DILIGENCE A PROVEEDORES
Empresa: {c.razon_social}

1. OBJETIVO
Realizar evaluaciones de debida diligencia antes de establecer o renovar relaciones con proveedores.

2. ALCANCE
Todos los proveedores, contratistas y agentes comerciales.

3. NIVELES
3.1 Básico: todos - verificación documental.
3.2 Estándar: contratos > ${self._threshold(c)} ARS - verificación profunda.
3.3 Reforzado: áreas sensibles - investigación completa.

4. PROCEDIMIENTO

PASO 1: IDENTIFICACIÓN DEL PROVEEDOR
4.1.1 Registro de datos: Razon social, CUIT, actividad, representantes.
4.1.2 Clasificación del nivel de DD requerido.

PASO 2: RECOLECCIÓN DE DOCUMENTACIÓN
4.2.1 Habilitaciones legales (inscripción AFIP, IVA, Ganancias).
4.2.2 Estatuto social y poderes.
4.2.3 Estados contables (si aplica).
4.2.4 Certificados de cumpliance anteriores (si existen).

PASO 3: VERIFICACIONES
4.3.1 Lista de proveedores habilitados AFIP.
4.3.2 Verificación de antecedentes en BCRA.
4.3.3 Consulta a listas internacionales (OFAC, ONU, UE, UK OFSI).
4.3.4 Búsqueda de antecedentes penales del representante legal.
4.3.5 Verificación de existencia real del proveedor.

PASO 4: EVALUACIÓN DE RIESGO
4.4.1 Clasificación: Alto / Medio / Bajo riesgo.
4.4.2 Factores: jurisdicción, tipo de servicio, volumen, relación con sectores sensibles.

PASO 5: APROBACIÓN
4.5.1 Bajo riesgo: aprobación automática por Compliance.
4.5.2 Medio riesgo: aprobación del Compliance Officer.
4.5.3 Alto riesgo: aprobación de la Dirección.

PASO 6: MONITOREO CONTINUO
4.6.1 Renovación de DD cada: Alto (1 año), Medio (2 años), Básico (3 años).
4.6.2 Alertas de cambios en listas internacionales.
4.6.3 Renovación obligatoria de documentación.

5. EVIDENCIA
- Formularios de DD
- Documentación recopilada
- Reportes de verificación
- Actas de aprobación
- Registros de monitoreo

Fecha: {datetime.now().strftime('%d/%m/%Y')} | Versión: 1.0"""

    def _build_proc_conflictos(self, c):
        return f"""PROCEDIMIENTO DE GESTIÓN DE CONFLICTOS DE INTERÉS
Empresa: {c.razon_social}

1. OBJETIVO
Identificar, prevenir y gestionar situaciones de conflicto de interés.

2. ALCANCE
Todos los empleados, directivos y contratistas clave.

3. PROCEDIMIENTO

PASO 1: DECLARACIÓN ANUAL
4.1.1 Formulario de Declaración de Intereses (enero de cada año).
4.1.2 Declaración de participación en otras empresas.
4.1.3 Declaración de relaciones familiares con terceros.

PASO 2: DECLARACIÓN INMEDIATA
4.2.1 Obligación de declarar cuando surja un nuevo conflicto.
4.2.2 Plazo: 48 horas desde que toma conocimiento.

PASO 3: EVALUACIÓN
4.3.1 El Compliance Officer evalúa la declaración.
4.3.2 Determina: conflicto real / potencial / sin conflicto.

PASO 4: MEDIDAS
4.4.1 Aislamiento de la decisión.
4.4.2 Rotación del empleado.
4.4.3 Supervisión adicional.
4.4.4 Reasignación de funciones.

5. REGISTRO
Registro confidencial de todas las declaraciones y decisiones.

Fecha: {datetime.now().strftime('%d/%m/%Y')} | Versión: 1.0"""

    def _build_proc_datos(self, c):
        return f"""PROCEDIMIENTO DE PROTECCIÓN DE DATOS PERSONALES
Empresa: {c.razon_social}

1. OBJETIVO
Proteger los datos personales conforme a la Ley 25326.

2. ALCANCE
Todos los datos personales procesados.

3. PROCEDIMIENTO

PASO 1: REGISTRO DE BASES DE DATOS
4.1.1 Inventario de todas las bases de datos con datos personales.
4.1.2 Identificación de categorías de datos y titulares.

PASO 2: OBTENCIÓN DE CONSENTIMIENTO
4.2.1 Formulario de consentimiento informado.
4.2.2 Registro de la fecha y alcance del consentimiento.

PASO 3: PROCESAMIENTO SEGURO
4.3.1 Acceso restringido por roles.
4.3.2 Encriptación de datos sensibles.
4.3.3 Registro de auditoría.

PASO 4: RESPUESTA A DERECHOS ARCO
4.4.1 Solicitud del titular.
4.4.2 Verificación de identidad.
4.4.3 Respuesta dentro de 10 días hábiles.

PASO 5: RESPUESTA A INCIDENTES
4.5.1 Notificación a la AAIP dentro de 72 horas.
4.5.2 Comunicación a los titulares afectados.

Fecha: {datetime.now().strftime('%d/%m/%Y')} | Versión: 1.0"""

    def _build_proc_incidentes(self, c):
        return f"""PROCEDIMIENTO DE RESPUESTA A INCIDENTES DE SEGURIDAD
Empresa: {c.razon_social}

1. OBJETIVO
Detectar, contener, erradicar y recuperarse de incidentes de seguridad de la información.

2. ALCANCE
Todos los sistemas de información y datos de la empresa.

3. PROCEDIMIENTO

PASO 1: DETECCIÓN Y REPORTES
4.1.1 Detección: alertas de SIEM, reportes de usuarios, hallazgos de auditoría.
4.1.2 Registro inmediato del incidente.

PASO 2: CLASIFICACIÓN
4.2.1 Crítico: afecta datos sensibles o servicios críticos.
4.2.2 Mayor: afecta operaciones de forma significativa.
4.2.3 Menor: afectación puntual sin impacto operativo.

PASO 3: CONTENCIÓN (0-4 horas)
4.3.1 Aíslar sistemas afectados.
4.3.2 Preservar evidencia.
4.3.3 Activar equipo de respuesta.

PASO 4: ERRADICACIÓN Y RECUPERACIÓN
4.4.1 Eliminar la causa raíz.
4.4.2 Restaurar sistemas desde backups verificados.
4.4.3 Monitoreo intensivo post-recuperación.

PASO 5: COMUNICACIÓN
4.5.1 Interna: Dirección, áreas afectadas.
4.5.2 Externa: AAIP, titulares, según gravedad.

PASO 6: LECCIONES APRENDIDAS
4.6.1 Análisis post-mortem.
4.6.2 Actualización de controles.

Fecha: {datetime.now().strftime('%d/%m/%Y')} | Versión: 1.0"""

    def _build_generic(self, c):
        return f"""PROCEDIMIENTO GENERAL
Empresa: {c.razon_social}

1. OBJETIVO
Establecer un proceso operativo estándar conforme a las políticas de compliance.

2. RESPONSABLES
- Compliance Officer: supervisión
- Gerentes de Área: implementación
- Empleados: cumplimiento

3. PROCEDIMIENTO
4.1 Inicio del proceso con solicitud formal.
4.2 Evaluación de requisitos y riesgos.
4.3 Ejecución con controles documentados.
4.4 Revisión y aprobación.
4.5 Cierre y registro de evidencia.

4. EVIDENCIA
- Formularios de registro
- Actas de reuniones
- Reportes periódicos
- Auditorías de cumplimiento

Fecha: {datetime.now().strftime('%d/%m/%Y')} | Versión: 1.0"""

    def _threshold(self, company) -> str:
        if company.facturacion_anual > 500_000_000:
            return "500,000"
        return "100,000"

    def _high_threshold(self, company) -> str:
        if company.facturacion_anual > 500_000_000:
            return "2,000,000"
        return "500,000"

    def _extract_steps(self, content: str) -> list:
        import re
        steps = re.findall(r'PASO\s+(\d+):\s*(.+)', content)
        return [f"Paso {num}: {desc}" for num, desc in steps]

    def _extract_responsibles(self, content: str) -> list:
        import re
        resp_section = re.search(r'RESPONSABLES?(.*?)(?:\n\s*\n|\n\d+\.)', content, re.DOTALL)
        if resp_section:
            lines = [l.strip() for l in resp_section.group(1).split('\n') if l.strip() and l.strip().startswith('-')]
            return [l.lstrip('- ').strip() for l in lines]
        return ["Compliance Officer"]

    def _extract_evidence(self, content: str) -> list:
        import re
        ev_section = re.search(r'EVIDENCIA(.*?)(?:\n\s*\n|\n\d+\.)', content, re.DOTALL)
        if ev_section:
            lines = [l.strip() for l in ev_section.group(1).split('\n') if l.strip() and l.strip().startswith('-')]
            return [l.lstrip('- ').strip() for l in lines]
        return ["Registros del procedimiento"]

    def _get_output_summary(self) -> str:
        return f"Procedimientos generados: {len(self.context.procedures)}"
