"""
Klar Compliance Platform - Code of Ethics Agent
Generates completely personalized Code of Ethics for the company.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import uuid
from datetime import datetime

import google.generativeai as genai

from Shared.models import (
    ComplianceContext, PolicyDocument, DocumentType
)
from Agents.base_agent import BaseComplianceAgent
from PromptLibrary.prompts import PromptLibrary
from Config.settings import ai_config


class CodeOfEthicsAgent(BaseComplianceAgent):
    AGENT_NAME = "code_of_ethics_agent"
    AGENT_DESCRIPTION = "Genera un Código de Ética completamente personalizado para la empresa"
    REQUIRED_DEPENDENCIES = ["company", "due_diligence"]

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
        dd = self.context.due_diligence
        assessment = self.context.gap_analysis

        if self._model:
            code = self._llm_code_of_ethics(company, dd, assessment)
        else:
            code = self._fallback_code_of_ethics(company, dd)

        self.context.code_of_ethics = code

    def produce_output(self):
        self.context.shared_knowledge["code_of_ethics"] = {
            "generado": True,
            "titulo": self.context.code_of_ethics.titulo if self.context.code_of_ethics else "",
            "version": self.context.code_of_ethics.version if self.context.code_of_ethics else "",
        }

    def _llm_code_of_ethics(self, company, dd, assessment) -> PolicyDocument:
        try:
            top_risks = []
            if self.context.risks:
                sorted_risks = sorted(self.context.risks, key=lambda r: r.riesgo_residual, reverse=True)
                top_risks = [
                    {"descripcion": r.descripcion, "riesgo_residual": r.riesgo_residual}
                    for r in sorted_risks[:10]
                ]

            dd_summary = {
                "dd_id": dd.dd_id,
                "puntuacion_total": dd.puntuacion_total,
                "nivel_riesgo": dd.nivel_riesgo,
                "hallazgos": dd.hallazgos[:5] if dd.hallazgos else [],
            }

            prompts = self._prompt_lib.build_prompt(
                "code_of_ethics",
                razon_social=company.razon_social,
                cuit=company.cuit,
                industria=company.industria,
                tamano=company.tamano,
                empleados=str(company.empleados),
                valores=company.datos_adicionales.get("valores", "Integridad, Transparencia, Responsabilidad"),
                mision=company.datos_adicionales.get("mision", "Contribuir al desarrollo sostenible"),
                cultura=company.datos_adicionales.get("cultura", "Colaborativa y orientada a resultados"),
                due_diligence_results=json_dump(dd_summary),
                compliance_assessment=json_dump(assessment) if assessment else "Sin evaluar",
                top_risks=json_dump(top_risks) if top_risks else "Sin identificar",
                applicable_regulations=json_dump([
                    "Ley 27401", "ISO 37301", "Ley 25326",
                    "Ley 25246", "Código Penal"
                ]),
            )

            response = self._model.generate_content([
                prompts["system"],
                prompts["user"]
            ])

            return PolicyDocument(
                policy_id=f"ETH-{uuid.uuid4().hex[:8].upper()}",
                titulo="Código de Ética Corporativo",
                tipo=DocumentType.CODE_OF_ETHICS.value,
                version="1.0",
                fecha_generacion=datetime.now().isoformat(),
                contenido=response.text,
                personalizado=True,
                empresa_aplicable=company.razon_social,
                sector_aplicable=company.sector or company.industria,
                tags=["codigo_etica", company.industria, "ético"],
            )

        except Exception as e:
            self.add_warning(f"LLM no disponible para Código de Ética: {str(e)}")
            return self._fallback_code_of_ethics(company, dd)

    def _fallback_code_of_ethics(self, company, dd) -> PolicyDocument:
        top_risks_text = ""
        if self.context.risks:
            sorted_risks = sorted(self.context.risks, key=lambda r: r.riesgo_residual, reverse=True)
            top_risks_text = "\n".join([
                f"  - {r.descripcion} (Riesgo Residual: {r.riesgo_residual})"
                for r in sorted_risks[:8]
            ])

        hallazgos_text = ""
        if dd.hallazgos:
            hallazgos_text = "\n".join([
                f"  - {h.get('descripcion', '')}" for h in dd.hallazgos[:5]
            ])

        content = f"""CÓDIGO DE ÉTICA CORPORATIVO
{company.razon_social}
CUIT: {company.cuit}

═══════════════════════════════════════════════════════════════
MENSAJE DEL PRESIDENTE / DIRECTORIO
═══════════════════════════════════════════════════════════════

Estimados colaboradores,

{company.razon_social} se compromete a mantener los más altos estándares de conducta ética en todas nuestras operaciones. Este Código de Ética no es solo un documento formal, sino la declaración de nuestros valores y compromisos fundamentales.

En un entorno empresarial cada vez más regulado y globalizado, la integridad no es negociable. Cada uno de nosotros tiene la responsabilidad de actuar con honor, transparencia y respeto en cada interacción.

