"""
Klar Compliance Platform - Policy Generator Agent
Generates personalized policies based on company profile and risks.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import json
import uuid
from datetime import datetime

import google.generativeai as genai

from Shared.models import (
    ComplianceContext, PolicyDocument, DocumentType
)
from Agents.base_agent import BaseComplianceAgent
from PromptLibrary.prompts import PromptLibrary
from Config.settings import ai_config


POLICY_TYPES = [
    ("politica_anticorrupcion", "Política Anticorrupción y Antisoborno"),
    ("politica_conflictos_intereses", "Política de Conflictos de Intereses"),
    ("politica_regalos", "Política de Regalos y Hospitalidades"),
    ("politica_canales_denuncias", "Política de Canales de Denuncias"),
    ("politica_dd_proveedores", "Política de Due Diligence a Proveedores"),
    ("politica_proteccion_datos", "Política de Protección de Datos Personales"),
    ("politica_competencia", "Política de Competencia (Antitrust)"),
    ("politica_lavado_activos", "Política de Prevención de Lavado de Activos"),
]


class PolicyGeneratorAgent(BaseComplianceAgent):
    AGENT_NAME = "policy_generator_agent"
    AGENT_DESCRIPTION = "Genera políticas de compliance personalizadas basadas en perfil de empresa y riesgos"
    REQUIRED_DEPENDENCIES = ["company", "due_diligence", "risks"]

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
        code_ethics = self.context.code_of_ethics
        code_ethics_text = code_ethics.contenido if code_ethics else "Aún no generado."

        policies = []
        for policy_type_id, policy_title in POLICY_TYPES:
            risk_context = self._get_risks_for_policy(risks, policy_type_id)
            knowledge = self.context.knowledge_context[:2000] if self.context.knowledge_context else ""

            if self._model:
                policy = self._llm_policy(company, policy_type_id, policy_title, risk_context, knowledge, code_ethics_text)
            else:
                policy = self._fallback_policy(company, policy_type_id, policy_title, risk_context)

            if policy:
                policies.append(policy)

        self.context.policies = policies

    def produce_output(self):
        self.context.shared_knowledge["policies_generated"] = len(self.context.policies)
        self.context.shared_knowledge["policy_types"] = [
            p.tipo for p in self.context.policies
        ]

    def _get_risks_for_policy(self, risks, policy_type_id) -> str:
        risk_map = {
            "politica_anticorrupcion": ["Corrupción"],
            "politica_conflictos_intereses": ["Gobernanza"],
            "politica_regalos": ["Corrupción"],
            "politica_canales_denuncias": ["RRHH", "Controles Internos"],
            "politica_dd_proveedores": ["Terceros"],
            "politica_proteccion_datos": ["Protección de Datos"],
            "politica_competencia": ["Cumplimiento Normativo"],
            "politica_lavado_activos": ["Lavado de Activos"],
        }
        relevant_cats = risk_map.get(policy_type_id, [])
        relevant = [r for r in risks if r.categoria in relevant_cats]

        if not relevant:
            relevant = risks[:5]

        return json.dumps([
            {
                "descripcion": r.descripcion,
                "probabilidad": r.probabilidad,
                "impacto": r.impacto,
                "riesgo_residual": r.riesgo_residual,
                "normativa": r.normativa_relacionada,
            }
            for r in relevant[:10]
        ], ensure_ascii=False, indent=2)

    def _llm_policy(self, company, policy_type_id, policy_title, risk_context, knowledge, code_ethics) -> PolicyDocument:
        try:
            prompts = self._prompt_lib.build_prompt(
                "policy_generator",
                razon_social=company.razon_social,
                cuit=company.cuit,
                industria=company.industria,
                sector=company.sector,
                tamano=company.tamano,
                empleados=str(company.empleados),
                facturacion=str(company.facturacion_anual),
                jurisdiccion=company.jurisdiccion,
                clientes_tipo=company.clientes_tipo or "No especificado",
                proveedores_tipo=company.proveedores_tipo or "No especificado",
                policy_type=policy_title,
                risks_context=risk_context,
                knowledge_context=knowledge,
                code_of_ethics=code_ethics[:1500] if code_ethics else "Aún no generado.",
            )

            response = self._model.generate_content([
                prompts["system"],
                prompts["user"]
            ])

            return PolicyDocument(
                policy_id=f"POL-{uuid.uuid4().hex[:8].upper()}",
                titulo=policy_title,
                tipo=policy_type_id,
                version="1.0",
                fecha_generacion=datetime.now().isoformat(),
                contenido=response.text,
                personalizado=True,
                empresa_aplicable=company.razon_social,
                sector_aplicable=company.sector or company.industria,
                tags=[policy_type_id, company.industria, company.sector],
            )

        except Exception as e:
            self.add_warning(f"LLM no disponible para {policy_title}: {str(e)}")
            return self._fallback_policy(company, policy_type_id, policy_title, risk_context)

    def _fallback_policy(self, company, policy_type_id, policy_title, risk_context) -> PolicyDocument:
        policy_contents = {
            "politica_anticorrupcion": self._gen_anticorrupcion(company, risk_context),
            "politica_conflictos_intereses": self._gen_conflictos(company, risk_context),
            "politica_regalos": self._gen_regalos(company, risk_context),
            "politica_canales_denuncias": self._gen_denuncias(company, risk_context),
            "politica_dd_proveedores": self._gen_dd_proveedores(company, risk_context),
            "politica_proteccion_datos": self._gen_proteccion_datos(company, risk_context),
            "politica_competencia": self._gen_competencia(company, risk_context),
            "politica_lavado_activos": self._gen_aml(company, risk_context),
        }
        content = policy_contents.get(policy_type_id, self._gen_generic(company, policy_title))

        return PolicyDocument(
            policy_id=f"POL-{uuid.uuid4().hex[:8].upper()}",
            titulo=policy_title,
            tipo=policy_type_id,
            version="1.0",
            fecha_generacion=datetime.now().isoformat(),
            contenido=content,
            personalizado=True,
            empresa_aplicable=company.razon_social,
            sector_aplicable=company.sector or company.industria,
            tags=[policy_type_id, company.industria],
        )

    def _gen_anticorrupcion(self, c, risks):
        return f"""POLÍTICA ANTICORRUPCIÓN Y ANTISOBORNO
