"""
Klar Compliance Platform - Training Generator Agent
Generates courses, evaluations, questions, practical cases.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import json
import uuid
from datetime import datetime

import google.generativeai as genai

from Shared.models import (
    ComplianceContext, CourseModule, DocumentType
)
from Agents.base_agent import BaseComplianceAgent
from PromptLibrary.prompts import PromptLibrary
from Config.settings import ai_config


TRAINING_MODULES = [
    ("cap_anticorrupcion", "Prevención de Corrupción y Soborno", "Todos los empleados"),
    ("cap_aml", "Prevención de Lavado de Activos", "Empleados de finanzas y comercio"),
    ("cap_datos", "Protección de Datos Personales", "Todos los empleados"),
    ("cap_conflictos", "Gestión de Conflictos de Interés", "Directivos y gerentes"),
    ("cap_denuncias", "Canal de Denuncias y Protección al Denunciante", "Todos los empleados"),
    ("cap_proveedores", "Due Diligence a Proveedores", "Compras y legal"),
    ("cap_etic", "Código de Ética - Compromiso y Valores", "Todos los empleados"),
]


class TrainingGeneratorAgent(BaseComplianceAgent):
    AGENT_NAME = "training_generator_agent"
    AGENT_DESCRIPTION = "Genera cursos de capacitación, evaluaciones, preguntas y casos prácticos"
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
        code_ethics = self.context.code_of_ethics
        risks = self.context.risks

        policies_summary = self._policies_summary(policies)
        code_ethics_summary = self._code_ethics_summary(code_ethics)
        relevant_risks = self._relevant_risks_summary(risks)

        courses = []
        for course_id, course_title, audience in TRAINING_MODULES:
            if self._model:
                course = self._llm_course(
                    company, course_id, course_title, audience,
                    policies_summary, code_ethics_summary, relevant_risks
                )
            else:
                course = self._fallback_course(
                    company, course_id, course_title, audience,
                    policies_summary, code_ethics_summary, relevant_risks
                )
            if course:
                courses.append(course)

        self.context.courses = courses

    def produce_output(self):
        self.context.shared_knowledge["courses_generated"] = len(self.context.courses)
        self.context.shared_knowledge["course_titles"] = [
            c.titulo for c in self.context.courses
        ]

    def _policies_summary(self, policies) -> str:
        if not policies:
            return "Políticas pendientes de generación."
        return json.dumps([
            {"titulo": p.titulo, "tipo": p.tipo}
            for p in policies
        ], ensure_ascii=False, indent=2)

    def _code_ethics_summary(self, code_ethics) -> str:
        if not code_ethics:
            return "Código de Ética pendiente de generación."
        return code_ethics.contenido[:1000] + "..."

    def _relevant_risks_summary(self, risks) -> str:
        if not risks:
            return "Sin riesgos identificados."
        sorted_risks = sorted(risks, key=lambda r: r.riesgo_residual, reverse=True)[:10]
        return json.dumps([
            {"descripcion": r.descripcion, "categoria": r.categoria, "riesgo_residual": r.riesgo_residual}
            for r in sorted_risks
        ], ensure_ascii=False, indent=2)

    def _llm_course(self, company, course_id, course_title, audience, policies_summary, code_ethics_summary, relevant_risks) -> CourseModule:
        try:
            prompts = self._prompt_lib.build_prompt(
                "training_generator",
                razon_social=company.razon_social,
                industria=company.industria,
                tamano=company.tamano,
                empleados=str(company.empleados),
                target_audience=audience,
                policies_summary=policies_summary[:2000],
                code_of_ethics_summary=code_ethics_summary[:1000],
                relevant_risks=relevant_risks[:1500],
                training_topic=course_title,
            )

            response = self._model.generate_content([
                prompts["system"],
                prompts["user"]
            ])

            return CourseModule(
                course_id=f"COURSE-{uuid.uuid4().hex[:8].upper()}",
                titulo=course_title,
                descripcion=f"Capacitación en compliance para {audience}",
                duracion_minutos=60,
                objetivos=[f"Comprender los fundamentos de {course_title.lower()}",
                          f"Identificar señales de alerta y obligaciones",
                          f"Aplicar procedimientos en situaciones reales"],
                contenido=response.text,
                evaluacion=self._generate_evaluation(course_title, company),
                certificado_template=f"Certificado de Capacitación en {course_title}",
            )

        except Exception as e:
            self.add_warning(f"LLM no disponible para {course_title}: {str(e)}")
            return self._fallback_course(company, course_id, course_title, audience, policies_summary, code_ethics_summary, relevant_risks)

    def _fallback_course(self, company, course_id, course_title, audience, policies_summary, code_ethics_summary, relevant_risks) -> CourseModule:
        content = self._build_course_content(company, course_title, audience)
        evaluation = self._generate_evaluation(course_title, company)

        return CourseModule(
            course_id=f"COURSE-{uuid.uuid4().hex[:8].upper()}",
            titulo=course_title,
            descripcion=f"Capacitación en compliance para {audience}",
            duracion_minutos=60,
            objetivos=[
                f"Comprender los fundamentos de {course_title.lower()}",
                f"Identificar señales de alerta y obligaciones",
                f"Aplicar procedimientos en situaciones reales",
            ],
            contenido=content,
            evaluacion=evaluation,
            certificado_template=f"Certificado de Capacitación en {course_title}",
        )

    def _build_course_content(self, company, course_title, audience):
        return f"""MÓDULO DE CAPACITACIÓN: {course_title.upper()}