Este Código guiará nuestras decisiones diarias y será la base de nuestra cultura de compliance.

Atentamente,
[Dirección de {company.razon_social}]

═══════════════════════════════════════════════════════════════
CAPÍTULO 1 - NUESTRA IDENTIDAD
═══════════════════════════════════════════════════════════════

1.1 Visión
Ser reconocidos como una empresa íntegra en el sector {company.industria}, generando confianza en todos nuestros stakeholders.

1.2 Misión
{company.datos_adicionales.get("mision", f"Brindar servicios de excelencia en el sector {company.industria} de manera ética y sostenible.")}

1.3 Valores Fundamentales
• INTEGRIDAD: Actuamos con honestidad y coherencia entre lo que decimos y hacemos.
• TRANSPARENCIA: Nuestras acciones son abiertas, claras y verificables.
• RESPETO: Tratamos a todas las personas con dignidad, sin discriminación.
• RESPONSABILIDAD: Asumimos las consecuencias de nuestras decisiones.
• EXCELENCIA: Buscamos la mejora continua en todo lo que hacemos.

═══════════════════════════════════════════════════════════════
CAPÍTULO 2 - PRINCIPIOS ÉTICOS FUNDAMENTALES
═══════════════════════════════════════════════════════════════

2.1 Cumplimiento de la Ley
Todas las actividades de {company.razon_social} se realizan en estricto cumplimiento de la legislación argentina e internacional aplicable.

2.2 Interés Superior del Stakeholder
Las decisiones empresariales priorizarán el bienestar de empleados, clientes, proveedores, accionistas y la comunidad.

2.3 No Tolerancia a la Corrupción
{company.razon_social} mantiene una política de cero tolerancia con cualquier forma de corrupción, soborno, coima o fraude.

2.4 Confidencialidad
La información privilegiada y confidencial de la empresa, clientes y empleados será protegida en todo momento.

═══════════════════════════════════════════════════════════════
CAPÍTULO 3 - COMPROMISOS CON STAKEHOLDERS
═══════════════════════════════════════════════════════════════

3.1 Con los Empleados
• Entorno laboral seguro, digno y libre de discriminación.
• Oportunidades de desarrollo profesional.
• Compensación justa y transparente.
• Protección de datos personales.
• Canal de denuncias accesible y seguro.

3.2 Con los Clientes
• Servicios de calidad, honestos y sin engaños.
• Protección de datos y privacidad.
• Resolución ágil de conflictos.
• Transparencia en precios y condiciones.

3.3 Con los Proveedores
• Procesos de selección transparentes y competitivos.
• Trato justo y pagos en los plazos acordados.
• Exigencia de estándares éticos similares.

3.4 Con la Comunidad
• Respeto por el medio ambiente.
• Contribución al desarrollo local.
• Responsabilidad social empresaria.

3.5 Con el Estado
• Cumplimiento íntegro de obligaciones fiscales.
• Colaboración con autoridades competentes.
• Transparencia en todas las declaraciones.

═══════════════════════════════════════════════════════════════
CAPÍTULO 4 - CONDUCTAS PROHIBIDAS
═══════════════════════════════════════════════════════════════

4.1 CORRUPCIÓN Y SOBORNO
• Ofrecer, prometer o entregar beneficios indebidos a funcionarios públicos o privados.
• Realizar pagos facilitarios bajo cualquier circunstancia.
• Utilizar intermediarios para canalizar pagos ilícitos.

4.2 FRAUDE Y MALVERSIÓN
• Manipular estados financieros o registros contables.
• Desviar fondos o activos de la empresa.
• Facturación ficticia o doble facturación.

4.3 CONFLICTOS DE INTERÉS NO DECLARADOS
• Mantener intereses personales que afecten decisiones profesionales.
• Participar en operaciones donde exista conflicto personal.
• Favorecer proveedores o clientes por razones personales.

4.4 LAVADO DE ACTIVOS
• Recibir o transferir fondos de origen ilícito.
• Estructurar transacciones para evadir controles regulatorios.
• No reportar operaciones sospechosas.

4.5 DISCRIMINACIÓN Y ACOSO
• Toda forma de discriminación por género, etnia, religión, orientación sexual, discapacidad.
• Acoso laboral, sexual o psicológico.
• Represalias contra quienes reporten irregularidades.

═══════════════════════════════════════════════════════════════
CAPÍTULO 5 - REGALOS Y HOSPITALIDADES
═══════════════════════════════════════════════════════════════

5.1 Límites de Gasto
• Regalos: máximo ${self._gift_limit(company)} ARS por unidad.
• Hospitalidades: solo en eventos de la industria, con aprobación previa.
• Quedan prohibidos los regalos en efectivo o equivalentes.

5.2 Registro Obligatorio
Todos los regalos ofrecidos o recibidos deben ser registrados en el Libro de Regalos.