Empresa: {c.razon_social} - CUIT: {c.cuit}
Industria: {c.industria} | Jurisdicción: {c.jurisdiccion}

1. OBJETIVO
Establecer las normas y directrices para prevenir, detectar y sancionar actos de corrupción y soborno en todas las operaciones de {c.razon_social}.

2. ALCANCE
Esta política aplica a todos los empleados, directivos, representantes, proveedores y terceros que actúen en nombre de la empresa en {c.jurisdiccion} y jurisdicciones donde operemos.

3. DEFINICIONES
- Soborno: Ofrecer, prometer o entregar un beneficio indebido a un funcionario público o privado.
- Coima: Pago ilícito para obtener un favor o ventaja.
- Intermediario: Tercero que actúa en nombre de la empresa.

4. PROHIBICIONES
4.1 Queda estrictamente prohibido ofrecer, prometer, entregar o autorizar pagos, regalos, contribuciones o cualquier otro valor a funcionarios públicos o privados para:
  a) Obtener o retener negocios
  b) Influenciar decisiones
  c) Obtener ventajas indebidas

4.2 No se permiten pagos facilitarios (facilitation payments) bajo ninguna circunstancia.

5. EXCEPCIONES
5.1 Regalos simbólicos menores a ${self._gift_limit(c)} ARS, con previa aprobación del Compliance Officer.
5.2 Hospitalidades razonables en eventos de la industria, previa aprobación.

6. DILIGENCIA DEBIDA
Todos los proveedores, intermediarios y terceros serán sujetos a debida diligencia antes de establecer relaciones comerciales.

7. RESPONSABILIDADES
- Compliance Officer: Supervisar cumplimiento
- Gerentes: Asegurar cumplimiento en sus áreas
- Empleados: Reportar cualquier sospecha

8. CANAL DE DENUNCIAS
Los incumplimientos deben reportarse a través del canal de denuncias anónimo: [correo/canal interno]

9. SANCIONES
El incumplimiento de esta política resultará en sanciones disciplinarias hasta la rescisión del vínculo laboral y acciones legales.

10. REFERENCIAS NORMATIVAS
- Ley 27401 de Responsabilidad Penal Empresaria
- ISO 37001 Sistema de Gestión Anticorrupción
- Guías OCDE sobre Combate de la Corrupción