Empresa: {company.razon_social}
Público Objetivo: {audience}

═══════════════════════════════════════════════════════════════
SECCIÓN 1: INTRODUCCIÓN
═══════════════════════════════════════════════════════════════

Objetivos de Aprendizaje:
1. Comprender la importancia del compliance en {company.industria}
2. Conocer la normativa aplicable en {company.jurisdiccion}
3. Identificar situaciones de riesgo en el día a día
4. Saber cómo actuar ante sospechas de irregularidades

Contenido:
{company.razon_social} se compromete con el cumplimiento normativo y la ética empresarial.
Esta capacitación es obligatoria para {audience}.

═══════════════════════════════════════════════════════════════
SECCIÓN 2: FUNDAMENTOS NORMATIVOS
═══════════════════════════════════════════════════════════════

2.1 Marco Legal Aplicable
- Ley 27401: Responsabilidad Penal Empresaria
- ISO 37301: Sistema de Gestión de Compliance
- Ley 25326: Protección de Datos Personales
- Ley 25246: Prevención de Lavado de Activos

2.2 ¿Por qué es importante?
- Responsabilidad personal del empleado
- Responsabilidad penal de la empresa
- Multas y sanciones
- Reputación e imagen corporativa

═══════════════════════════════════════════════════════════════
SECCIÓN 3: CASOS PRÁCTICOS
═══════════════════════════════════════════════════════════════

CASO 1: El proveedor sospechoso
Un proveedor ofrece un descuento del 30% solo si se paga en efectivo y sin factura.
→ ¿Qué debemos hacer?

CASO 2: El regalo excesivo
Un cliente ofrece una cena de lujo y un viaje a un funcionario de la empresa.
→ ¿Es aceptable? ¿Cómo debemos responder?

CASO 3: La denuncia anónima
Un empleado reporta por el canal de denuncias que un gerente está desviando fondos.
→ ¿Cómo procesamos esta denuncia?

CASO 4: Datos personales
Se solicita acceder a los datos de todos los clientes para una campaña de marketing.
→ ¿Es legal? ¿Qué debemos verificar?

═══════════════════════════════════════════════════════════════
SECCIÓN 4: PROCEDIMIENTOS CLAVE
═══════════════════════════════════════════════════════════════

