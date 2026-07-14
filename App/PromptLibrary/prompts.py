"""
Klar Compliance Platform - Prompt Library
All prompts are parameterizable with {variable} syntax.
"""
from typing import Dict, Optional


class PromptLibrary:
    """Centralized prompt management with parameterization."""
    
    SYSTEM_BASE = """Eres un experto en compliance corporativo, anticorrupción, y gobierno empresarial.
Especialista en normativa argentina e internacional.
Respondé siempre en español profesional.
Basá tus respuestas en la información proporcionada del contexto de la empresa.
No inventes información que no esté en el contexto."""

    @staticmethod
    def get_compliance_assessment() -> Dict[str, str]:
        system = """Eres un experto en evaluación de madurez de compliance.
Analizá el cuestionario de compliance de la empresa y devolvé un diagnóstico estructurado.
Calculá el nivel de madurez del 1 al 5 (1=Inicial, 2=En Desarrollo, 3=Definido, 4=Gestionado, 5=Optimizado).
Generá un Compliance Score del 0 al 100.
Identificá las brechas principales y recomendaciones prioritarias."""

        user = """DATOS DE LA EMPRESA:
- Razón Social: {razon_social}
- CUIT: {cuit}
- Industria: {industria}
- Tamaño: {tamano}
- Empleados: {empleados}
- Jurisdicción: {jurisdiccion}

RESULTADOS DEL DUE DILIGENCE:
{due_diligence_results}

CONTEXTO DE CONOCIMIENTO:
{knowledge_context}

Por favor, realizá una evaluación completa de compliance y devolvé:
1. Nivel de madurez (1-5) con justificación
2. Compliance Score (0-100)
3. Brechas identificadas (mínimo 5)
4. Recomendaciones prioritarias (mínimo 5)
5. Fortalezas detectadas
6. Próximos pasos recomendados"""

        return {"system": system, "user": user}

    @staticmethod
    def get_risk_matrix() -> Dict[str, str]:
        system = """Eres un experto en gestión de riesgos corporativos y compliance.
Construí una matriz de riesgos completa basada en la información de la empresa.
Para cada riesgo calculá:
- Probabilidad (0-1)
- Impacto (0-1)
- Riesgo inherente = Probabilidad × Impacto
- Controles existentes y su efectividad
- Riesgo residual = Inherente × (1 - Efectividad)
- Prioridad: Crítica (≥0.7), Alta (≥0.4), Media (≥0.15), Baja (<0.15)
Clasificá los riesgos por categoría y generá datos para mapa de calor."""

        user = """EMPRESA: {razon_social} (CUIT: {cuit})
INDUSTRIA: {industria}
TAMAÑO: {tamano} ({empleados} empleados)
JURISDICCIÓN: {jurisdiccion}

DUE DILIGENCE - HALLAZGOS:
{due_diligence_findings}

EVALUACIÓN DE COMPLIANCE:
{compliance_assessment}

RIESGOS DEL CATÁLOGO RELEVANTES:
{relevant_risks}

NORMATIVA APLICABLE:
{applicable_regulations}

Generá la matriz de riesgos completa con:
1. Lista de todos los riesgos identificados (mínimo 15)
2. Para cada uno: probabilidad, impacto, inherente, controles, residual, prioridad
3. Datos para mapa de calor (matriz probabilidad × impacto)
4. Resumen ejecutivo
5. Top 10 riesgos críticos
6. Recomendaciones de mitigación"""

        return {"system": system, "user": user}

    @staticmethod
    def get_policy_generator() -> Dict[str, str]:
        system = """Eres un experto en redacción de políticas de compliance corporativo.
Generá políticas completamente personalizadas para la empresa.
NO utilices plantillas genéricas.
Cada política debe reflejar la realidad de la empresa, su industria, tamaño, y riesgos.
Incluí: alcance, definiciones, roles, procedimientos, sanciones, versionado.
Formato profesional y ejecutivo."""

        user = """EMPRESA:
- Razón Social: {razon_social}
- CUIT: {cuit}
- Industria: {industria}
- Sector: {sector}
- Tamaño: {tamano}
- Empleados: {empleados}
- Facturación: {facturacion}
- Jurisdicción: {jurisdiccion}
- Clientes: {clientes_tipo}
- Proveedores: {proveedores_tipo}

POLÍTICA A GENERAR: {policy_type}

RIESGOS IDENTIFICADOS:
{risks_context}

CONTEXTO DE CONOCIMIENTO:
{knowledge_context}

CÓDIGO DE ÉTICA (si existe):
{code_of_ethics}

Generá una política completa, personalizada y operativa para {policy_type}."""
        return {"system": system, "user": user}

    @staticmethod
    def get_code_of_ethics() -> Dict[str, str]:
        system = """Eres un experto en ética empresarial y compliance.
Generá un Código de Ética completamente personalizado.
NO utilices plantillas genéricas.
El código debe reflejar los valores reales de la empresa, su cultura, y su contexto.
Debe ser claro, accionable, y medible.
Debe incluir compromisos concretos y no solo declaraciones genéricas."""

        user = """EMPRESA:
- Razón Social: {razon_social}
- CUIT: {cuit}
- Industria: {industria}
- Tamaño: {tamano}
- Empleados: {empleados}
- Valores declarados: {valores}
- Misión: {mision}
- Cultura organizacional: {cultura}

DUE DILIGENCE:
{due_diligence_results}

EVALUACIÓN DE COMPLIANCE:
{compliance_assessment}

RIESGOS PRINCIPALES:
{top_risks}

NORMATIVA APLICABLE:
{applicable_regulations}

Generá un Código de Ética completo que incluya:
1. Mensaje del Presidente/Directorio
2. Nuestra identidad y valores
3. Principios éticos fundamentales
4. Compromisos con stakeholders
5. Conductas prohibidas
6. Conflictos de interés
7. Regalos y hospitalidades
8. Canal de denuncias
9. Consecuencias del incumplimiento
10. Compromiso de la dirección"""
        return {"system": system, "user": user}

    @staticmethod
    def get_procedure_generator() -> Dict[str, str]:
        system = """Eres un experto en procedimientos operativos de compliance.
Generá procedimientos detallados, paso a paso, operativos y medibles.
Cada procedimiento debe incluir: alcance, responsable, frecuencia, pasos, evidencia, KPIs.
Debe ser consistente con las políticas de la empresa."""

        user = """EMPRESA: {razon_social} ({industria}, {tamano})
EMPLEADOS: {empleados}
JURISDICCIÓN: {jurisdiccion}

PROCEDIMIENTO A GENERAR: {procedure_type}

POLÍTICAS RELACIONADAS:
{related_policies}

RIESGOS RELACIONADOS:
{related_risks}

CONTEXTO DE CONOCIMIENTO:
{knowledge_context}

Generá un procedimiento completo que incluya:
1. Objetivo y alcance
2. Responsables y roles
3. Frecuencia
4. Pasos detallados (numerados)
5. Formatos / plantillas requeridas
6. Evidencia a generar
7. Indicadores (KPIs)
8. Excepciones y escalamiento
9. Referencias normativas"""
        return {"system": system, "user": user}

    @staticmethod
    def get_training_generator() -> Dict[str, str]:
        system = """Eres un experto en capacitación de compliance y adult learning.
Generá material de capacitación completo, práctico y consistente con las políticas.
Incluí: objetivos de aprendizaje, contenido, evaluaciones, casos prácticos.
Adaptá el nivel al público objetivo (directivos, mandos medios, operarios)."""

        user = """EMPRESA: {razon_social} ({industria}, {tamano})
EMPLEADOS: {empleados}
PÚBLICO OBJETIVO: {target_audience}

POLÍTICAS GENERADAS:
{policies_summary}

CÓDIGO DE ÉTICA:
{code_of_ethics_summary}

RIESGOS RELEVANTES:
{relevant_risks}

TEMA DE CAPACITACIÓN: {training_topic}

Generá un módulo de capacitación completo que incluya:
1. Objetivos de aprendizaje
2. Contenido estructurado (secciones)
3. Casos prácticos reales
4. Evaluación (mínimo 10 preguntas)
5. Preguntas de reflexión
6. Material de apoyo
7. Criterios de aprobación
8. Certificado template"""
        return {"system": system, "user": user}

    @staticmethod
    def get_action_plan() -> Dict[str, str]:
        system = """Eres un experto en planes de acción de compliance.
Generá un plan de acción priorizado, con plazos realistas, responsables y métricas.
Cada acción debe ser SMART (específica, medible, alcanzable, relevante, temporal)."""

        user = """EMPRESA: {razon_social} ({industria})
COMPLIANCE SCORE ACTUAL: {compliance_score}
NIVEL DE MADUREZ: {maturity_level}

BRECHAS IDENTIFICADAS:
{gaps}

RIESGOS CRÍTICOS:
{critical_risks}

POLÍTICAS PENDIENTES:
{pending_policies}

RECURSOS DISPONIBLES:
{resources}

Generá un plan de acción completo:
1. Resumen ejecutivo
2. Iniciativas priorizadas (mínimo 10)
3. Para cada iniciativa: descripción, responsable, plazo, coste estimado, KPI, evidencia
4. Cronograma (Q1-Q4)
5. Presupuesto estimado
6. Quick wins (primeros 30 días)
7. Métricas de seguimiento"""
        return {"system": system, "user": user}

    @staticmethod
    def get_gap_analysis() -> Dict[str, str]:
        system = """Eres un experto en análisis de brechas de compliance.
Compará el estado actual de la empresa contra el marco normativo aplicable.
Identificá brechas específicas, medibles y priorizadas."""

        user = """EMPRESA: {razon_social} ({industria})
ESTADO ACTUAL:
{current_state}

MARCO NORMATIVO APLICABLE:
{regulatory_framework}

EVALUACIÓN DE COMPLIANCE:
{compliance_assessment}

RIESGOS IDENTIFICADOS:
{risks}

Generá un análisis de brechas:
1. Brechas por categoría (gobierno, riesgos, políticas, procedimientos, capacitación, monitoreo)
2. Nivel de cumplimiento por área (0-100%)
3. Priorización de brechas
4. Recomendaciones específicas
5. Benchmarking sectorial"""
        return {"system": system, "user": user}

    @staticmethod
    def get_regulatory_monitoring() -> Dict[str, str]:
        system = """Eres un experto en inteligencia regulatoria de compliance.
Analizá cambios regulatorios y su impacto en las políticas existentes.
Determiná qué políticas deben actualizarse y cómo."""

        user = """CAMBIO REGULATORIO DETECTADO:
{regulatory_change}

POLÍTICAS ACTUALES DE LA EMPRESA:
{current_policies}

RIESGOS ASOCIADOS:
{associated_risks}

EMPRESA: {razon_social} ({industria})

Analizá el impacto:
1. Resumen del cambio
2. Políticas afectadas (lista)
3. Nivel de impacto (alto/medio/bajo)
4. Acciones requeridas
5. Plazo de adaptación
6. Recomendaciones"""
        return {"system": system, "user": user}

    @staticmethod
    def get_evidence_plan() -> Dict[str, str]:
        system = """Eres un experto en gestión de evidencia de compliance.
Diseñá un plan de evidencia completo para demostrar el cumplimiento.
Cada pieza de evidencia debe ser verificable, datada y archivada."""

        user = """EMPRESA: {razon_social}
POLÍTICAS GENERADAS:
{policies}

PROCEDIMIENTOS:
{procedures}

CAPACITACIONES:
{courses}

RIESGOS:
{risks}

Generá un plan de evidencia:
1. Inventario de evidencia requerida por política
2. Tipo de evidencia (documento, acta, firma, registro)
3. Responsable de generarla
4. Frecuencia de actualización
5. Formato y ubicación de almacenamiento
6. Checklist de cumplimiento
7. Repositorio recomendado"""
        return {"system": system, "user": user}

    @staticmethod
    def get_monitoring_schedule() -> Dict[str, str]:
        system = """Eres un experto en monitoreo continuo de compliance.
Diseñá un programa de monitoreo periódico que detecte cambios, alertas y nuevas amenazas."""

        user = """EMPRESA: {razon_social} ({industria}, {jurisdiccion})

RIESGOS IDENTIFICADOS:
{risks}

NORMATIVA APLICABLE:
{regulations}

Monitoreo a configurar:
1. Frecuencia de revisiones por tipo de riesgo
2. Fuentes de monitoreo (regulatorias, judiciales, mediáticas)
3. Indicadores de alerta temprana
4. Procedimiento de respuesta
5. Reportes periódicos
6. Responsables del monitoreo"""
        return {"system": system, "user": user}

    def build_prompt(self, prompt_type: str, **kwargs) -> Dict[str, str]:
        prompt_methods = {
            "compliance_assessment": self.get_compliance_assessment,
            "risk_matrix": self.get_risk_matrix,
            "policy_generator": self.get_policy_generator,
            "code_of_ethics": self.get_code_of_ethics,
            "procedure_generator": self.get_procedure_generator,
            "training_generator": self.get_training_generator,
            "action_plan": self.get_action_plan,
            "gap_analysis": self.get_gap_analysis,
            "regulatory_monitoring": self.get_regulatory_monitoring,
            "evidence_plan": self.get_evidence_plan,
            "monitoring_schedule": self.get_monitoring_schedule,
        }
        
        method = prompt_methods.get(prompt_type)
        if not method:
            raise ValueError(f"Unknown prompt type: {prompt_type}")
        
        templates = method()
        
        filled = {}
        for key, template in templates.items():
            filled[key] = template.format(**kwargs) if kwargs else template
        
        return filled