11. REVISIÓN
Esta política será revisada anualmente o ante cambios normativos relevantes.

Fecha de emisión: {datetime.now().strftime('%d/%m/%Y')}
Versión: 1.0
Aprobado por: Dirección de {c.razon_social}"""

    def _gen_conflictos(self, c, risks):
        return f"""POLÍTICA DE CONFLICTOS DE INTERESES
Empresa: {c.razon_social}

1. OBJETIVO
Prevenir y gestionar situaciones donde intereses personales puedan interferir con las obligaciones profesionales.

2. ALCANCE
Aplica a todos los empleados, directivos y miembros del directorio de {c.razon_social}.

3. DEFINICIONES
- Conflicto de interés: Situación en la que un empleado tiene intereses personales que podrían influir en sus decisiones profesionales.
- Interesado: Empleados, directivos, contratistas clave.

4. TIPOS DE CONFLICTOS
4.1 Conflictos económicos: inversiones, participaciones en otras empresas.
4.2 Conflictos familiares: parientes en proveedores, clientes o competidores.
4.3 Conflictos de lealtad: obligaciones con empleadores anteriores.
4.4 Conflictos de amistad: relaciones personales con partes interesadas.

5. OBLIGACIONES
5.1 Declaración anual obligatoria de potenciales conflictos.
5.2 Declaración inmediata cuando surja un nuevo conflicto.
5.3 Abstención de participar en decisiones donde exista conflicto.

6. GESTIÓN
El Compliance Officer evaluará cada declaración y determinará las medidas apropiadas: aislamiento, rotación, supervisión adicional.

7. REGISTRO
Se mantendrá un registro confidencial de todas las declaraciones y decisiones adoptadas.

8. SANCIONES
El incumplimiento de las obligaciones de declaración será sancionado conforme al régimen disciplinario vigente.

9. REFERENCIAS
- Ley 27401 Art. 7
- ISO 37001 Sección 5.4
- Ley 19550 (LSC)

Fecha: {datetime.now().strftime('%d/%m/%Y')} | Versión: 1.0"""

    def _gen_regalos(self, c, risks):
        return f"""POLÍTICA DE REGALOS Y HOSPITALIDADES
Empresa: {c.razon_social}

1. OBJETIVO
Establecer límites y procedimientos para ofrecer y recibir regalos y hospitalidades de manera ética y transparente.

2. ALCANCE
Todos los empleados, directivos y representantes de {c.razon_social}.