4.1 ¿Qué hacer si detecto una irregularidad?
1. No participar en la actividad irregular.
2. Documentar lo observado.
3. Reportar al Compliance Officer o por canal de denuncias.
4. Cooperar con la investigación.

4.2 Canal de Denuncias
- Email: denuncias@[empresa].com
- Teléfono: [número]
- Web: [URL]
- Confidencialidad garantizada.

═══════════════════════════════════════════════════════════════
SECCIÓN 5: EVALUACIÓN
═══════════════════════════════════════════════════════════════

Para aprobar esta capacitación, debe obtener al menos 70% de respuestas correctas.

Fecha de generación: {datetime.now().strftime('%d/%m/%Y')}
Empresa: {company.razon_social}"""

    def _generate_evaluation(self, course_title, company) -> dict:
        questions = self._get_questions_for_topic(course_title, company)
        return {
            "tipo": "multiple_choice",
            "preguntas": questions,
            "puntaje_minimo": 70,
            "intentos_maximos": 3,
            "tiempo_limite_minutos": 15,
        }

    def _get_questions_for_topic(self, course_title, company) -> list:
        if "anticorrupción" in course_title.lower() or "corrupción" in course_title.lower():
            return [
                {"pregunta": "¿Qué es el soborno según la Ley 27401?",
                 "opciones": ["Un regalo de cortesía", "Un pago o beneficio indebido a un funcionario", "Un descuento comercial", "Una contribución política"],
                 "respuesta_correcta": 1},
                {"pregunta": "¿Cuál es la pena máxima por soborno activo?",
                 "opciones": ["1 año de prisión", "3 a 6 años de prisión", "Multas leves", "No hay pena"],
                 "respuesta_correcta": 1},
                {"pregunta": "¿Qué es un pago facilitario?",
                 "opciones": ["Un pago para agilizar trámites legales", "Un pequeño pago para acelerar un trámite rutinario", "Un soborno a un directivo", "Una comisión por ventas"],
                 "respuesta_correcta": 1},
                {"pregunta": "¿A quién debo reportar si sospecho de corrupción?",
                 "opciones": ["Al jefe directo", "Al Compliance Officer o canal de denuncias", "A un colega de confianza", "No hay necesidad de reportar"],
                 "respuesta_correcta": 1},
                {"pregunta": "¿Es permitido ofrecer regalos a funcionarios públicos?",
                 "opciones": ["Sí, siempre", "Solo en efectivo", "Solo artículos simbólicos de bajo valor", "Depende del cargo"],
                 "respuesta_correcta": 2},
                {"pregunta": "¿Qué debe hacer si un proveedor le ofrece un beneficio personal?",
                 "opciones": ["Aceptar si es modesto", "Rechazar y reportar", "Pedir más información", "Ignorar"],
                 "respuesta_correcta": 1},
                {"pregunta": "¿La Ley 27401 aplica solo a empresas públicas?",
                 "opciones": ["Sí", "No, aplica a todas las empresas", "Solo a empresas con más de 100 empleados", "Solo a empresas estatales"],
                 "respuesta_correcta": 1},
                {"pregunta": "¿Qué es la debida diligencia a proveedores?",
                 "opciones": ["Un proceso de compra rápido", "Una evaluación de riesgos antes de contratar", "Una auditoría contable", "Un trámite aduanero"],
                 "respuesta_correcta": 1},
                {"pregunta": "¿Quién es responsable del cumplimiento anticorrupción en la empresa?",
                 "opciones": ["Solo el directorio", "Solo Compliance Officer", "Todos los empleados", "Solo Legal"],
                 "respuesta_correcta": 2},
                {"pregunta": "¿Cuál es la consecuencia de no reportar una sospecha de corrupción?",
                 "opciones": ["Ninguna", "Posible responsabilidad solidaria", "Solo una advertencia", "Se pierde el bonus"],
                 "respuesta_correcta": 1},
            ]
        elif "aml" in course_title.lower() or "lavado" in course_title.lower():
            return [
                {"pregunta": "¿Qué es el lavado de activos?",
                 "opciones": ["Transferir dinero entre cuentas", "Ocultar el origen ilícito de fondos", "Hacer depósitos bancarios", "Invertir en bienes"],
                 "respuesta_correcta": 1},
                {"pregunta": "¿Qué es un reporte de operación sospechosa?",
                 "opciones": ["Un reclamo de clientes", "Una declaración a la UIF sobre transacciones sospechosas", "Un reporte financiero interno", "Una denuncia policial"],
                 "respuesta_correcta": 1},
                {"pregunta": "¿Qué es KYC (Know Your Client)?",
                 "opciones": ["Un software contable", "Un proceso de identificación del cliente", "Un tipo de préstamo", "Una auditoría"],
                 "respuesta_correcta": 1},
                {"pregunta": "¿Qué hacer si detecto una transacción sospechosa?",
                 "opciones": ["Ignorarla", "Reportarla al oficial de cumplimiento", "Pedir explicación al cliente", "Transferir la cuenta"],
                 "respuesta_correcta": 1},
                {"pregunta": "¿Qué es el smurfing o estructuración?",
                 "opciones": ["Un tipo de fraude", "Dividir transacciones para evadir reportes", "Una estrategia de inversión", "Un error bancario"],
                 "respuesta_correcta": 1},
                {"pregunta": "¿Quién regula la prevención de lavado de activos en Argentina?",
                 "opciones": ["BCRA", "UIF", "AFIP", "CNV"],
                 "respuesta_correcta": 1},
                {"pregunta": "¿Qué son los PEPs?",
                 "opciones": ["Personas Expuestas Políticamente", "Proveedores Externos de Pagos", "Plataformas Electrónicas de Pago", "Programas de Evaluación de Proveedores"],
                 "respuesta_correcta": 0},
                {"pregunta": "¿Cuál es la pena por no reportar operaciones sospechosas?",
                 "opciones": ["Solo amonestación", "Multa y posible prisión", "No hay pena", "Solo despido"],
                 "respuesta_correcta": 1},
                {"pregunta": "¿Qué documentos se requieren para KYC?",
                 "opciones": ["Solo DNI", "DNI, CUIT, estados financieros", "Solo teléfono", "Ninguno"],
                 "respuesta_correcta": 1},
                {"pregunta": "¿Cada cuánto se debe actualizar la información KYC?",
                 "opciones": ["Nunca", "Según nivel de riesgo del cliente", "Solo cuando hay reclamo", "Cada 5 años fijos"],
                 "respuesta_correcta": 1},
            ]
        elif "datos" in course_title.lower():
            return [
                {"pregunta": "¿Qué son los datos personales según la Ley 25326?",
                 "opciones": ["Solo el nombre", "Información que identifica a una persona", "Solo el DNI", "Datos financieros únicamente"],
                 "respuesta_correcta": 1},
                {"pregunta": "¿Qué significa ARCO?",
                 "opciones": ["Acceso, Rectificación, Cancelación y Oposición", "Administración, Registro, Control y Operación", "Almacén, Resguardo, Copia y Organización", "Análisis, Reporte, Certificación y Oferta"],
                 "respuesta_correcta": 0},
                {"pregunta": "¿Cuánto tiempo tiene la empresa para responder derechos ARCO?",
                 "opciones": ["30 días", "10 días hábiles", "72 horas", "60 días"],
                 "respuesta_correcta": 1},
                {"pregunta": "¿Qué es el consentimiento informado?",
                 "opciones": ["Un contrato laboral", "Autorización del titular para procesar sus datos", "Un informe de riesgos", "Una auditoría"],
                 "respuesta_correcta": 1},
                {"pregunta": "¿Se pueden compartir datos sin autorización del titular?",
                 "opciones": ["Sí, siempre", "Solo con empresas del grupo", "No, salvo excepciones legales", "Solo con consentimiento del jefe"],
                 "respuesta_correcta": 2},
                {"pregunta": "¿Qué hacer ante un incidente de datos personales?",
                 "opciones": ["Ignorarlo", "Notificar a la AAIP en 72 horas", "Esperar un mes", "Solo informar al jefe"],
                 "respuesta_correcta": 1},
                {"pregunta": "¿Los datos sensibles requieren autorización especial?",
                 "opciones": ["No", "Sí, consentimiento expreso", "Solo si son más de 1000", "Depende del tamaño de la empresa"],
                 "respuesta_correcta": 1},
                {"pregunta": "¿Qué es la encriptación de datos?",
                 "opciones": ["Borrar datos", "Proteger datos convirtiéndolos en código", "Compartir datos", "Crear copias"],
                 "respuesta_correcta": 1},
                {"pregunta": "¿Cuánto tiempo se deben conservar los datos personales?",
                 "opciones": ["Indefinidamente", "Solo el tiempo necesario para la finalidad", "5 años mínimo", "10 años máximo"],
                 "respuesta_correcta": 1},
                {"pregunta": "¿Quién es el responsable de datos?",
                 "opciones": ["El empleado", "El titular de la información", "La persona/empresa que decide sobre el tratamiento", "El gobierno"],
                 "respuesta_correcta": 2},
            ]
        else:
            return [
                {"pregunta": "¿Qué es compliance?",
                 "opciones": ["Un departamento contable", "El cumplimiento de normas y regulaciones", "Un tipo de auditoría", "Una función de RRHH"],
                 "respuesta_correcta": 1},
                {"pregunta": "¿Qué es el Código de Ética?",
                 "opciones": ["Un documento decorativo", "Un conjunto de principios que guían la conducta", "Un contrato laboral", "Un reglamento interno"],
                 "respuesta_correcta": 1},
                {"pregunta": "¿Qué es un canal de denuncias?",
                 "opciones": ["Un buzón de sugerencias", "Un medio seguro para reportar irregularidades", "Un chat con recursos humanos", "Una red social interna"],
                 "respuesta_correcta": 1},
                {"pregunta": "¿Qué es un conflicto de interés?",
                 "opciones": ["Un desacuerdo laboral", "Cuando intereses personales afectan decisiones profesionales", "Un problema salarial", "Un cambio de puesto"],
                 "respuesta_correcta": 1},
                {"pregunta": "¿Cuál es la consecuencia de no cumplir el Código de Ética?",
                 "opciones": ["Ninguna", "Sanciones disciplinarias hasta el despido", "Solo una advertencia verbal", "Se pierde un día de vacaciones"],
                 "respuesta_correcta": 1},
                {"pregunta": "¿Qué hacer si presencio una irregularidad?",
                 "opciones": ["Ignorarla", "Participar si es ordenado", "No participar y reportar", "Grabar y publicar en redes"],
                 "respuesta_correcta": 2},
                {"pregunta": "¿Todos los empleados deben capacitarse en compliance?",
                 "opciones": ["Solo los directivos", "Solo los de finanzas", "Sí, todos", "Solo los nuevos"],
                 "respuesta_correcta": 2},
                {"pregunta": "¿Qué es la presunción de buena fe?",
                 "opciones": ["Se presume que todos mienten", "Se presume que el denunciante actúa de buena fe", "No existe", "Solo aplica en juicio"],
                 "respuesta_correcta": 1},
                {"pregunta": "¿Con qué frecuencia se debe revisar el Código de Ética?",
                 "opciones": ["Nunca", "Cada 5 años", "Anualmente o ante cambios normativos", "Solo si hay denuncia"],
                 "respuesta_correcta": 2},
                {"pregunta": "¿Quién supervisa el cumplimiento del Código de Ética?",
                 "opciones": ["Nadie", "Todos los jefes", "El Compliance Officer", "Los clientes"],
                 "respuesta_correcta": 2},
            ]

    def _get_output_summary(self) -> str:
        return f"Cursos generados: {len(self.context.courses)}"