5.3 Funcionarios Públicos
Los regalos a funcionarios públicos están estrictamente limitados a artículos simbólicos de bajo valor.

═══════════════════════════════════════════════════════════════
CAPÍTULO 6 - CANAL DE DENUNCIAS
═══════════════════════════════════════════════════════════════

6.1 Obligación de Reportar
Todo empleado que tenga conocimiento de una violación a este Código tiene la obligación de reportarlo.

6.2 Canales Disponibles
• Email anónimo: denuncias@[empresa].com
• Línea telefónica: [número]
• Formulario web: [URL]
• Presencial: Compliance Officer

6.3 Protección del Denunciante
• Confidencialidad absoluta.
• Prohibición expresa de represalias.
• Presunción de buena fe.
• Protección legal conforme a la normativa.

═══════════════════════════════════════════════════════════════
CAPÍTULO 7 - CONSECUENCIAS DEL INCUMPLIMIENTO
═══════════════════════════════════════════════════════════════

7.1 Sanciones Disciplinarias
El incumplimiento de este Código dará lugar a sanciones que incluyen:
• Apercibimiento verbal o escrito.
• Suspensión temporal.
• Degradación o reasignación.
• Despido con causa.

7.2 Acciones Legales
Los actos que constituyan delitos o cuasidelitos darán lugar a acciones legales ante las autoridades competentes.

7.3 Responsabilidad Civil
La empresa reservese el derecho de reclamar la reparación de cualquier daño causado por el incumplimiento.

═══════════════════════════════════════════════════════════════
CAPÍTULO 8 - COMPROMISO DE LA DIRECCIÓN
═══════════════════════════════════════════════════════════════

El Directorio y la Alta Dirección de {company.razon_social}:

• respaldan plenamente este Código de Ética;
• se comprometen a implementar los recursos necesarios para su cumplimiento;
• establecen al Compliance Officer como responsable de su supervisión;
• se comprometen a la mejora continua del programa de integridad;
• evaluarán anualmente la efectividad de este Código.

═══════════════════════════════════════════════════════════════
CAPÍTULO 9 - HALLAZGOS ESPECÍFICOS DE LA EMPRESA
═══════════════════════════════════════════════════════════════

Basado en la evaluación de Due Diligence (ID: {dd.dd_id}), se identificaron los siguientes aspectos a reforzar:
{hallazgos_text if hallazgos_text else "  No se identificaron hallazgos críticos."}

Principales riesgos de la empresa:
{top_risks_text if top_risks_text else "  A definir tras evaluación de riesgos."}

═══════════════════════════════════════════════════════════════
CAPÍTULO 10 - DISPOSICIONES GENERALES
═══════════════════════════════════════════════════════════════

10.1 Este Código entrará en vigor a partir de su aprobación por el Directorio.
10.2 Será de obligatorio cumplimiento para todos los integrantes de {company.razon_social}.
10.3 Cada empleado firmará una declaración de compromiso con este Código.
10.4 El Compliance Officer mantendrá un registro de todas las firmas.
10.5 Este Código será revisado anualmente o ante cambios normativos relevantes.
10.6 Las dudas sobre su interpretación serán resueltas por el Compliance Officer.

═══════════════════════════════════════════════════════════════
ADHESIÓN
═══════════════════════════════════════════════════════════════

Yo, _________________________________________, con DNI N° _________________,
en mi calidad de _____________________________________ de {company.razon_social},
DECLARO que:

1. He leído y comprendido el presente Código de Ética.
2. Me comprometo a cumplirlo íntegramente.
3. Conozco las consecuencias de su incumplimiento.
4. Me comprometo a reportar cualquier violación que conozca.

Fecha: ____/____/________
Firma: ___________________________

___________________________________________
Compliance Officer - {company.razon_social}

Fecha de emisión: {datetime.now().strftime('%d/%m/%Y')}
Versión: 1.0
"""

        return PolicyDocument(
            policy_id=f"ETH-{uuid.uuid4().hex[:8].upper()}",
            titulo="Código de Ética Corporativo",
            tipo=DocumentType.CODE_OF_ETHICS.value,
            version="1.0",
            fecha_generacion=datetime.now().isoformat(),
            contenido=content,
            personalizado=True,
            empresa_aplicable=company.razon_social,
            sector_aplicable=company.sector or company.industria,
            tags=["codigo_etica", company.industria, "ético"],
        )

    def _gift_limit(self, company) -> str:
        if company.facturacion_anual > 500_000_000:
            return "50,000"
        elif company.facturacion_anual > 100_000_000:
            return "20,000"
        return "10,000"

    def _get_output_summary(self) -> str:
        if self.context.code_of_ethics:
            return f"Código de Ética generado: {self.context.code_of_ethics.policy_id}"
        return "Código de Ética no generado"


def json_dump(data):
    import json
    return json.dumps(data, ensure_ascii=False, indent=2)