3. LÍMITES
3.1 Regalos ofrecidos: máximo ${self._gift_limit(c)} ARS por unidad, previa aprobación.
3.2 Regalos recibidos: deben ser declarados si superan ${self._gift_limit(c) // 2} ARS.
3.3 Hospitalidades: solo en eventos de la industria, con aprobación previa.

4. PROHIBICIONES
4.1 Regalos en efectivo o equivalentes (gift cards, cripto).
4.2 Regalos a funcionarios públicos que excedan el valor simbólico.
4.3 Regalos durante procesos de licitación o adjudicación.
4.4 Regalos que no puedan ser declarados públicamente.

5. PROCEDIMIENTO
5.1 Solicitud de aprobación al Compliance Officer.
5.2 Registro en el libro de regalos.
5.3 Declaración anual consolidada.

6. RESPONSABILIDADES
- Empleados: solicitar aprobación y registrar
- Compliance Officer: aprobar, registrar, auditar
- Gerentes: supervisar en sus áreas

7. REFERENCIAS
- Ley 27401
- Guías OCDE

Fecha: {datetime.now().strftime('%d/%m/%Y')} | Versión: 1.0"""

    def _gen_denuncias(self, c, risks):
        return f"""POLÍTICA DE CANALES DE DENUNCIAS
Empresa: {c.razon_social}

1. OBJETIVO
Garantizar canales seguros, accesibles y confidenciales para reportar irregularidades.

2. ALCANCE
Empleados, proveedores, clientes, accionistas y cualquier tercero.

3. TIPOS DE REPORTES
3.1 Fraude o malversación de fondos.
3.2 Corrupción, soborno o coima.
3.3 Violación de leyes o regulaciones.
3.4 Acoso, discriminación o conducta inapropiada.
3.5 Conflictos de interés no declarados.
3.6 Cualquier irregularidad de compliance.

4. CANALES DISPONIBLES
4.1 Canal telefónico anónimo: [número]
4.2 Email de denuncias: denuncias@[empresa].com
4.3 Formulario web: [URL]
4.4 Denuncia presencial ante el Compliance Officer

5. PROTECCIÓN AL DENUNCIANTE
5.1 Confidencialidad absoluta de la identidad.
5.2 Prohibición de represalias.
5.3 Presunción de buena fe del denunciante.
5.4 Protección legal conforme a la normativa vigente.

6. PROCESAMIENTO
6.1 Recepción y registro: 48 horas.
6.2 Evaluación preliminar: 5 días hábiles.
6.3 Investigación: según complejidad (máximo 60 días).
6.4 Resolución y comunicación al denunciante.

7. OBLIGACIONES DEL DENUNCIANTE
7.1 Actuar de buena fe.
7.2 Proporcionar información veraz.
7.3 Cooperar con la investigación.

8. REFERENCIAS
- Ley 27401 Art. 26
- ISO 37301
- Ley 27506 Canal de Denuncias

Fecha: {datetime.now().strftime('%d/%m/%Y')} | Versión: 1.0"""

    def _gen_dd_proveedores(self, c, risks):
        return f"""POLÍTICA DE DUE DILIGENCE A PROVEEDORES
Empresa: {c.razon_social}

1. OBJETIVO
Establecer un proceso de evaluación de proveedores y terceros para mitigar riesgos de compliance.

2. ALCANCE
Todos los proveedores, contratistas, intermediarios y agentes comerciales.

3. NIVELES DE DILIGENCIA
3.1 Nivel Básico: todos los proveedores - verificación de habilitaciones y estados.
3.2 Nivel Estándar: proveedores con contratos > ${self._threshold(c)} ARS - verificación de antecedentes.
3.3 Nivel Reforzado: proveedores en áreas sensibles - investigación profunda.

4. CRITERIOS DE EVALUACIÓN
4.1 Habilitaciones legales vigentes.
4.2 Ausencia de antecedentes penales o regulatorios.
4.3 No inclusión en listas internacionales (OFAC, ONU, UE).
4.4 Solvencia financiera adecuada.
4.5 Programa de compliance demostrable.

5. FRECUENCIA
5.1 Alta: anual
5.2 Estándar: bianual
5.3 Básica: cada 3 años

6. ACCIONES POR HALLAZGOS
6.1 Riesgo alto: suspensión inmediata del proveedor.
6.2 Riesgo medio: plan de remediación con plazo.
6.3 Riesgo bajo: registro y seguimiento.

7. RESPONSABILIDADES
- Compras: iniciar proceso de DD
- Compliance: evaluar y aprobar
- Dirección: autorizar contratación de alto riesgo

Fecha: {datetime.now().strftime('%d/%m/%Y')} | Versión: 1.0"""

    def _gen_proteccion_datos(self, c, risks):
        return f"""POLÍTICA DE PROTECCIÓN DE DATOS PERSONALES
Empresa: {c.razon_social}

1. OBJETIVO
Proteger los datos personales de empleados, clientes y terceros conforme a la Ley 25326.

2. ALCANCE
Todos los datos personales procesados por {c.razon_social}.

3. PRINCIPIOS
3.1 Calidad: datos exactos, actualizados.
3.2 Finalidad: uso solo para la finalidad declarada.
3.3 Consentimiento: obtención previo y documentado.
3.4 Seguridad: medidas técnicas y organizativas.
3.5 Confidencialidad: acceso restringido.

4. DERECHOS ARCO
Los titulares tienen derecho a: Acceso, Rectificación, Cancelación y Oposición.

5. MEDIDAS DE SEGURIDAD
5.1 Encriptación de datos sensibles.
5.2 Control de acceso por roles.
5.3 Registro de auditoría (logs).
5.4 Copias de seguridad periódicas.

6. RESPONSABLE DE DATOS
[Nombre del Responsable] - [email]

7. INCIDENTES DE SEGURIDAD
Notificación a la AAIP dentro de las 72 horas de detectado el incidente.

8. REFERENCIAS
- Ley 25326 de Protección de Datos
- Disposición 10/2008 AAIP

Fecha: {datetime.now().strftime('%d/%m/%Y')} | Versión: 1.0"""

    def _gen_competencia(self, c, risks):
        return f"""POLÍTICA DE COMPETENCIA (ANTITRUST)
Empresa: {c.razon_social}

1. OBJETIVO
Prevenir prácticas anticompetitivas y asegurar el cumplimiento de la Ley 27442.

2. ALCANCE
Empleados, directivos y representantes de {c.razon_social}.

3. PRÁCTICAS PROHIBIDAS
3.1 Colusión con competidores (fixing de precios, reparto de mercados).
3.2 Abuso de posición de dominio.
3.3 Actos de competencia desleal.
3.4 Intercambio de información competitiva sensible.

4. CONDUCTAS ESPECÍFICAS PROHIBIDAS
4.1 Fijar precios con competidores.
4.2 Asignar clientes o zonas geográficas.
4.3 Limitar producción o innovación.
4.4 Boicotear a competidores o proveedores.

5. SEGUNDO NIVEL (Reuniones con competidores)
5.1 Asistir solo con autorización previa del Compliance Officer.
5.2 Registrar todas las reuniones.
5.3 No discutir precios, cantidades o estrategias.

6. REFUGIO
Empleados que reporten prácticas anticompetitivas de forma voluntaria podrán beneficiarse del programa de clemencia.

7. REFERENCIAS
- Ley 27442 de Defensa de la Competencia
- CNCE

Fecha: {datetime.now().strftime('%d/%m/%Y')} | Versión: 1.0"""

    def _gen_aml(self, c, risks):
        return f"""POLÍTICA DE PREVENCIÓN DE LAVADO DE ACTIVOS
Empresa: {c.razon_social}

1. OBJETIVO
Prevenir que {c.razon_social} sea utilizada para el lavado de activos o financiamiento del terrorismo.

2. ALCANCE
Todas las transacciones y relaciones comerciales.

3. PROCEDIMIENTOS KYC/CDD
3.1 Identificación del cliente y beneficiario final.
3.2 Verificación de identidad con documentos oficiales.
3.3 Evaluación del riesgo de lavado de activos.
3.4 Monitoreo continuo de la relación de negocios.

4. REPORTES OBLIGATORIOS
4.1 Operaciones sospechosas: reporte a UIF dentro de los plazos legales.
4.2 Operaciones en efectivo: reporte automático.
4.3 Operaciones con exterior: documentación completa.

5. SEÑALES DE ALERTA
5.1 Pagos en efectivo inusuales.
5.2 Transacciones sin justificación económica.
5.3 Estructuración de transacciones para evadir umbrales.
5.4 Relación con jurisdicciones de alto riesgo.

6. CAPACITACIÓN
Capacitación obligatoria anual para todos los empleados expuestos a riesgo AML.

7. REFERENCIAS
- Ley 25246 de Prevención de Lavado
- UIF Resoluciones
- FATF 40 Recomendaciones

Fecha: {datetime.now().strftime('%d/%m/%Y')} | Versión: 1.0"""

    def _gen_generic(self, c, title):
        return f"""POLÍTICA: {title}
Empresa: {c.razon_social}

1. OBJETIVO
Establecer lineamientos para {title.lower()} en {c.razon_social}.

2. ALCANCE
Aplica a todos los empleados y representantes de la empresa.

3. NORMATIVA APLICABLE
- Ley 27401
- ISO 37301
- Normativa sectorial aplicable

4. RESPONSABILIDADES
- Compliance Officer: supervisar cumplimiento
- Gerentes: implementar en sus áreas
- Empleados: cumplir y reportar incumplimientos

5. REVISIÓN
Anual o ante cambios normativos.

Fecha: {datetime.now().strftime('%d/%m/%Y')} | Versión: 1.0"""

    def _gift_limit(self, company) -> str:
        if company.facturacion_anual > 500_000_000:
            return "50,000"
        elif company.facturacion_anual > 100_000_000:
            return "20,000"
        return "10,000"

    def _threshold(self, company) -> str:
        if company.facturacion_anual > 500_000_000:
            return "500,000"
        elif company.facturacion_anual > 100_000_000:
            return "200,000"
        return "100,000"

    def _get_output_summary(self) -> str:
        return f"Políticas generadas: {len(self.context.policies)}"
