"""
KLAR Compliance - Document Templates Engine
Rich, editable markdown templates with {variable} placeholders for agent personalization.
"""

from datetime import datetime


class TemplateEngine:
    """Manages all compliance document templates for KLAR platform."""

    def __init__(self):
        self.templates = self._load_templates()
        self.template_metadata = self._load_metadata()

    def _load_templates(self) -> dict:
        return {
            "codigo_etica": CODIGO_ETICA_TEMPLATE,
            "politica_anticorrupcion": POLITICA_ANTICORRUPCION_TEMPLATE,
            "politica_aml": POLITICA_AML_TEMPLATE,
            "politica_compras": POLITICA_COMPRAS_TEMPLATE,
            "politica_contrataciones": POLITICA_CONTRATACIONES_TEMPLATE,
            "politica_conflictos": POLITICA_CONFLICTOS_TEMPLATE,
            "politica_hospitalidades": POLITICA_HOSPITALIDADES_TEMPLATE,
            "politica_regalos": POLITICA_REGALOS_TEMPLATE,
            "canal_denuncias": CANAL_DENUNCIAS_TEMPLATE,
            "proteccion_datos": PROTECCION_DATOS_TEMPLATE,
            "ciberseguridad": CIBERSEGURIDAD_TEMPLATE,
            "teletrabajo": TELETRABAJO_TEMPLATE,
        }

    def _load_metadata(self) -> dict:
        return {
            "codigo_etica": {
                "name": "Código de Ética y Conducta",
                "category": "Gobernanza",
                "risk_level": "alto",
                "review_cycle": "anual",
                "regulatory_refs": ["Ley 27401", "ISO 37301", "COSO"],
            },
            "politica_anticorrupcion": {
                "name": "Política Anticorrupción",
                "category": "Integridad",
                "risk_level": "crítico",
                "review_cycle": "anual",
                "regulatory_refs": ["Ley 27401", "ISO 37001", "FCPA", "UK Bribery Act"],
            },
            "politica_aml": {
                "name": "Política de Prevención de Lavado de Activos",
                "category": "Cumplimiento",
                "risk_level": "crítico",
                "review_cycle": "semestral",
                "regulatory_refs": ["Ley 26.683", "Ley 27.401", "FATF", "GAFISUD"],
            },
            "politica_compras": {
                "name": "Política de Compras y Adquisiciones",
                "category": "Operaciones",
                "risk_level": "alto",
                "review_cycle": "anual",
                "regulatory_refs": ["Ley 27401", "COSO"],
            },
            "politica_contrataciones": {
                "name": "Política de Contrataciones",
                "category": "Legal",
                "risk_level": "alto",
                "review_cycle": "anual",
                "regulatory_refs": ["Ley 27401", "Código Civil y Comercial"],
            },
            "politica_conflictos": {
                "name": "Política de Conflictos de Interés",
                "category": "Gobernanza",
                "risk_level": "alto",
                "review_cycle": "anual",
                "regulatory_refs": ["Ley 27401", "ISO 37301"],
            },
            "politica_hospitalidades": {
                "name": "Política de Hospitalidades",
                "category": "Integridad",
                "risk_level": "medio",
                "review_cycle": "anual",
                "regulatory_refs": ["Ley 27401", "ISO 37001"],
            },
            "politica_regalos": {
                "name": "Política de Regalos y Atenciones",
                "category": "Integridad",
                "risk_level": "medio",
                "review_cycle": "anual",
                "regulatory_refs": ["Ley 27401", "ISO 37001"],
            },
            "canal_denuncias": {
                "name": "Canal de Denuncias y Alertas",
                "category": "Cumplimiento",
                "risk_level": "alto",
                "review_cycle": "anual",
                "regulatory_refs": ["Ley 27401", "ISO 37301", "Directiva Europea 2019/1937"],
            },
            "proteccion_datos": {
                "name": "Política de Protección de Datos Personales",
                "category": "Privacidad",
                "risk_level": "crítico",
                "review_cycle": "semestral",
                "regulatory_refs": ["Ley 25.326", "RGPD", "CCPA"],
            },
            "ciberseguridad": {
                "name": "Política de Ciberseguridad",
                "category": "Tecnología",
                "risk_level": "crítico",
                "review_cycle": "semestral",
                "regulatory_refs": ["Ley 26.388", "ISO 27001", "NIST CSF"],
            },
            "teletrabajo": {
                "name": "Política de Teletrabajo",
                "category": "RRHH",
                "risk_level": "medio",
                "review_cycle": "anual",
                "regulatory_refs": ["Ley 27.555"],
            },
        }

    def get_template(self, template_name: str) -> str:
        if template_name not in self.templates:
            raise ValueError(f"Template '{template_name}' not found. Available: {list(self.templates.keys())}")
        return self.templates[template_name]

    def render_template(self, template_name: str, variables: dict) -> str:
        template = self.get_template(template_name)
        rendered = template
        for key, value in variables.items():
            rendered = rendered.replace("{" + key + "}", str(value))
        return rendered

    def list_templates(self) -> list:
        result = []
        for key, meta in self.template_metadata.items():
            result.append({
                "id": key,
                "name": meta["name"],
                "category": meta["category"],
                "risk_level": meta["risk_level"],
                "review_cycle": meta["review_cycle"],
            })
        return result

    def get_placeholders(self, template_name: str) -> list:
        import re
        template = self.get_template(template_name)
        return list(set(re.findall(r"\{(\w+)\}", template)))

    def get_metadata(self, template_name: str) -> dict:
        if template_name not in self.template_metadata:
            raise ValueError(f"Metadata for '{template_name}' not found.")
        return self.template_metadata[template_name]

    def validate_variables(self, template_name: str, variables: dict) -> dict:
        required = set(self.get_placeholders(template_name))
        provided = set(variables.keys())
        return {
            "valid": required.issubset(provided),
            "missing": list(required - provided),
            "extra": list(provided - required),
        }

# =============================================================================
# TEMPLATE 1: CODIGO DE ETICA
# =============================================================================
CODIGO_ETICA_TEMPLATE = r"""# CODIGO DE ETICA Y CONDUCTA
## {empresa_nombre} ({empresa_sigla})

**Version:** {version}  
**Fecha de Aprobacion:** {fecha_aprobacion}  
**Proxima Revision:** {fecha_revision}  
**Aprobado Por:** {aprobado_por}  
**Comite Responsable:** {comite_responsable}  
**Clasificacion:** Documento de Cumplimiento Obligatorio

---

## MENSAJE DE LA DIRECCION

Yo, {nombre_ceo}, {cargo_ceo} de {empresa_nombre}, me comprometo personalmente con la implementacion efectiva de este Codigo de Etica y Conducta. La integridad, la transparencia y el cumplimiento de la ley son pilares fundamentales de nuestra organizacion.

Este codigo no es solo un documento formal; es la carta de navegacion que guia nuestras decisiones y acciones diarias. Cada integrante de {empresa_sigla} tiene la responsabilidad de conocer, entender y aplicar estos principios.

La direccion se compromete a:
- Proporcionar los recursos necesarios para el cumplimiento efectivo de este codigo
- Establecer un tono etico desde la alta direccion
- Promover una cultura de integridad y transparencia
- Tomar acciones disciplinarias consistentes ante violaciones
- Proteger a quienes reporten irregularidades de buena fe
- Revisar y actualizar este codigo al menos una vez al ano

Fecha: {fecha_mensaje_ceo}  
Firma: _________________________  
_{nombre_ceo}_, {cargo_ceo}

---

## 1. IDENTIDAD CORPORATIVA

### 1.1 Nuestra Mision
{mision_empresa}

### 1.2 Nuestra Vision
{vision_empresa}

### 1.3 Nuestros Valores Fundamentales
{valores_corporativos}

### 1.4 Codigo como Estandar Minimo
Este codigo establece el estandar minimo de conducta esperado. Cuando las leyes o regulaciones aplicables establezcan estandares mas rigurosos, prevaleceran estos ultimos. En caso de duda, los colaboradores deben consultar al {cargo_responsable_cumplimiento} o al Canal de Etica.

### 1.5 Alcance del Codigo
Este codigo aplica a:
- Todos los directivos, gerentes y empleados de {empresa_nombre}
- Miembros del directorio y del comite de auditoria
- Consultores, contratistas y proveedores que actuen en nombre de la empresa
- Toda persona que preste servicios temporales para la organizacion
- {personas_adicionales_alcance}

---

## 2. PRINCIPIOS FUNDAMENTALES

### 2.1 Integridad
Actuamos con honestidad y coherencia en todas nuestras relaciones comerciales. La integridad es la base de la confianza que nuestros stakeholders depositan en nosotros.

- Decimos la verdad y cumplimos nuestras promesas
- Actuamos de la misma manera estando observados o no
- Reconocemos y corregimos nuestros errores
- No toleramos la duplicidad de proposito ni las dobles intenciones

### 2.2 Cumplimiento Normativo
Cumplimos todas las leyes, regulaciones y normativas aplicables a nuestras operaciones en {paises_operacion}. Esto incluye, pero no se limita a:

- Ley 27401 de Responsabilidad Penal Empresaria
- Ley 26.683 de Prevencion de Lavado de Activos
- Ley 25.326 de Proteccion de Datos Personales
- Ley 27.555 de Teletrabajo
- Legislacion laboral, tributaria y comercial aplicable
- Normativas del {regulador_sectorial} aplicables a {sector_empresa}
- Regulaciones anticorrupcion internacionales (FCPA, UK Bribery Act) donde aplique

### 2.3 Transparencia
Informamos con claridad, veracidad y oportunidad a nuestros stakeholders sobre las actividades de la empresa que puedan afectarlos.

- Mantenemos registros precisos y completos de nuestras operaciones
- Divulgamos informacion relevante cuando corresponda
- Evitamos la omision deliberada de hechos materiales
- Facilitamos la auditoria y supervision independiente

### 2.4 Respeto
Tratamos a todas las personas con dignidad, independientemente de su posicion, genero, orientacion sexual, religion, origen etnico, discapacidad, edad o cualquier otra caracteristica protegida.

- Fomentamos la diversidad y la inclusion
- Cero tolerancia contra el acoso, la discriminacion y el hostigamiento
- Valoramos las diferencias de opinion y perspectiva
- Escuchamos activamente y fomentamos el dialogo constructivo

### 2.5 Responsabilidad Social
Operamos de manera que generemos un impacto positivo en la sociedad y el medio ambiente, reconociendo nuestra responsabilidad con las generaciones futuras.

- Promovemos practicas sostenibles y responsables
- Contribuimos al desarrollo de las comunidades donde operamos
- Respetamos los derechos humanos en toda nuestra cadena de valor
- {compromisos_adicionales_esg}

### 2.6 Confidencialidad
Protegemos la informacion confidencial de la empresa, de nuestros clientes, proveedores y colaboradores.

- No divulgamos informacion privilegiada sin autorizacion
- Respetamos los acuerdos de confidencialidad
- Protegimos la propiedad intelectual de la empresa y terceros
- {politica_propiedad_intelectual}

---

## 3. STAKEHOLDERS Y RELACIONES

### 3.1 Clientes y Usuarios
- Entregamos valor real y cumplimos nuestras promesas comerciales
- Respetamos la autonomia del cliente en sus decisiones
- Protegemos la informacion y datos de nuestros clientes
- Informamos con transparencia sobre productos, servicios, precios y condiciones
- {politica_atencion_clientes}

### 3.2 Empleados y Colaboradores
- Brindamos condiciones laborales dignas y seguras
- Garantizamos la igualdad de oportunidades
- Promovemos el desarrollo profesional y personal
- Respetamos la vida privada y la dignidad de cada persona
- {politica_beneficios_empleados}

### 3.3 Proveedores y Contratistas
- Seleccionamos proveedores mediante procesos justos y transparentes
- Exigimos el cumplimiento de normas eticas y legales en nuestra cadena de suministro
- {politica_proveedores}
- Pagamos en los plazos acordados

### 3.4 Comunidad y Sociedad
- Contribuimos positivamente a las comunidades donde operamos
- Respetamos las leyes y costumbres locales en cada jurisdiccion
- {programas_comunitarios}
- Reportamos nuestro impacto social y ambiental

### 3.5 Competidores
- Competimos de manera justa y legal
- No participamos en practicas anticompetitivas, colusion o fijacion de precios
- Respetamos la propiedad intelectual de terceros
- No obtenemos informacion de competidores por medios ilicitos

### 3.6 Gobierno y Autoridades
- Colaboramos de buena fe con las autoridades gubernamentales
- Cumplimos con todas las obligaciones fiscales y regulatorias
- No realizamos pagos indebidos ni ofrecemos beneficios ilegales a funcionarios
- {relacion_gobierno}

### 3.7 Accionistas e Inversores
- Protegemos y maximizamos el valor a largo plazo para los accionistas
- Informamos con veracidad y oportunidad
- Evitamos conflictos de interes
- {politica_dividendos}

---

## 4. CONDUCTAS PROHIBIDAS

### 4.1 Corrupcion y Sobornos
Esta **terminantemente prohibido**:

- Ofrecer, prometer, dar o autorizar pagos indebidos a funcionarios publicos o privados
- Solicitar o recibir sobornos bajo cualquier forma
- Hacer pagos para obtener o retener un negocio
- Uso de intermediarios, agentes o consultores para canalizar pagos corruptos
- Facilitacion de pagos menores para agilizar tramites rutinarios de gobierno
- Colusion con competidores
- {conductas_adicionales_corrupcion}

### 4.2 Lavado de Activos y Financiamiento del Terrorismo
Esta **terminantemente prohibido**:

- Realizar transacciones diseñadas ocultar el origen ilicito de fondos
- Estructurar transacciones para evadir umbrales de reporte
- Facilitar transacciones con personas, entidades o paises sancionados
- No reportar operaciones sospechosas cuando existe obligacion legal
- {conductas_adicionales_aml}

### 4.3 Fraude
Esta **terminantemente prohibido**:

- Manipular, falsificar o alterar registros contables o documentacion
- Declaraciones falsas en informes financieros o regulatorios
- Apropiacion indebida de activos de la empresa
- Uso indebido de tarjetas de credito o cuentas corporativas
- Declaraciones falsas de gastos o viaticos
- {conductas_adicionales_fraude}

### 4.4 Conflictos de Interes
Esta **terminantemente prohibido**:

- Tomar decisiones de negocio donde se tenga un interes personal directo o indirecto sin declararlo previamente
- Dirigir o participar en negocios que compitan con los de la empresa
- Utilizar la posicion corporativa para obtener beneficios personales o para familiares
- Aceptar o ofrecer empleo a personas que influyan en decisiones de negocio de la empresa
- {conductas_adicionales_conflictos}

### 4.5 Uso Indebido de Informacion
Esta **terminantemente prohibido**:

- Comerciar con informacion privilegiada (insider trading)
- Divulgar informacion confidencial sin autorizacion
- Copiar o utilizar informacion de la empresa para fines personales o ajenos
- Acceder a sistemas o datos sin autorizacion
- {conductas_adicionales_informacion}

### 4.6 Acoso y Discriminacion
Esta **terminantemente prohibido**:

- Acoso sexual, psicologico, fisico o moral
- Discriminacion por cualquier motivo protegido por la ley
- Represalias contra quienes reporten conductas inapropiadas
- Crear un ambiente de trabajo hostil o intimidante
- {conductas_adicionales_acoso}

---

## 5. GESTION DE CONFLICTOS DE INTERES

### 5.1 Definicion
Un conflicto de interes existe cuando un colaborador tiene (o puede tener) un interes personal, financiero o de otra naturaleza que pueda influir, o parecer influir, en sus decisiones, acciones o recomendaciones profesionales.

### 5.2 Tipos de Conflictos

#### 5.2.1 Conflictos Economicos
- Intereses financieros en proveedores, clientes o competidores
- Inversiones personales en negocios relacionados con la industria
- {tipos_conflictos_economicos}

#### 5.2.2 Conflictos Familiares
- Relaciones familiares con empleados, proveedores o clientes
- Intereses familiares en negocios del sector
- {tipos_conflictos_familiares}

### 5.3 Obligacion de Declaracion
Todo colaborador debe declarar cualquier situacion de conflicto de interes actual o potencial:
- **En el momento** en que tome conocimiento del conflicto
- **Al momento** de incorporarse a la empresa
- **Anualmente** mediante la declaracion jurada de conflictos
- **Cuando surjan circunstancias nuevas** que generen un conflicto

### 5.4 Proceso de Gestion
1. **Declaracion**: El colaborador completa el formulario de declaracion de conflictos
2. **Evaluacion**: El {cargo_responsable_cumplimiento} evalua la materialidad del conflicto
3. **Decision**: Se determina si el conflicto puede gestionarse o requiere abstencion
4. **Implementacion**: Se aplican las medidas de mitigacion correspondientes
5. **Seguimiento**: Se monitorea periodicamente la situacion
6. **Registro**: Todo el proceso queda documentado en el sistema de gestion

---

## 6. GIFTS, HOSPITALIDADES Y ATENCIONES

### 6.1 Regla General
Los colaboradores **no deben** ofrecer ni recibir regalos, hospitalidades o atenciones que:
- Puedan ser percibidos como un intento de influir en decisiones de negocio
- Excedan los limites establecidos en la Politica de Regalos y la Politica de Hospitalidades
- No esten debidamente registrados y aprobados

### 6.2 Limites Aplicables
| Concepto | Limite Individual | Requiere Aprobacion |
|---|---|---|
| Regalos para terceros | {limite_regalo_terceros} | Si, si supera {umbral_aprobacion_regalo} |
| Regalos recibidos | {limite_regalo_recibidos} | Si, si supera {umbral_aprobacion_regalo} |
| Hospitalidades ofrecidas | {limite_hospitalidad} | Si, siempre |
| Hospitalidades recibidas | {limite_hospitalidad_recibida} | Si, si supera {umbral_aprobacion_hospitalidad} |

### 6.3 Prohibiciones Adicionales
- Regalos en efectivo o equivalentes (tarjetas de regalo, vales)
- Regalos a funcionarios publicos en cualquier circunstancia
- Regalos durante procesos licitatorios o de contratacion
- {prohibiciones_adicionales_regalos}

---

## 7. CANAL DE DENUNCIAS Y ALERTAS

### 7.1 Compromiso
{empresa_nombre} garantiza la disponibilidad de un canal seguro, confidencial y accesible para que cualquier persona pueda reportar irregularidades sin temor a represalias.

### 7.2 Formas de Reporte

| Canal | Disponibilidad | Anonimato |
|---|---|---|
| Linea etica telefonica: {telefono_canal_etica} | 24/7 | Opcional |
| Email: {email_canal_etica} | 24/7 | Opcional |
| Plataforma web: {url_canal_etica} | 24/7 | Si |
| {canal_adicional_1} | {disponibilidad_canal_1} | {anonimato_canal_1} |
| Presencial con {cargo_responsable_cumplimiento} | Horario laboral | No |

### 7.3 Proteccion al Denunciante
- **Confidencialidad**: La identidad del denunciante sera protegida en la mayor medida posible
- **No Represalias**: Esta estrictamente prohibido tomar represalias contra quien denuncie de buena fe
- **Proteccion Legal**: El denunciante de buena fe esta protegido por la legislacion vigente
- **Anonimato**: Las denuncias anonimas seran investigadas en la medida de lo posible

### 7.4 Proceso de Investigacion
1. **Recepcion**: El denuncio es recibido y registrado en el sistema
2. **Evaluacion Preliminar**: Se determina la verosimilitud y gravedad (plazo: {plazo_evaluacion_dias} dias habiles)
3. **Investigacion**: Se designa un investigador independiente ({proceso_investigacion})
4. **Hallazgos**: Se documentan las evidencias y conclusiones
5. **Acciones Correctivas**: Se implementan las medidas disciplinarias y/o correctivas
6. **Comunicacion**: Se informa al denunciante sobre el resultado
7. **Cierre**: Se cierra el caso y se actualiza la base de datos

---

## 8. CONSECUENCIAS DEL INCUMPLIMIENTO

### 8.1 Principio de Proporcionalidad
Las sanciones seran proporcionales a la gravedad de la falta, considerando:
- La naturaleza y gravedad de la violacion
- El dano causado o potencialmente causable
- Si hubo intencionalidad o negligencia grave
- Si el colaborador tiene antecedentes de incumplimiento
- La cooperacion del colaborador durante la investigacion

### 8.2 Escala de Sanciones

#### Faltas Leves
- Apercibimiento verbal o escrito
- Capacitacion obligatoria sobre cumplimiento
- {sanciones_faltas_leves}

#### Faltas Medias
- Suspension temporal sin goce de haberes
- Reduccion de responsabilidades
- Multa de {monto_maximo_multa_leve}
- {sanciones_faltas_medias}

#### Faltas Graves
- Despido por justa causa
- Acciones legales civiles para resarcimiento de danos
- Reporte a las autoridades competentes
- {sanciones_faltas_graves}

#### Faltas Muy Graves (Delitos Penales)
- Denuncia penal ante las autoridades competentes
- Despido inmediato por justa causa
- Acciones civiles por danos y perjuicios
- {sanciones_faltas_muy_graves}

---

## 9. COMITE DE ETICA Y CUMPLIMIENTO

### 9.1 Composicion
- {cargo_presidente_comite}
- {cargo_miembro_comite_1}
- {cargo_miembro_comite_2}
- {miembros_adicionales_comite}

### 9.2 Funciones
- Supervisar la implementacion y efectividad de este codigo
- Investigar denuncias graves de etica
- Emitir dictamenes sobre situaciones eticas complejas
- Proponer actualizaciones al codigo
- {funciones_adicionales_comite}

### 9.3 Reuniones
- Ordinarias: {frecuencia_reunion_comite}
- Extraordinarias: Cuando lo requiera la emergencia de un caso
- Quorum: {quorum_comite}

---

## 10. CAPACITACION Y COMUNICACION

### 10.1 Programa de Capacitacion
- Induccion para nuevos colaboradores: {plazo_capacitacion_induccion} dias
- Capacitacion anual obligatoria para todos: {horas_capacitacion_anual} horas
- Capacitacion especifica para areas de alto riesgo: {horas_capacitacion_especifica} horas
- {programa_capacitacion_adicional}

### 10.2 Declaracion de Cumplimiento
Todos los colaboradores deben firmar anualmente la declaracion de cumplimiento del codigo.

---

## DECLARACION DE CUMPLIMIENTO

Yo, _______________________________________, DNI N. _____________, en mi caracter de {cargo_colaborador} de {empresa_nombre}, declaro que:

1. He leido, comprendido y acepto integramente el presente Codigo de Etica y Conducta.
2. Me comprometo a cumplirlo y a promover su cumplimiento en el ambito de mis responsabilidades.
3. Conozco los canales de denuncia disponibles y las protecciones establecidas.
4. Comprendo que el incumplimiento de este codigo acarreara las sanciones correspondientes.
5. Declaro que [ ] No mantengo / [ ] Mantengo situaciones de conflicto de interes que deban ser comunicadas.

**Fecha:** ____/____/________  
**Firma:** _________________________  
**Area/Departamento:** _________________________
"""""

# =============================================================================
# TEMPLATE 2: POLITICA ANTICORRUPCION
# =============================================================================
POLITICA_ANTICORRUPCION_TEMPLATE = r"""# POLITICA ANTICORRUPCION Y CONTRA EL SOBORNO
## {empresa_nombre} ({empresa_sigla})

**Version:** {version}  
**Fecha de Aprobacion:** {fecha_aprobacion}  
**Proxima Revision:** {fecha_revision}  
**Norma de Referencia:** ISO 37001:2016, Ley 27401  
**Clasificacion:** Documento de Cumplimiento Obligatorio

---

## 1. ALCANCE Y OBJETIVO

### 1.1 Alcance
Esta politica aplica a todas las operaciones de {empresa_nombre}, incluyendo:
- **Geografico:** {paises_operacion}
- **Organizacional:** Todas las areas, unidades de negocio y filiales
- **Personal:** Directivos, gerentes, empleados, consultores, contratistas y agentes
- **Temporal:** Aplica las 24 horas, 365 dias del ano
- **Sectorial:** {sector_empresa} y subsectores relacionados

### 1.2 Objetivo
Establecer un marco de referencia para prevenir, detectar y abordar actos de corrupcion y soborno en todas sus formas, asegurando el cumplimiento de las leyes anticorrupcion aplicables y protegiendo la reputacion e integridad de {empresa_sigla}.

### 1.3 Normas de Referencia
- ISO 37001:2016 - Sistemas de Gestion contra el Soborno
- Ley 27401 - Responsabilidad Penal Empresaria
- Ley 26.683 - Prevencion de Lavado de Activos
- FCPA (Foreign Corrupt Practices Act)
- UK Bribery Act 2010
- {normas_adicionales}

---

## 2. DEFINICIONES

| Termino | Definicion |
|---|---|
| **Soborno** | Ofrecer, prometer, dar, autorizar, solicitar o recibir algo de valor para influir indebidamente en una decision o conducta |
| **Soborno Directo** | El pago o davia realizada directamente por el colaborador a la persona que recibe el soborno |
| **Soborno Indirecto** | El pago canalizado a traves de intermediarios, familiares, empresas vinculadas u otros terceros |
| **Funcionario Publico** | Toda persona que desempena una funcion publica, incluyendo empleados estatales, empresas estatales, partidos politicos y organizaciones internacionales |
| **Facilitacion** | Pagos menores para acelerar tramites rutinarios que de otro modo causarian demoras indebidas |
| **Donacion** | Contribucion a causas beneficas, organizaciones o eventos con fines philantropicos |
| **Hospitalidad** | Gastos de representacion como comidas, eventos, viajes y entretenimiento |
| **Regalo** | Bien o servicio ofrecido o recibido sin contraprestacion directa |
| **Tercero de Riesgo** | Proveedores, agentes, distribuidores, consultores y cualquier otra parte que actue en nombre de la empresa |
| **Beneficiario Final** | Persona fisica que posee o controla directa o indirectamente un cliente, proveedor u otra entidad |
| **PEP** | Persona Expuesta Politicamente - Funcionarios publicos actuales o anteriores, y sus familiares y socios cercanos |
| **Due Diligence** | Proceso de verificacion y evaluacion de antecedentes de terceros antes de establecer o mantener una relacion comercial |
| {definiciones_adicionales} |

---

## 3. EVALUACION DE RIESGOS ANTICORRUPCION

### 3.1 Metodologia
La evaluacion de riesgos anticorrupcion se realizara utilizando el siguiente enfoque:

1. **Identificacion de Riesgos**: Mapeo de actividades, mercados y relaciones con riesgo de corrupcion
2. **Analisis de Probabilidad**: Evaluacion de la probabilidad de ocurrencia de cada riesgo
3. **Analisis de Impacto**: Evaluacion del impacto potencial en la organizacion
4. **Matriz de Riesgos**: Clasificacion segun probabilidad e impacto
5. **Plan de Mitigacion**: Acciones para reducir o eliminar los riesgos identificados
6. **Monitoreo Continuo**: Seguimiento periodico de la eficacia de los controles

### 3.2 Factores de Riesgo Identificados

#### Riesgos por Tipo de Operacion
| Operacion | Riesgo | Nivel |
|---|---|---|
| Interaccion con funcionarios publicos | Alto | {nivel_riesgo_funcionarios} |
| Procesos licitatorios | Alto | {nivel_riesgo_licitaciones} |
| Contratacion de proveedores | Alto | {nivel_riesgo_proveedores} |
| Donaciones y patrocinios | Medio | {nivel_riesgo_donaciones} |
| Representacion y eventos | Medio | {nivel_riesgo_eventos} |
| Operaciones internacionales | Alto | {nivel_riesgo_internacional} |
| Fusiones y adquisiciones | Alto | {nivel_riesgo_ma} |

### 3.3 Frecuencia de Evaluacion
- Evaluacion completa: {frecuencia_evaluacion_completa}
- Actualizacion de riesgos: {frecuencia_actualizacion}
- Evaluacion ante cambios significativos: Inmediata
- Monitoreo de indicadores: {frecuencia_monitoreo}

---

## 4. CONTROLES ANTICORRUPCION

### 4.1 Controles Preventivos

#### 4.1.1 Tono desde la Cima
- Compromiso publico y documentado de la alta direccion
- Participacion activa del Directorio en la supervision del programa anticorrupcion
- Asignacion de recursos adecuados al programa
- Comunicacion regular sobre la importancia de la integridad
- {controles_tono_cima}

#### 4.1.2 Debida Diligencia en Terceros
Todo tercero de riesgo sera sometido a un proceso de debida diligencia:

**Nivel Basico (todos los terceros):**
- Verificacion de identidad legal y registracion
- Verificacion de listas de sanciones (OFAC, EU, ONU, {listas_adicionales})
- Consulta de antecedentes penales y civiles
- Evaluacion de conflictos de interes
- Declaracion de cumplimiento anticorrupcion

**Nivel Intermedio (proveedores de alto valor, {umbral_nivel_intermedio}):**
- Todo lo del nivel basico
- Analisis de estructura accionaria y beneficiarios finales
- Evaluacion de reputacion y referencias
- Revision de politicas anticorrupcion del tercero
- Entrevista con representantes del tercero

**Nivel Avanzado (agentes, intermediarios, {terceros_nivel_avanzado}):**
- Todo lo de los niveles anteriores
- Due diligence financiero detallado
- Verificacion de vinculos con PEPs
- Evaluacion de controles internos del tercero
- Auditoria in situ (cuando aplique)

#### 4.1.3 Capacitacion Anticorrupcion
- Induccion para todos los nuevos colaboradores
- Capacitacion anual obligatoria: {horas_capacitacion_anticorrupcion} horas
- Capacitacion especifica para areas de alto riesgo: {horas_capacitacion_especifica_anti} horas
- Certificacion de conocimiento
- Evaluaciones periodicas de comprension

### 4.2 Controles Detectivos

#### 4.2.1 Auditoria Interna
- Programa anual de auditoria con foco en areas de alto riesgo
- Auditorias sorpresa en unidades de negocio
- Revision de transacciones con funcionarios publicos
- Analisis de patrones de gastos sospechosos
- {controles_auditoria_interna}

#### 4.2.2 Monitoreo de Transacciones
- Sistema de alertas automaticas para transacciones inusuales
- Monitoreo de pagos a terceros de riesgo
- Seguimiento de gastos de representacion
- Revision de donaciones y patrocinios

#### 4.2.3 Canal de Denuncias
- Disponibilidad 24/7 en {idiomas_canal}
- Proteccion de denunciantes
- Proceso de investigacion independiente
- Seguimiento y cierre de casos
- Reportes estadisticos periodicos al Directorio

### 4.3 Controles Correctivos
- Investigacion inmediata de alertas y denuncias
- Medidas disciplinarias proporcionales
- Acciones correctivas sistemicas
- Actualizacion de controles cuando sea necesario
- Comunicacion a autoridades cuando sea legalmente obligatorio
- {controles_correctivos_adicionales}

---

## 5. REGALOS, DONACIONES Y FACILITACION

### 5.1 Regalos

#### 5.1.1 Regalos Ofrecidos
- Limite maximo: {limite_regalo_ofrecido} por evento
- Limite anual por destinatario: {limite_regalo_anual}
- Requiere aprobacion previa del {cargo_aprobacion_regalos}
- Prohibicion absoluta en procesos licitatorios y de contratacion

#### 5.1.2 Regalos Recibidos
- Limite maximo: {limite_regalo_recibido} sin reportar
- Obligacion de reportar todo regalo recibido que supere {umbral_reporte_regalo}
- Registros en el {sistema_registro_regalos}
- Regalos que excedan el limite seran devueltos o donados a {entidad_donacion}

#### 5.1.3 Prohibiciones
- Efectivo o equivalentes monetarios
- Regalos a funcionarios publicos en cualquier monto
- Regalos a personas con influencia en procesos de contratacion
- Regalos durante periodos electorales o de campana

### 5.2 Donaciones y Patrocinios

#### 5.2.1 Criterios de Aceptacion
Toda donacion o patrocinio debe:
- Tener un proposito legitimo y documentado
- No estar dirigida a funcionarios publicos o sus familiares
- No estar vinculada a la obtencion de contratos o decisiones gubernamentales
- Cumplir con la legislacion aplicable
- Ser aprobada segun la matriz de autorizacion

#### 5.2.2 Matriz de Aprobacion
| Monto | Aprobacion Requerida |
|---|---|
| Hasta {umbral_donacion_1} | {aprobacion_donacion_1} |
| {umbral_donacion_1} - {umbral_donacion_2} | {aprobacion_donacion_2} |
| Mas de {umbral_donacion_2} | {aprobacion_donacion_3} |

### 5.3 Facilitacion de Pagos

#### 5.3.1 Politica de Cero Tolerancia
{empresa_nombre} mantiene una politica de **cero tolerancia** con los pagos de facilitacion. No se realizan pagos de facilitacion bajo ninguna circunstancia.

#### 5.3.2 Excepcion Limitada
Unicamente se podran realizar pagos menores para tramites rutinarios cuando:
- El monto sea absolutamente minimo ({umbral_facilitacion})
- No exista alternativa legal viable
- Este debidamente autorizado y registrado
- Se documente la justificacion especifica

---

## 6. INTERACCION CON FUNCIONARIOS PUBLICOS

### 6.1 Principios
- Toda interaccion debe ser transparente y legitima
- No se ofreceran favores, regalos ni hospitalidades a funcionarios publicos
- Se respetaran las leyes de contratacion publica
- {principios_interaccion_gobierno}

### 6.2 Intermediarios y Agentes
- Due diligence obligatorio antes de contratar
- Clausulas anticorrupcion en todos los contratos
- Supervision continua de su actividad
- Prohibicion de uso de agentes para canalizar pagos ilicitos

---

## 7. FUSIONES Y ADQUISICIONES

### 7.1 Due Diligence Anticorrupcion
En procesos de M&A, se realizara una debida diligencia anticorrupcion que incluya:
- Historial de cumplimiento de la entidad objetivo
- Investigacion de multas, sanciones o investigaciones previas
- Evaluacion del programa de cumplimiento existente
- Analisis de transacciones sospechosas

### 7.2 Integracion
Post-adquisicion:
- Implementacion de politicas de {empresa_sigla} en un plazo de {plazo_integracion} meses
- Capacitacion obligatoria del personal adquirido
- Revision de contratos y relaciones de terceros

---

## 8. REPORTES Y SEGUIMIENTO

### 8.1 Reportes Periodicos

| Reporte | Frecuencia | Destinatario | Responsable |
|---|---|---|---|
| Estado del programa anticorrupcion | {frecuencia_reporte_programa} | Directorio | {responsable_reporte_programa} |
| Denuncias recibidas e investigadas | {frecuencia_reporte_denuncias} | Comite de Auditoria | {responsable_reporte_denuncias} |
| Resultados de auditoria | {frecuencia_reporte_auditoria} | Directorio | {responsable_reporte_auditoria} |
| Actualizacion de riesgos | {frecuencia_reporte_riesgos} | Comite de Cumplimiento | {responsable_reporte_riesgos} |

### 8.2 Indicadores Clave (KPIs)
- Numero de denuncias recibidas
- Tiempo promedio de resolucion de casos
- Porcentaje de empleados capacitados
- Resultados de auditorias internas
- {kpi_adicionales}

---

## 9. RESPONSABILIDADES

### 9.1 Alta Direccion y Directorio
- Establecer el tono desde la cima
- Aprobar y revisar esta politica
- Asignar recursos adecuados
- Supervisar la efectividad del programa

### 9.2 {cargo_responsable_cumplimiento}
- Implementar y operar el programa anticorrupcion
- Realizar evaluaciones de riesgo
- Supervisar las investigaciones
- Reportar al Directorio

### 9.3 Todos los Colaboradores
- Conocer y cumplir esta politica
- Reportar sospechas de corrupcion
- Participar en capacitaciones
- Colaborar en investigaciones

---

## 10. SANCIONES

El incumplimiento de esta politica podra dar lugar a:
- Apercibimiento y capacitacion correctiva
- Suspension temporal
- Despido por justa causa
- Acciones legales civiles
- Denuncia penal ante las autoridades
- {sanciones_politica_anticorrupcion}

---

## 11. REVISION Y ACTUALIZACION

- Revision anual como minimo
- Revision inmediata ante cambios regulatorios significativos
- Actualizacion basada en resultados de auditorias y evaluaciones de riesgo

---

**Documento aprobado por:**  
Nombre: {nombre_aprobador_1}  
Cargo: {cargo_aprobador_1}  
Fecha: {fecha_aprobacion_1}  
Firma: _________________________

Nombre: {nombre_aprobador_2}  
Cargo: {cargo_aprobador_2}  
Fecha: {fecha_aprobacion_2}  
Firma: _________________________
"""""

# =============================================================================
# TEMPLATE 3: POLITICA AML (ANTILAVADO DE ACTIVOS)
# =============================================================================
POLITICA_AML_TEMPLATE = r"""# POLITICA DE PREVENCION DE LAVADO DE ACTIVOS Y FINANCIAMIENTO DEL TERRORISMO
## {empresa_nombre} ({empresa_sigla})

**Version:** {version}  
**Fecha de Aprobacion:** {fecha_aprobacion}  
**Proxima Revision:** {fecha_revision}  
**Norma de Referencia:** Ley 26.683, Ley 27.401, FATF 40 Recomendaciones, GAFISUD  
**Unidad de Informacion Financiera:** {UIF_entidad}  
**Clasificacion:** Documento de Cumplimiento Obligatorio

---

## 1. OBJETIVO Y ALCANCE

### 1.1 Objetivo
Establecer las directrices, procedimientos y controles para prevenir, detectar y reportar operaciones de lavado de activos (LA) y financiamiento del terrorismo (FT) en todas las actividades de {empresa_nombre}.

### 1.2 Alcance
Esta politica aplica a:
- Todas las unidades de negocio y sucursales de {empresa_nombre}
- Todas las transacciones y operaciones realizadas por la empresa
- Todos los colaboradores, directivos y terceros que actuen en nombre de la empresa
- Operaciones en {paises_operacion_aml}

### 1.3 Marco Normativo
- Ley 26.683 de Prevencion de la Insercion en el Lavado de Activos y del Financiamiento de Actividades Terroristas
- Ley 27.401 de Responsabilidad Penal Empresaria
- Resoluciones de la {UIF_entidad}
- Recomendaciones del FATF / GAFISUD
- {normas_aml_adicionales}

---

## 2. DEFINICIONES

| Termino | Definicion |
|---|---|
| **Lavado de Activos** | El proceso mediante el cual se buscan ocultar o disfrazar el origen ilicito de fondos o bienes, dandoles apariencia de legalidad |
| **Financiamiento del Terrorismo** | La provision o recaudacion de fondos, directa o indirectamente, con la intencion de que sean utilizados para cometer actos terroristas |
| **KYC (Conozca a Su Cliente)** | Proceso de identificacion y verificacion de la identidad de clientes y beneficiarios finales |
| **CDD (Debida Diligencia del Cliente)** | Evaluacion continua del perfil de riesgo y actividad del cliente |
| **EDD (Debida Diligencia Reforzada)** | Proceso de due diligence adicional para clientes de alto riesgo |
| **STR (Reporte de Operacion Sospechosa)** | Comunicacion obligatoria a la UI de operaciones que presenten indicios de LA o FT |
| **CTR (Reporte de Transaccion en Efectivo)** | Reporte obligatorio de transacciones en efectivo que superen el umbral legal ({umbral_ctr}) |
| **PEP (Persona Expuesta Politicamente)** | Persona que desempena o ha desempenado funciones publicas relevantes, y sus familiares y socios cercanos |
| **Beneficiario Final** | Persona fisica que posee o controla directa o indirectamente un cliente o una transaccion |
| **Operacion Sospechosa** | Transaccion o actividad que, por sus caracteristicas, patrones o circunstancias, sugiere que esta relacionada con LA o FT |
| **Listas de Sanciones** | Registros publicos de personas y entidades sancionadas por organismos nacionales e internacionales |
| {definiciones_aml_adicionales} |

---

## 3. KNOW YOUR CUSTOMER (KYC)

### 3.1 Identificacion del Cliente

#### 3.1.1 Personas Fisicas
Documentos requeridos:
- Documento de identidad oficial vigente (DNI, pasaporte, cedula)
- Comprobante de domicilio actualizado (no mayor a {antiguedad_comprobante} meses)
- Declaracion Jurada de actividad y origen de fondos
- {documentos_personas_fisicas_adicionales}

Datos a registrar:
- Nombre completo, nacionalidad, fecha de nacimiento
- DNI/Pasaporte/Numero de identificacion fiscal
- Domicilio real y legal
- Ocupacion, empleador o actividad economica principal
- Fuente primaria de fondos
- {datos_personas_fisicas_adicionales}

#### 3.1.2 Personas Juridicas
Documentos requeridos:
- Constancia de inscripcion en AFIP / Registro Publico de Comercio
- Estatuto social y ultima modificacion
- Acta de designacion de autoridades vigente
- Composicion accionaria completa (hasta beneficiarios finales)
- Ultimos estados financieros auditados
- DNI de todos los representantes legales y accionistas significativos

Datos a registrar:
- Razon social y nombre comercial
- CUIT/CUIL y numero de inscripcion
- Domicilio legal y operativo
- Objeto social
- Estructura accionaria y beneficiarios finales
- Representantes legales y apoderados

### 3.2 Verificacion de Identidad
La verificacion se realizara mediante al menos tres de los siguientes metodos:
1. Verificacion documental original (presencial o mediante tecnologia habilitada)
2. Verificacion en bases de datos oficiales
3. Consulta a bureaus de credito
4. Verificacion biometrica ({metodo_verificacion_biometrica})
5. {metodos_verificacion_adicionales}

### 3.3 Clasificacion de Riesgo del Cliente

| Nivel de Riesgo | Criterios | Due Diligence |
|---|---|---|
| **Bajo** | Personas fisicas, cuentas simples, bajo volumen | CDD estandar |
| **Medio** | Personas juridicas, cuentas comerciales | CDD estandar + revision periodica |
| **Alto** | PEPs, operaciones internacionales, alto volumen | EDD |
| **Muy Alto** | Operaciones con paises de alto riesgo, estructuras complejas | EDD + monitoreo intensivo |

---

## 4. DEBIDA DILIGENCIA DEL CLIENTE (CDD)

### 4.1 Perfil del Cliente
Para cada cliente se establecera un perfil que incluya:
- Tipo de cliente y naturaleza del negocio
- Origen esperado de fondos y patrimonio
- Patron esperado de transacciones
- Proposito de la cuenta o relacion comercial
- {perfil_cliente_adicional}

### 4.2 Monitoreo Continuo
- Revision periodica de la informacion del cliente ({frecuencia_revision_cdd})
- Analisis de transacciones contra el perfil esperado
- Actualizacion de informacion ante cambios significativos

### 4.3 Revision Periodica
| Nivel de Riesgo | Frecuencia de Revision |
|---|---|
| Bajo | {frecuencia_revision_bajo} |
| Medio | {frecuencia_revision_medio} |
| Alto | {frecuencia_revision_alto} |
| Muy Alto | {frecuencia_revision_muy_alto} |

---

## 5. DEBIDA DILIGENCIA REFORZADA (EDD)

### 5.1 Situaciones que Requieren EDD
- Cliente identificado como PEP
- Pais de origen o residencia en lista gris/negra FATF
- Estructura accionaria opaca o compleja
- Operaciones incompatibles con el perfil declarado
- Uso de intermediarios sin justificacion
- {situaciones_edd_adicionales}

### 5.2 Medidas de EDD
1. Aprobacion obligatoria del {cargo_aprobacion_edd}
2. Origen de fondos y patrimonio verificado documentalmente
3. Fuente de la riqueza confirmada
4. Proposito de la relacion comercial detallado
5. Monitoreo reforzado y frecuente de transacciones
6. Revision por el {comite_revision_edd}

### 5.3 Gestion de PEPs

#### 5.3.1 Identificacion de PEPs
- Verificacion al momento de la alta del cliente
- Busqueda en bases de datos publicas de PEPs
- Consulta a fuentes confiables de informacion
- {metodos_identificacion_pep}

#### 5.3.2 Categorias de PEPs
| Categoria | Ejemplos | Nivel de Riesgo |
|---|---|---|
| PEPs Nacionales | Funcionarios del gobierno nacional, legisladores | Alto |
| PEPs Provinciales | Funcionarios provinciales, legisladores provinciales | Alto |
| PEPs Municipales | Intendentes, concejales | Medio-Alto |
| PEPs Internacionales | Funcionarios de organizaciones internacionales | Alto |
| Familiares de PEPs | Conyuges, hijos, padres | Alto |
| Socios de PEPs | Asociados en negocios | Alto |
| Ex-PEPs | Funcionarios que cesaron en sus funciones | Medio-Alto |

---

## 6. REPORTES

### 6.1 Reporte de Operacion Sospechosa (STR)

#### 6.1.1 Indicadores de Sospecha
Se consideraran indicios de sospecha:
- Transacciones que no tienen justificacion economica logica
- Estructuracion de transacciones para evadir umbrales de reporte
- Movimientos inusuales en cuenta (altos depositos sin fuente identificable)
- Negocio que no coincide con el volumen de operaciones reportado
- Uso de multiples cuentas sin justificacion
- Transacciones rapidas de entrada y salida de fondos
- Negocio en efectivo incompatible con la actividad declarada
- {indicadores_sospecha_adicionales}

#### 6.1.2 Proceso de Reporte
1. **Identificacion**: El colaborador identifica una operacion sospechosa
2. **Evaluacion**: El Oficial de Cumplimiento evalua la sospecha
3. **Decision**: Se decide presentar o no el STR
4. **Presentacion**: Se presenta el STR ante la {UIF_entidad} dentro de los {plazo_str} dias habiles
5. **Confidencialidad**: La existencia del STR es estrictamente confidencial
6. **Archivo**: Se mantiene registro del STR y la investigacion interna

### 6.2 Reporte de Transacciones en Efectivo (CTR)
Se presentaran CTR por toda transaccion en efectivo que supere el monto de .

---

## 7. SISTEMA DE MONITOREO

### 7.1 Monitoreo de Transacciones
- Sistema automatizado de alertas: {sistema_monitoreo_aml}
- Reglas de deteccion basadas en perfil de riesgo del cliente
- Analisis de patrones de transacciones inusuales
- Cruzamiento de informacion con listas de sanciones
- {monitoreo_transacciones_adicional}

### 7.2 Alertas

| Tipo de Alerta | Frecuencia de Revision | Responsable |
|---|---|---|
| Alerta de transaccion inusual | {frecuencia_revision_alertas} | Oficial de Cumplimiento |
| Alerta de lista de sanciones | Inmediata | Oficial de Cumplimiento |
| Alerta de cambio de perfil | {frecuencia_revision_perfil} | Analista de Cumplimiento |
| Alerta de nuevo cliente de riesgo | {frecuencia_revision_nuevos} | Oficial de Cumplimiento |

---

## 8. CAPACITACION

### 8.1 Programa de Capacitacion
| Poblacion | Contenido | Frecuencia | Duracion |
|---|---|---|---|
| Todos los empleados | Prevencion de LA/FT basica | Anual | {duracion_capacitacion_basica} |
| Areas de alto riesgo | Detectar senales de alerta | Semestral | {duracion_capacitacion_avanzada} |
| Nuevo personal | Induccion AML | Al momento de ingreso | {duracion_induccion_aml} |
| Oficial de Cumplimiento | Actualizacion regulatoria | Trimestral | {duracion_capacitacion_oficial} |

---

## 9. ROL DEL OFICIAL DE CUMPLIMIENTO

### 9.1 Designacion
- Nombre: {nombre_oficial_cumplimiento}
- Cargo: {cargo_oficial_cumplimiento}
- Designacion: {fecha_designacion_oficial}

### 9.2 Funciones
1. Implementar, supervisar y actualizar la politica y procedimientos AML
2. Recibir, evaluar y procesar alertas del sistema de monitoreo
3. Presentar STR ante la {UIF_entidad}
4. Realizar la debida diligencia de clientes de riesgo
5. Capacitar al personal en prevencion de LA/FT
6. Mantener la informacion actualizada en bases de datos de cumplimiento
7. Reportar periodicamente a la Gerencia y al Directorio
8. Actuar como punto de contacto ante la {UIF_entidad}

### 9.3 Independencia
El Oficial de Cumplimiento tendra:
- Acceso directo a la Gerencia General y al Directorio
- Presupuesto independiente para el cumplimiento de sus funciones
- Proteccion contra represalias por sus decisiones profesionales

---

## 10. GESTION DOCUMENTAL

### 10.1 Retencion de Documentos
| Documento | Periodo de Retencion |
|---|---|
| Registros de identificacion de clientes | {retencion_identificacion} anios |
| Registros de transacciones | {retencion_transacciones} anios |
| STR presentados | {retencion_str} anios |
| Registros de capacitacion | {retencion_capacitacion} anios |

---

**Documento aprobado por:**

Nombre: {nombre_aprobador_aml}  
Cargo: {cargo_aprobador_aml}  
Fecha: {fecha_aprobacion_aml}  
Firma: _________________________
"""""

# =============================================================================
# TEMPLATE 4: POLITICA DE COMPRAS Y ADQUISICIONES
# =============================================================================
POLITICA_COMPRAS_TEMPLATE = r"""# POLITICA DE COMPRAS Y ADQUISICIONES
## {empresa_nombre} ({empresa_sigla})

**Version:** {version}  
**Fecha de Aprobacion:** {fecha_aprobacion}  
**Proxima Revision:** {fecha_revision}  
**Responsable:** {responsable_politica_compras}  
**Clasificacion:** Documento de Cumplimiento Obligatorio

---

## 1. OBJETIVO
Establecer lineamientos y procedimientos para garantizar que los procesos de compra y adquisicion de {empresa_nombre} se realicen de manera eficiente, transparente, etica y en cumplimiento con la normativa aplicable.

## 2. ALCANCE
Esta politica aplica a todas las compras y adquisiciones realizadas por {empresa_nombre}, incluyendo bienes, servicios, consultorias, obras y cualquier otra contraprestacion contractual.

## 3. PRINCIPIOS DE COMPRAS
- **Competencia**: Promover la competencia leal entre proveedores
- **Transparencia**: Procesos documentados y auditables
- **Eficiencia**: Optimizacion de recursos y tiempos
- **Cumplimiento**: Respeto a la normativa interna y externa
- **Sostenibilidad**: Consideracion de criterios ESG en las adquisiciones
- {principios_compras_adicionales}

---

## 4. CLASIFICACION DE COMPRAS

| Categoria | Monto (USD) | Descripcion | Requisitos |
|---|---|---|---|
| **Menor** | Hasta {umbral_compra_menor} | Bienes y servicios de bajo valor | 1 cotizacion, aprobacion del area |
| **Normal** | {umbral_compra_menor} - {umbral_compra_normal} | Compras recurrentes | 3 cotizaciones, aprobacion gerencial |
| **Importante** | {umbral_compra_normal} - {umbral_compra_importante} | Compras de significativo valor | Licitacion, comite evaluador |
| **Estrategica** | Mas de {umbral_compra_estrategica} | Compras de alto impacto | Licitacion publica/directa, aprobacion directiva |
| {categoria_adicional} | {umbral_categoria_adicional} | {descripcion_categoria_adicional} | {requisitos_categoria_adicional} |

---

## 5. FLUJOS DE APROBACION

### 5.1 Matriz de Autorizacion

| Monto (USD) | Aprobacion Requerida |
|---|---|
| Hasta {aprobacion_1} | {cargo_aprobacion_1} |
| {aprobacion_1} - {aprobacion_2} | {cargo_aprobacion_2} |
| {aprobacion_2} - {aprobacion_3} | {cargo_aprobacion_3} |
| {aprobacion_3} - {aprobacion_4} | {cargo_aprobacion_4} |
| Mas de {aprobacion_4} | {cargo_aprobacion_5} |

### 5.2 Proceso de Compra Estandar
1. **Solicitud**: El area solicitante completa la orden de compra con especificaciones tecnicas
2. **Validacion**: Verificacion de disponibilidad presupuestaria
3. **Cotizacion**: Obtencion de cotizaciones segun la categoria de compra
4. **Evaluacion**: Analisis comparativo de ofertas (precio, calidad, plazos, condiciones)
5. **Aprobacion**: Aprobacion segun matriz de autorizacion
6. **Orden de Compra**: Emision de la orden de compra formal
7. **Recepcion**: Verificacion de conformidad del bien o servicio
8. **Facturacion**: Conformacion de factura y registro contable
9. **Pago**: Proceso de pago segun condiciones acordadas
10. **Archivo**: Documentacion completa archivada

### 5.3 Licitacion
#### 5.3.1 Invitacion
- Minimo {minimo_proveedores_invitacion} proveedores invitados
- Bases de licitacion estandarizadas
- Plazo minimo de presentacion: {plazo_presentacion} dias habiles

#### 5.3.2 Evaluacion
- Comite evaluador compuesto por: {composicion_comite_evaluador}
- Criterios de evaluacion ponderados
- Analisis de costo total de propiedad (TCO)
- {criterios_evaluacion_adicionales}

#### 5.3.3 Adjudicacion
- Decision fundamentada y documentada
- Comunicacion a todos los participantes
- Periodo de reclamaciones: {periodo_reclamaciones} dias habiles

---

## 6. DEBIDA DILIGENCIA EN PROVEEDORES

### 6.1 Nivel Basico (Todos los proveedores)
- Verificacion de existencia legal e inscripcion fiscal
- Verificacion de listas de sanciones nacionales e internacionales
- Consulta de antecedentes en AFIP y registros publicos
- Declaracion jurada de cumplimiento etico
- Firma del codigo de conducta de proveedores

### 6.2 Nivel Intermedio (Compras > {umbral_nivel_intermedio_compras})
- Todo lo del nivel basico
- Analisis de solvencia financiera
- Verificacion de referencias comerciales
- Evaluacion de capacidades tecnicas
- Inspeccion de instalaciones (cuando aplique)

### 6.3 Nivel Avanzado (Contratos estrategicos > {umbral_nivel_avanzado_compras})
- Todo lo de los niveles anteriores
- Auditoria in situ
- Evaluacion de controles anticorrupcion del proveedor
- Verificacion de cumplimiento laboral y ambiental
- Clausulas de auditoria contractual

### 6.4 Lista de Proveedores Habilitados
- Registro centralizado de proveedores
- Calificacion periodica: {frecuencia_calificacion_proveedores}
- Proveedores excluidos mantenidos en lista negra
- {sistema_registro_proveedores}

---

## 7. CRITERIOS DE EVALUACION DE OFERTAS

| Criterio | Ponderacion | Descripcion |
|---|---|---|
| Precio | {ponderacion_precio}% | Costo total propuesto |
| Calidad Tecnica | {ponderacion_calidad}% | Cumplimiento de especificaciones |
| Plazo de Entrega | {ponderacion_plazo}% | Capacidad de cumplir tiempos |
| Experiencia | {ponderacion_experiencia}% | Historial y referencias |
| Condiciones Comerciales | {ponderacion_condiciones}% | Pago, garantias, soporte |
| Criterios ESG | {ponderacion_esg}% | Impacto ambiental y social |

---

## 8. PROHIBICIONES

### 8.1 En el Proceso de Compra
- Colusion entre proveedores o entre proveedores y personal de la empresa
- Conflictos de interes no declarados
- Solicitar o recibir favores, regalos o sobornos
- Modificar especificaciones para favorecer a un proveedor
- Fraccionar compras para evadir umbrales de aprobacion
- {prohibiciones_compras_adicionales}

---

## 9. REGISTROS Y DOCUMENTACION

### 9.1 Documentacion Obligatoria
- Solicitud de compra con especificaciones
- Cotizaciones recibidas
- Analisis comparativo
- Aprobaciones segun matriz de autorizacion
- Orden de compra
- Contrato o acuerdo marco
- Factura y comprobante de pago
- Acta de recepcion conformada

### 9.2 Retencion de Documentos
- Documentacion de compras: {retencion_docs_compras} anios
- Contratos: {retencion_contratos_compras} anios
- Registros de evaluacion: {retencion_evaluaciones} anios

---

## 10. SEGUIMIENTO Y AUDITORIA

- Auditorias periodicas de procesos de compra: {frecuencia_auditoria_compras}
- Revision de excepciones: {frecuencia_revision_excepciones}
- Reporte de indicadores a Direccion: {frecuencia_reporte_compras}
- {seguimiento_compras_adicional}
"""""

# =============================================================================
# TEMPLATE 5: POLITICA DE CONTRATACIONES
# =============================================================================
POLITICA_CONTRATACIONES_TEMPLATE = r"""# POLITICA DE CONTRATACIONES
## {empresa_nombre} ({empresa_sigla})

**Version:** {version}  
**Fecha de Aprobacion:** {fecha_aprobacion}  
**Proxima Revision:** {fecha_revision}  
**Responsable:** {responsable_politica_contrataciones}  
**Clasificacion:** Documento de Cumplimiento Obligatorio

---

## 1. OBJETIVO Y ALCANCE

### 1.1 Objetivo
Establecer las directrices para la celebracion, gestion y cierre de contratos que involucren obligaciones de {empresa_nombre}, asegurando la proteccion de los intereses de la empresa y el cumplimiento normativo.

### 1.2 Alcance
Esta politica cubre todos los tipos contractuales:
- Contratos de prestacion de servicios
- Contratos de obra
- Contratos de compraventa
- Contratos de locacion
- Contratos de consultoria
- Acuerdos de confidencialidad (NDA)
- {tipos_contratos_adicionales}

---

## 2. MATRIZ DE AUTORIZACION PARA CONTRATACIONES

| Tipo/Monto de Contrato | Negociacion | Aprobacion Final |
|---|---|---|
| Servicios generales hasta {umbral_contrato_1} | {responsable_negociacion_1} | {cargo_aprobacion_contrato_1} |
| Servicios generales {umbral_contrato_1} - {umbral_contrato_2} | {responsable_negociacion_2} | {cargo_aprobacion_contrato_2} |
| Servicios generales mas de {umbral_contrato_2} | {responsable_negociacion_3} | {cargo_aprobacion_contrato_3} |
| Consultoria estrategica | {responsable_negociacion_consultoria} | {cargo_aprobacion_consultoria} |
| Contratos internacionales | {responsable_negociacion_internacional} | {cargo_aprobacion_internacional} |

---

## 3. CLAUSULAS OBLIGATORIAS

### 3.1 Clausulas Anticorrupcion
Todo contrato debe incluir:
- Declaracion de cumplimiento de la Ley 27401 y normativa anticorrupcion aplicable
- Compromiso del contratista de no realizar pagos indebidos
- Auditoria por parte de {empresa_sigla} o sus auditores designados
- Obligacion de reportar sospechas de corrupcion
- Terminacion inmediata por incumplimiento de la clausula anticorrupcion

### 3.2 Clausula de Confidencialidad
- Alcance de la informacion confidencial
- Obligaciones de proteccion de la informacion
- Duracion de la obligacion de confidencialidad: {duracion_confidencialidad}
- Excepciones a la confidencialidad
- Consecuencias de la violacion de la confidencialidad

### 3.3 Clausula de Propiedad Intelectual
- Derechos de propiedad intelectual generados en la prestacion
- Cesion de derechos a {empresa_sigla} cuando aplique
- Licencias de uso
- Proteccion de know-how existente
- {clausula_propiedad_intelectual_adicional}

### 3.4 Clausula de Proteccion de Datos Personales
- Cumplimiento de la Ley 25.326 (Habeas Data)
- Obligaciones del encargado del tratamiento
- Medidas de seguridad de la informacion
- Notificacion de incidentes de seguridad
- {clausula_proteccion_datos_adicional}

### 3.5 Clausula de Cumplimiento Laboral
- Verificacion de relacion laboral del contratista con sus empleados
- Cumplimiento de obligaciones laborales y previsionales
- Seguro de responsabilidad civil y ART
- {clausula_cumplimiento_laboral_adicional}

### 3.6 Clausula de Seguro
- Tipos de seguro requeridos: {seguros_requeridos}
- Monto minimo de cobertura: {monto_seguro_minimo}
- Vigencia de las polizas
- Designacion de {empresa_sigla} como coasegurado (cuando aplique)

### 3.7 Clausula de Resolucion
- Causales de resolucion del contrato
- Procedimiento de notificacion
- Periodo de subsanacion: {periodo_subsanacion} dias
- Efectos de la resolucion

### 3.8 Clausula de Arbitraje
- Jurisdiccion competente: {jurisdiccion_competente}
- Tribunal arbitral: {tribunal_arbitral}
- Reglamento aplicable: {reglamento_arbitral}
- Idioma del arbitraje: {idioma_arbitral}

---

## 4. PROCESO DE CONTRATACION

### 4.1 Identificacion de Necesidad
1. El area solicitante identifica la necesidad y genera la solicitud formal
2. Se describe el alcance, entregables y plazos esperados
3. Se valida la disponibilidad presupuestaria

### 4.2 Evaluacion de Alternativas
- Analisis de make or buy (hacer internamente o contratar externamente)
- Evaluacion de proveedores existentes
- Identificacion de riesgos asociados

### 4.3 Seleccion del Proveedor
- Proceso de seleccion segun la matriz de autorizacion
- Debida diligencia del proveedor segun la Politica de Compras
- Evaluacion tecnica y economica

### 4.4 Negociacion
- Negociacion de terminos y condiciones comerciales
- Revision legal del contrato por {cargo_revision_legal}
- Ajustes y aprobaciones finales

### 4.5 Firma y Ejecucion
- Firma por personas autorizadas segun la matriz
- Registro del contrato en el sistema de gestion
- Comunicacion al area contratante
- Inicio de la supervision de ejecucion

### 4.6 Seguimiento y Cierre
- Monitoreo de indicadores de desempeno del contratista
- Revision de hitos y entregables
- Evaluacion de conformidad
- Cierre administrativo y archivado
- Evaluacion de desempeno del proveedor

---

## 5. TIPOS DE CONTRATOS

### 5.1 Contrato de Prestacion de Servicios
- Elementos minimos: alcance, entregables, plazos, honorarios, SLA
- Clausulas especificas: {clausulas_especificas_servicios}
- Modelos de contrato aprobados: {modelos_contrato_servicios}

### 5.2 Contrato de Consultoria
- Alcance detallado del estudio o asesoramiento
- Propiedad intelectual de los entregables
- Independencia del consultor
- {clausulas_especificas_consultoria}

### 5.3 Acuerdo Marco
- Condiciones generales aplicables
- Precios y descuentos
- Vigencia y renovacion
- {clausulas_especificas_acuerdo_marco}

---

## 6. GESTION DE RIESGOS CONTRACTUALES

### 6.1 Tipos de Riesgo
- Riesgo legal: cambios normativos, litigios
- Riesgo financiero: impago, insolvencia del contratista
- Riesgo operativo: incumplimiento de entregables, calidad
- Riesgo reputacional: asociacion con proveedores no eticos

### 6.2 Medidas de Mitigacion
- Seguros de responsabilidad civil
- Cartas de fianza o garantias
- Pago por hitos verificados
- Clausulas de penalidad
- {medidas_mitigacion_contractual_adicionales}
"""""

# =============================================================================
# TEMPLATE 6: POLITICA DE CONFLICTOS DE INTERES
# =============================================================================
POLITICA_CONFLICTOS_TEMPLATE = r"""# POLITICA DE CONFLICTOS DE INTERES
## {empresa_nombre} ({empresa_sigla})

**Version:** {version}  
**Fecha de Aprobacion:** {fecha_aprobacion}  
**Proxima Revision:** {fecha_revision}  
**Responsable:** {responsable_politica_conflictos}  
**Clasificacion:** Documento de Cumplimiento Obligatorio

---

## 1. OBJETIVO
Establecer un marco para identificar, prevenir, gestionar y monitorear las situaciones de conflicto de interes que puedan comprometer la imparcialidad, objetividad e integridad en las decisiones de {empresa_nombre}.

## 2. ALCANCE
Aplica a todos los directivos, gerentes, empleados, miembros del Directorio, consultores y contratistas que actuen en nombre de la empresa.

## 3. DEFINICION DE CONFLICTO DE INTERES
Un conflicto de interes existe cuando un colaborador tiene un interes personal, financiero o de otra naturaleza que pueda influir (o parecer influir) de manera objetiva en el desempeno de sus funciones profesionales.

### 3.1 Tipos de Conflictos

#### 3.1.1 Conflictos Economicos
- Intereses financieros en proveedores, clientes o competidores
- Inversiones personales en negocios del sector
- Participacion en el capital de empresas relacionadas
- {tipos_conflictos_economicos}

#### 3.1.2 Conflictos Familiares
- Relaciones familiares con empleados de la empresa
- Relaciones familiares con proveedores, clientes o competidores
- Intereses familiares en negocios del sector
- {tipos_conflictos_familiares}

#### 3.1.3 Conflictos de Lealtad
- Obligaciones simultaneas con la empresa y con terceros
- Ex-empleados con obligaciones de no competencia
- Actividades paralelas no autorizadas
- {tipos_conflictos_lealtad}

---

## 4. DECLARACION DE CONFLICTOS DE INTERES

### 4.1 Obligacion de Declaracion
Todo colaborador debe declarar:
- **Al momento de incorporarse**: Cualquier situacion de conflicto existente
- **Anualmente**: Mediante la declaracion jurada de conflictos
- **Cuando surjan nuevas circunstancias**: Dentro de los {plazo_declaracion_nuevas} dias habiles
- **Antes de participar en una decision**: Si tiene un conflicto concreto

### 4.2 Formulario de Declaracion
El formulario incluira:
- Datos del colaborador y su cargo
- Descripcion del conflicto actual o potencial
- Relacion con la empresa (proveedor, cliente, competidor)
- Monto economico involucrado (si aplica)
- Relacion familiar con terceros involucrados
- {campos_formulario_adicionales}

### 4.3 Proceso de Declaracion
1. Completar el formulario de declaracion
2. Presentar al {cargo_receptor_declaracion}
3. Evaluacion por el Comite de Etica ({plazo_evaluacion_conflictos} dias habiles)
4. Comunicacion de la decision al colaborador
5. Registro en el sistema de gestion de conflictos

---

## 5. GESTION DE CONFLICTOS DE INTERES

### 5.1 Medidas de Gestion segun Gravedad

| Nivel de Gravedad | Medidas Aplicables |
|---|---|
| **Bajo** | Registro, monitoreo, declaracion publica |
| **Medio** | Abstencion en decisiones especificas, supervision adicional |
| **Alto** | Reasignacion de responsabilidades, restriccion de acceso a informacion |
| **Muy Alto** | Separacion del area, terminacion de la relacion comercial/laboral |

### 5.2 Proceso de Gestion
1. **Evaluacion**: El Comite de Etica evalua la gravedad del conflicto
2. **Plan de Mitigacion**: Se define el plan de accion especifico
3. **Implementacion**: Se ejecutan las medidas acordadas
4. **Monitoreo**: Seguimiento periodico de la situacion
5. **Re-evaluacion**: Cuando surjan nuevas circunstancias

### 5.3 Excepciones
En casos excepcionales, el Directorio podra autorizar la continuacion de una relacion comercial con un conflicto declarado, siempre que:
- El conflicto sea menor y este adecuadamente mitigado
- No exista un riesgo material para la empresa
- Se documente la justificacion y las condiciones
- {condiciones_excepcion}

---

## 6. PROHIBICIONES ABSOLUTAS
Esta terminantemente prohibido:
- Tomar decisiones donde se tenga un interes personal sin declararlo
- Dirigir o participar en negocios que compitan con los de la empresa
- Utilizar la posicion corporativa para obtener beneficios personales
- Aceptar o ofrecer empleo que influya en decisiones de negocio
- No declarar un conflicto de interes conocido
- {prohibiciones_conflictos_adicionales}

---

## 7. SEGUIMIENTO Y MONITOREO

- Registro centralizado de conflictos declarados
- Revision anual de todos los conflictos activos
- Auditoria aleatoria de declaraciones
- Reporte al Directorio sobre el estado de conflictos: {frecuencia_reporte_conflictos}
- {seguimiento_conflictos_adicional}
"""""

# =============================================================================
# TEMPLATE 7: POLITICA DE HOSPITALIDADES
# =============================================================================
POLITICA_HOSPITALIDADES_TEMPLATE = r"""# POLITICA DE HOSPITALIDADES Y ENTRETENIMIENTO
## {empresa_nombre} ({empresa_sigla})

**Version:** {version}  
**Fecha de Aprobacion:** {fecha_aprobacion}  
**Proxima Revision:** {fecha_revision}  
**Responsable:** {responsable_politica_hospitalidades}  
**Clasificacion:** Documento de Cumplimiento

---

## 1. OBJETIVO
Establecer los limites y procedimientos para ofrecer y recibir hospitalidades (comidas, eventos, viajes, entretenimiento) de manera etica y transparente, evitando que estas puedan ser percibidas como intentos de influir en decisiones de negocio.

## 2. ALCANCE
Aplica a todos los colaboradores de {empresa_nombre} al ofrecer o recibir hospitalidades en el contexto de actividades de negocio.

## 3. DEFINICION
**Hospitalidad**: Gastos de representacion que incluyen comidas, cenas, eventos sociales, espectaculos, actividades deportivas, viajes y alojamiento ofrecidos o recibidos en el contexto de una relacion comercial.

---

## 4. LIMITES DE HOSPITALIDADES

### 4.1 Hospitalidades Ofrecidas
| Tipo de Hospitalidad | Limite por Persona | Frecuencia Maxima por Destinatario |
|---|---|---|
| Comida de negocios | {limite_comida_ofrecida} | {frecuencia_comida_ofrecida} |
| Evento de representacion | {limite_evento_ofrecido} | {frecuencia_evento_ofrecido} |
| Entretenimiento | {limite_entretenimiento_ofrecido} | {frecuencia_entretenimiento_ofrecido} |
| Viaje y alojamiento | Requiere aprobacion previa | {frecuencia_viaje_ofrecido} |

### 4.2 Hospitalidades Recibidas
| Tipo de Hospitalidad | Limite sin Reportar | Requiere Aprobacion |
|---|---|---|
| Comida de negocios | {limite_comida_recibida} | Si supera {umbral_aprobacion_comida} |
| Evento de representacion | {limite_evento_recibido} | Siempre |
| Entretenimiento | {limite_entretenimiento_recibido} | Si supera {umbral_aprobacion_entretenimiento} |
| Viaje y alojamiento | {limite_viaje_recibido} | Siempre |

---

## 5. APROBACIONES

| Monto de la Hospitalidad | Aprobacion Requerida |
|---|---|
| Hasta {aprobacion_hospitalidad_1} | {cargo_aprobacion_hospitalidad_1} |
| {aprobacion_hospitalidad_1} - {aprobacion_hospitalidad_2} | {cargo_aprobacion_hospitalidad_2} |
| Mas de {aprobacion_hospitalidad_2} | {cargo_aprobacion_hospitalidad_3} |

### 5.1 Proceso de Aprobacion
1. Solicitar aprobacion previa al {cargo_solicitud_aprobacion}
2. Completar el formulario de hospitalidad
3. Esperar aprobacion antes de comprometer el gasto
4. Registrar la hospitalidad en el sistema
5. Archivar documentacion de respaldo

---

## 6. PROHIBICIONES
- Hospitalidades a funcionarios publicos en cualquier circunstancia
- Hospitalidades durante procesos licitatorios o de contratacion activos
- Viajes pagados por terceros sin justificacion de negocio
- Hospitalidades que excedan la razonabilidad comercial
- Uso de fondos no autorizados
- {prohibiciones_hospitalidades_adicionales}

---

## 7. REGISTRO Y DOCUMENTACION
- Registro obligatorio en el {sistema_registro_hospitalidades} dentro de los {plazo_registro_hospitalidad} dias
- Documentacion de respaldo: justificacion de negocio, asistentes, agenda
- Retencion de registros: {retencion_registros_hospitalidad} anios
- Acceso para auditoria interna y externa
"""""

# =============================================================================
# TEMPLATE 8: POLITICA DE REGALOS
# =============================================================================
POLITICA_REGALOS_TEMPLATE = r"""# POLITICA DE REGALOS Y ATENCIONES
## {empresa_nombre} ({empresa_sigla})

**Version:** {version}  
**Fecha de Aprobacion:** {fecha_aprobacion}  
**Proxima Revision:** {fecha_revision}  
**Responsable:** {responsable_politica_regalos}  
**Clasificacion:** Documento de Cumplimiento

---

## 1. OBJETIVO
Establecer los limites, procedimientos y controles para ofrecer y recibir regalos de manera etica, evitando que puedan ser percibidos como sobornos o intentos de influir indecidamente en decisiones de negocio.

## 2. ALCANCE
Aplica a todos los colaboradores de {empresa_nombre} al ofrecer o recibir regalos en cualquier contexto.

## 3. DEFINICION
**Regalo**: Cualquier bien, servicio, favor, descuento, condonacion de deuda u otro beneficio ofrecido o recibido sin contraprestacion directa, incluyendo:
- Articulos fisicos (electronicos, vinos, flores, etc.)
- Tarjetas de regalo o vales
- Entradas a eventos
- Descuentos o beneficios
- Servicios personales
- {definiciones_regalo_adicionales}

---

## 4. LIMITES

### 4.1 Regalos Ofrecidos
| Categoria de Destinatario | Limite Individual | Limite Anual por Destinatario | Requiere Aprobacion |
|---|---|---|---|
| Clientes | {limite_cliente_ofrecido} | {limite_cliente_anual} | Si supera {umbral_aprobacion_regalo} |
| Proveedores | {limite_proveedor_ofrecido} | {limite_proveedor_anual} | Si supera {umbral_aprobacion_regalo} |
| Funcionarios publicos | **PROHIBIDO** | **PROHIBIDO** | N/A |
| Empleados internos | {limite_empleado_ofrecido} | {limite_empleado_anual} | No |

### 4.2 Regalos Recibidos
| Categoria de Remitente | Limite sin Reportar | Limite Maximo Aceptable | Accion |
|---|---|---|---|
| Clientes | {limite_cliente_recibido} | {limite_cliente_maximo} | Reportar si supera umbral |
| Proveedores | {limite_proveedor_recibido} | {limite_proveedor_maximo} | Reportar y posiblemente devolver |
| Funcionarios publicos | {limite_funcionario_recibido} | N/A | Devolver siempre |
| Empleados internos | {limite_empleado_recibido} | {limite_empleado_maximo} | Reportar si supera umbral |

---

## 5. PROCESO DE APROBACION

### 5.1 Regalos Ofrecidos
1. El colaborador identifica la necesidad del regalo
2. Completar el formulario de solicitud de regalo
3. Obtener aprobacion del {cargo_aprobacion_regalo_ofrecido}
4. Adquirir el regalo dentro de los limites
5. Registrar en el {sistema_registro_regalos}

### 5.2 Regalos Recibidos
1. El colaborador recibe el regalo
2. Evaluar si excede los limites establecidos
3. Si excede: reportar al {cargo_reporte_regalo_recibido}
4. Decision: aceptar, devolver o donar
5. Registrar en el sistema

---

## 6. PROHIBICIONES ABSOLUTAS
- Regalos en efectivo o equivalentes (tarjetas de regalo, vales) a terceros
- Regalos a funcionarios publicos en cualquier monto o circunstancia
- Regalos durante procesos licitatorios o de contratacion
- Regalos que no esten debidamente registrados
- Regalos personales que involucren fondos de la empresa
- Regalos a auditores externos durante la auditoria
- Regalos que excedan la razonabilidad comercial
- {prohibiciones_regalos_adicionales}

---

## 7. REGISTRO

### 7.1 Informacion a Registrar
- Fecha del regalo
- Descripcion del regalo y valor estimado
- Nombre y cargo del destinatario/remitente
- Empresa del destinatario/remitente
- Justificacion del regalo
- Aprobaciones obtenidas

### 7.2 Plazos de Registro
- Regalos ofrecidos: {plazo_registro_ofrecido} dias habiles
- Regalos recibidos: {plazo_registro_recibido} dias habiles

### 7.3 Sistema de Registro
- Plataforma: {sistema_registro_regalos}
- Acceso: Todos los colaboradores
- Administrador: {administrador_registro_regalos}
- Auditoria: {frecuencia_auditoria_regalos}

---

## 8. CONSECUENCIAS DEL INCUMPLIMIENTO
- Primer incidente: Apercibimiento y capacitacion correctiva
- Segundo incidente: Suspension temporal
- Incumplimientos graves: Despido por justa causa
- Incumplimientos que involucren funcionarios publicos: Denuncia penal
- {consecuencias_regalos_adicionales}
"""""

# =============================================================================
# TEMPLATE 9: CANAL DE DENUNCIAS Y ALERTAS
# =============================================================================
CANAL_DENUNCIAS_TEMPLATE = r"""# CANAL DE DENUNCIAS Y ALERTAS
## {empresa_nombre} ({empresa_sigla})

**Version:** {version}  
**Fecha de Aprobacion:** {fecha_aprobacion}  
**Proxima Revision:** {fecha_revision}  
**Responsable:** {responsable_canal_denuncias}  
**Operado Por:** {operador_canal}  
**Clasificacion:** Documento de Cumplimiento Obligatorio

---

## 1. OBJETIVO Y ALCANCE

### 1.1 Objetivo
Establecer un canal seguro, accesible, confidencial y, cuando sea posible, anonimo para que cualquier persona pueda reportar irregularidades, incumplimientos normativos, conductas poco eticas o situaciones que comprometan la integridad de {empresa_nombre}.

### 1.2 Alcance
Este canal esta abierto a:
- Empleados y ex-empleados de {empresa_sigla}
- Proveedores, contratistas y consultores
- Clientes y usuarios
- Socios de negocio
- Cualquier persona que tenga conocimiento de una irregularidad

### 1.3 Marco Normativo
- Ley 27401 de Responsabilidad Penal Empresaria
- ISO 37301 - Sistemas de Gestion de Cumplimiento
- Directiva Europea 2019/1937 (referencia)
- Legislacion laboral aplicable sobre proteccion de denunciantes
- {normas_canal_adicionales}

---

## 2. CANALES DISPONIBLES

### 2.1 Canales de Reporte

| Canal | Disponibilidad | Anonimato | Idiomas |
|---|---|---|---|
| **Linea Etica Telefonica** | 24/7 | Opcional | {idiomas_telefono} |
| **Email Directo** | 24/7 | Opcional | {idiomas_email} |
| **Plataforma Web Segura** | 24/7 | Si | {idiomas_web} |
| **App Movil** | 24/7 | Si | {idiomas_app} |
| **Correo Fisico** | Horario laboral | No | {idiomas_fisico} |
| **Presencial** | Horario laboral | No | {idiomas_presencial} |

### 2.2 Datos de Contacto

**Linea Etica Telefonica:**
- Argentina: {telefono_argentina}
- Internacional: {telefono_internacional}
- Horario: 24 horas, 7 dias

**Email:**
- {email_canal_etica}

**Plataforma Web:**
- URL: {url_canal_etica}
- Certificado de seguridad: {certificado_seguridad}

**Correo Fisico:**
- Direccion: {direccion_correo_fisico}
- Destinatario: {destinatario_correo_fisico}

**Presencial:**
- Oficina: {oficina_presencial}
- Horario: {horario_presencial}
- Contacto: {contacto_presencial}

---

## 3. TEMAS QUE PUEDEN REPORTARSE

### 3.1 Categorias de Reporte
- **Corrupcion y sobornos**: Pagos indebidos, colusion, fraude
- **Lavado de activos**: Operaciones sospechosas, evasion de reportes
- **Fraude y irregularidades contables**: Manipulacion de registros, apropiacion indebida
- **Conflictos de interes**: Intereses personales no declarados
- **Violaciones a politicas internas**: Incumplimiento de codigos y politicas
- **Riesgos laborales**: Condiciones inseguras, acoso, discriminacion
- **Riesgos ambientales**: Contaminacion, vertidos, incumplimiento ambiental
- **Ciberseguridad**: Brechas, accesos no autorizados, robo de datos
- **Violaciones a derechos humanos**: {violaciones_dh}
- **Cualquier otra irregularidad**: {otras_irregularidades}

### 3.2 Exclusiones
El canal no esta disenado para:
- Consultas generales sobre la empresa
- Solicitudes de informacion comercial
- Reclamos de clientes (usar canal de atencion al cliente)
- Propuestas de negocio
- {exclusiones_canal}

---

## 4. PROCESO DE GESTION DE DENUNCIAS

### 4.1 Etapa 1: Recepcion y Registro
**Plazo:** Inmediato
- Recepcion del reporte por el Canal de Denuncias
- Asignacion de numero de caso unico
- Verificacion de informacion recibida
- Clasificacion preliminar por tipo y gravedad
- Confirmacion de recepcion al denunciante (si no es anonimo)

### 4.2 Etapa 2: Evaluacion Preliminar
**Plazo:** {plazo_evaluacion_preliminar} dias habiles
- Verificacion de verosimilitud del reporte
- Evaluacion de la gravedad potencial
- Determinacion del alcance de la investigacion necesaria
- Identificacion de riesgos inmediatos que requieran accion urgente
- Designacion del investigador responsable

### 4.3 Etapa 3: Investigacion
**Plazo:** {plazo_investigacion} dias habiles (prorrogable segun complejidad)
- Recopilacion de evidencias
- Entrevistas con testigos y partes involucradas
- Analisis documental
- Analisis financiero (cuando aplique)
- Peritaje tecnico (cuando aplique)
- {pasos_investigacion_adicionales}

### 4.4 Etapa 4: Hallazgos y Conclusiones
- Documentacion de evidencias obtenidas
- Determinacion de hechos probados
- Identificacion de responsabilidades
- Evaluacion del dano causado o potencial
- Recomendaciones de accion

### 4.5 Etapa 5: Acciones Correctivas
- Medidas disciplinarias (segun la gravedad)
- Acciones correctivas sistemicas
- Mejoras en controles y procesos
- Comunicacion a autoridades (cuando sea obligatorio)
- {acciones_correctivas_adicionales}

### 4.6 Etapa 6: Comunicacion y Cierre
- Informacion al denunciante sobre el resultado (sin perjuicio de la confidencialidad)
- Documentacion completa del caso
- Actualizacion de la base de datos
- Cierre administrativo del caso
- Seguimiento post-cierre: {plazo_seguimiento_post} meses

---

## 5. PROTECCION AL DENUNCIANTE

### 5.1 Principios de Proteccion
- **Confidencialidad**: La identidad del denunciante sera protegida en la mayor medida posible
- **No Represalias**: Esta estrictamente prohibido tomar represalias contra quien denuncie de buena fe
- **Buena Fe**: Se presume la buena fe del denunciante salvo prueba en contrario
- **Proteccion Legal**: El denunciante de buena fe esta amparado por la legislacion vigente

### 5.2 Formas de Represalias Prohibidas
- Despido, suspension o reduccion de funciones
- Discriminacion en remuneracion, promociones o capacitacion
- Acoso, hostigamiento o malos tratos
- Reasignacion punitiva
- Cualquier medida que perjudique al denunciante
- {formas_represalias_adicionales}

### 5.3 Consecuencias para Tomadores de Represalias
- Apercibimiento formal
- Suspension temporal
- Despido por justa causa
- Acciones legales por danos y perjuicios
- {consecuencias_represalias}

### 5.4 Denuncias Temerarias
Las denuncias formuladas con conocimiento de su falsedad darian lugar a:
- Acciones disciplinarias contra el denunciante
- Acciones legales por danos y perjuicios
- Denuncia penal por denuncia falsa (cuando aplique)
- {consecuencias_denuncias_temerarias}

---

## 6. CONFIDENCIALIDAD

### 6.1 Informacion Confidencial
- Identidad del denunciante
- Identidad de los investigados
- Evidencia y hallazgos de la investigacion
- Estrategia de investigacion
- Contenido de las entrevistas

### 6.2 Acceso Restringido
Solo tendran acceso al caso:
- Investigador designado
- {cargo_acceso_caso_1}
- {cargo_acceso_caso_2}
- Asesor legal externo (cuando aplique)
- Auditoria interna (cuando aplique)

### 6.3 Medidas de Proteccion
- Cifrado de la informacion del caso
- Acceso restringido al sistema de gestion
- Prohibicion de copia no autorizada
- Destruccion segura de documentos fisicos
- {medidas_proteccion_adicionales}

---

## 7. REPORTES Y METRICAS

### 7.1 Reportes Periodicos

| Reporte | Frecuencia | Destinatario |
|---|---|---|
| Resumen estadistico de casos | {frecuencia_reporte_estadistico} | {destinatario_reporte_estadistico} |
| Casos criticos | Inmediato | Directorio |
| Tendencias y patrones | {frecuencia_reporte_tendencias} | Comite de Cumplimiento |
| Estado de casos abiertos | {frecuencia_reporte_estado} | Gerencia General |

### 7.2 Indicadores Clave
- Numero total de denuncias recibidas
- Distribucion por categoria
- Tiempo promedio de resolucion
- Porcentaje de casos resueltos
- Resultados de investigaciones
- {indicadores_adicionales}

---

## 8. OPERACION DEL CANAL

### 8.1 Equipo Responsable
- Director del Canal: {director_canal}
- Investigadores: {equipo_investigacion}
- Asesoramiento Legal: {asesor_legal_canal}
- Soporte Tecnologico: {soporte_tecnologico_canal}

### 8.2 Capacitacion del Equipo
- Capacitacion inicial: {horas_capacitacion_inicial} horas
- Capacitacion continua: {horas_capacitacion_continua} horas/ano
- Certificacion en investigacion de fraudes: {certificacion_investigacion}
- Actualizacion normativa: {frecuencia_actualizacion_normativa}
"""""

# =============================================================================
# TEMPLATE 10: PROTECCION DE DATOS PERSONALES
# =============================================================================
PROTECCION_DATOS_TEMPLATE = r"""# POLITICA DE PROTECCION DE DATOS PERSONALES
## {empresa_nombre} ({empresa_sigla})

**Version:** {version}  
**Fecha de Aprobacion:** {fecha_aprobacion}  
**Proxima Revision:** {fecha_revision}  
**Responsable:** {responsable_proteccion_datos}  
**Norma de Referencia:** Ley 25.326 (Habeas Data), RGPD (donde aplique)  
**Clasificacion:** Documento de Cumplimiento Obligatorio

---

## 1. OBJETIVO Y ALCANCE

### 1.1 Objetivo
Establecer las directrices para la recoleccion, almacenamiento, uso, transferencia y eliminacion de datos personales de {empresa_nombre}, garantizando el derecho a la privacidad y la proteccion de datos de los titulares.

### 1.2 Alcance
Esta politica aplica a:
- Datos de clientes, proveedores y socios de negocio
- Datos de empleados y postulantes
- Datos de visitantes y usuarios de plataformas digitales
- Cualquier dato personal procesado por {empresa_sigla}
- Operaciones en {paises_operacion_datos}

### 1.3 Marco Normativo
- Ley 25.326 de Proteccion de Datos Personales
- Reglamento (UE) 2016/679 (RGPD) - donde aplique
- Ley 27.264 de Habeas Data
- {normas_datos_adicionales}

---

## 2. DEFINICIONES

| Termino | Definicion |
|---|---|
| **Dato Personal** | Toda informacion sobre una persona fisica que la identifica o la hace identificable |
| **Dato Sensible** | Datos que revelan origen racial/etnico, opiniones politicas, religiosas, sindicales, salud, vida sexual, datos geneticos o biometricos |
| **Titular** | La persona fisica a quien se refieren los datos personales |
| **Responsable** | {empresa_nombre}, quien decide sobre el tratamiento de los datos |
| **Encargado** | Tercero que trata datos por cuenta del responsable |
| **Tratamiento** | Cualquier operacion realizada con datos personales (recoleccion, almacenamiento, uso, transferencia, eliminacion) |
| **Consentimiento** | Manifestacion de voluntad del titular para el tratamiento de sus datos |
| **Habeas Data** | Derecho del titular a conocer, actualizar, rectificar y suprimir sus datos |
| **Anonimizacion** | Proceso de eliminacion irreversible de toda informacion que permita identificar al titular |
| {definiciones_datos_adicionales} |

---

## 3. PRINCIPIOS DE TRATAMIENTO

### 3.1 Principio de Legalidad
El tratamiento de datos personales solo se realizara cuando exista una base legal: consentimiento del titular, obligacion legal, interes legitimo u otra base prevista en la ley.

### 3.2 Principio de Calidad
Los datos personales deben ser exactos, completos y actualizados. Se tomaran medidas razonables para suprimir o rectificar datos inexactos.

### 3.3 Principio de Finalidad
Los datos personales seran recolectados y tratados para fines determinados, explicitos y legitimos. No seran tratados de manera incompatible con dichos fines.

### 3.4 Principio de Libertad
El tratamiento de datos sensibles solo podra realizarse con consentimiento expreso del titular, salvo excepciones legales.

### 3.5 Principio de Gratuidad
El ejercicio de los derechos ARCO (Acceso, Rectificacion, Cancelacion y Oposicion) sera gratuito, salvo en los casos previstos por la ley.

### 3.6 Principio de Seguridad
Se adoptaran las medidas tecnicas, organizativas y legales necesarias para garantizar la seguridad de los datos personales y evitar su alteracion, perdida, tratamiento no autorizado o acceso no autorizado.

### 3.7 Principio de Confidencialidad
Las personas que tengan acceso a datos personales tendran obligacion de mantener la confidencialidad sobre los mismos.

---

## 4. DERECHOS ARCO

### 4.1 Derecho de Acceso
El titular tiene derecho a:
- Conocer que datos personales son tratados por {empresa_sigla}
- Conocer la finalidad del tratamiento
- Conocer a quien se transfieren los datos
- Obtener una copia de sus datos personales

### 4.2 Derecho de Rectificacion
El titular tiene derecho a:
- Rectificar datos personales inexactos
- Completar datos personales incompletos
- Actualizar sus datos personales

### 4.3 Derecho de Cancelacion
El titular tiene derecho a:
- Solicitar la eliminacion de sus datos personales cuando ya no sean necesarios
- Solicitar la supresion cuando retire su consentimiento
- {condiciones_cancelacion}

### 4.4 Derecho de Oposicion
El titular tiene derecho a:
- Oponerse al tratamiento de sus datos personales
- Solicitar la interrupcion del tratamiento
- {condiciones_oposicion}

### 4.5 Proceso de Ejercicio de Derechos
1. Presentacion de solicitud al {email_derechos_arco}
2. Verificacion de identidad del titular
3. Respuesta dentro de los {plazo_respuesta_arco} dias habiles
4. Implementacion de la accion solicitada
5. Confirmacion al titular
6. Registro de la solicitud y su resolucion

---

## 5. CONSENTIMIENTO

### 5.1 Requisitos del Consentimiento
El consentimiento debe ser:
- **Libre**: Sin presion ni coaccion
- **Informado**: El titular conoce la finalidad y alcance del tratamiento
- **Especifico**: Para cada finalidad especifica
- **Expreso**: Debe manifestarse de forma inequivoca
- **Revocable**: El titular puede retirar su consentimiento en cualquier momento

### 5.2 Formas de Obtencion del Consentimiento
- Formularios fisicos o digitales firmados
- Casillas de verificacion (no pre-marcadas)
- Consentimiento electronico con firma digital
- {formas_consentimiento_adicionales}

### 5.3 Excepciones al Consentimiento
- Obligacion legal de tratamiento
- Ejecucion de un contrato
- Proteccion de la vida o integridad fisica
- {excepciones_consentimiento}

---

## 6. TRANSFERENCIAS INTERNACIONALES

### 6.1 Regla General
La transferencia internacional de datos personales solo se realizara cuando:
- El pais destino tenga un nivel de proteccion adecuado
- Se obtenga el consentimiento expreso del titular
- Exista una obligacion legal
- Se garanticen medidas de seguridad adecuadas

### 6.2 Países con Nivel de Proteccion Adecuado
{lista_paises_adecuados}

### 6.3 Garantias para Transferencias
- Clausulas contractuales estandar
- Certificaciones de adecuacion
- Reglas corporativas vinculantes
- {garantias_transferencias}

---

## 7. SEGURIDAD DE LOS DATOS

### 7.1 Medidas Tecnicas
- Cifrado de datos en transito y en reposo
- Control de acceso basado en roles
- Autenticacion multifactor para sistemas sensibles
- Monitoreo y registro de accesos
- Copias de seguridad periodicas
- {medidas_tecnicas_adicionales}

### 7.2 Medidas Organizativas
- Politica de acceso con principio de minimo privilegio
- Capacitacion obligatoria en proteccion de datos
- Acuerdos de confidencialidad del personal
- Procedimientos de respuesta a incidentes
- {medidas_organizativas_adicionales}

### 7.3 Medidas Legales
- Clausulas de proteccion de datos en contratos con terceros
- Acuerdos de procesamiento de datos
- Polizas de seguro de ciber-responsabilidad
- {medidas_legales_adicionales}

---

## 8. REGISTRO DE TRATAMIENTOS

### 8.1 Contenido del Registro
Para cada actividad de tratamiento se registrara:
- Categoria de datos personales
- Categoria de titulares
- Finalidad del tratamiento
- Base legal del tratamiento
- Destinatarios o categorias de destinatarios
- Transferencias internacionales
- Periodo de conservacion
- {campos_registro_adicionales}

### 8.2 Mantenimiento del Registro
- Actualizacion permanente
- Acceso del Responsable de Proteccion de Datos
- Disponibilidad para la autoridad de control
- {mantenimiento_registro_adicional}

---

## 9. BRECHAS DE SEGURIDAD

### 9.1 Definicion
Una brecha de seguridad es toda violacion de la seguridad que provoque la destruccion, perdida, alteracion, divulgacion no autorizada o acceso accidental a datos personales.

### 9.2 Respuesta a Brechas
1. **Deteccion e Identificacion**: {plazo_deteccion_brecha}
2. **Contencion**: Medidas inmediatas para limitar el alcance
3. **Evaluacion**: Determinacion del tipo y alcance de la brecha
4. **Notificacion a la Autoridad**: Dentro de las {plazo_notificacion_autoridad} horas si existe riesgo para derechos
5. **Notificacion al Titular**: Cuando exista riesgo alto para los titulares
6. **Remediacion**: Implementacion de medidas correctivas
7. **Documentacion**: Registro completo de la brecha y su gestion
8. **Lecciones Aprendidas**: Actualizacion de controles y procedimientos

---

## 10. ROLES Y RESPONSABILIDADES

### 10.1 Responsable de Proteccion de Datos
- Nombre: {nombre_rpd}
- Cargo: {cargo_rpd}
- Email: {email_rpd}
- Funciones: Supervisar el cumplimiento de esta politica y la normativa

### 10.2 Areas Responsables
- TI: Seguridad de la informacion y proteccion tecnica
- Legal: Asesoramiento normativo y contractual
- RRHH: Proteccion de datos de empleados
- Negocio: Tratamiento adecuado en procesos operativos
"""""

# =============================================================================
# TEMPLATE 11: POLITICA DE CIBERSEGURIDAD
# =============================================================================
CIBERSEGURIDAD_TEMPLATE = r"""# POLITICA DE CIBERSEGURIDAD
## {empresa_nombre} ({empresa_sigla})

**Version:** {version}  
**Fecha de Aprobacion:** {fecha_aprobacion}  
**Proxima Revision:** {fecha_revision}  
**Responsable:** {responsable_ciberseguridad}  
**Norma de Referencia:** ISO 27001, NIST CSF, Ley 26.388  
**Clasificacion:** Documento de Cumplimiento Obligatorio

---

## 1. OBJETIVO Y ALCANCE

### 1.1 Objetivo
Establecer directrices, controles y procedimientos para proteger la confidencialidad, integridad y disponibilidad de la informacion y los sistemas de informacion de {empresa_nombre} contra amenazas internas y externas.

### 1.2 Alcance
Esta politica cubre:
- Todos los sistemas de informacion, redes y plataformas de la empresa
- Datos de la empresa, clientes, proveedores y empleados
- Todos los dispositivos de computo (fijos, portatiles, moviles)
- Infraestructura tecnologica on-premise y en la nube
- Personal interno y externo con acceso a sistemas
- Operaciones en {paises_operacion_ciberseguridad}

### 1.3 Marco Normativo
- ISO/IEC 27001:2013 - Sistemas de Gestion de Seguridad de la Informacion
- NIST Cybersecurity Framework
- Ley 26.388 de Fraude Informatico
- Ley 25.326 de Proteccion de Datos Personales
- {normas_ciberseguridad_adicionales}

---

## 2. GOBERNANZA DE CIBERSEGURIDAD

### 2.1 Estructura de Gobernanza
- **Directorio**: Supervision estrategica de la ciberseguridad
- **Gerencia de TI**: Implementacion y operacion de controles
- **Oficial de Seguridad de la Informacion (ISO)**: {nombre_iso}
- **Comite de Ciberseguridad**: {composicion_comite_ciberseguridad}

### 2.2 Roles y Responsabilidades
- **Director de TI**: {responsabilidades_director_ti}
- **Oficial de Seguridad**: {responsabilidades_oficial_seguridad}
- **Administradores de Sistemas**: {responsabilidades_admin_sistemas}
- **Todos los Usuarios**: {responsabilidades_usuarios}

---

## 3. CONTROL DE ACCESO

### 3.1 Gestion de Identidades
- Alta de usuarios: Proceso formal con aprobacion del area y TI
- Baja de usuarios: Inmediata al cese de la relacion laboral
- Cambios de roles: Actualizacion de permisos dentro de {plazo_cambio_permisos} dias
- Revision de permisos: {frecuencia_revision_permisos}

### 3.2 Gestion de Accesos
- Principio de minimo privilegio
- Segregacion de funciones en sistemas criticos
- Acceso administrativo restringido y monitoreado
- Acceso remoto mediante VPN con autenticacion multifactor
- {controles_acceso_adicionales}

### 3.3 Contrasenas
- Longitud minima: {longitud_minima_contrasena} caracteres
- Complejidad: Mayusculas, minusculas, numeros, caracteres especiales
- Expiracion: {expiracion_contrasena} dias
- Historial: No repetir las ultimas {historial_contrasena} contrasenas
- Bloqueo tras {intentos_maximos} intentos fallidos
- Prohibicion de compartir contrasenas

### 3.4 Autenticacion Multifactor (MFA)
Requerida para:
- Acceso a sistemas desde fuera de la red corporativa
- Acceso a informacion sensible o clasificada
- Acceso administrativo a sistemas criticos
- Acceso a sistemas financieros y contables
- {sistemas_mfa_adicionales}

---

## 4. PROTECCION DE LA INFORMACION

### 4.1 Clasificacion de la Informacion

| Nivel | Descripcion | Ejemplos | Requisitos de Seguridad |
|---|---|---|---|
| **Publica** | Informacion de dominio publico | Publicidad, sitios web | Sin requisitos especiales |
| **Interna** | Uso interno de la empresa | Organigramas, politicas | Acceso restringido a empleados |
| **Confidencial** | Informacion sensible de negocio | Estrategias, contratos | Cifrado, acceso por need-to-know |
| **Restringida** | Informacion critica | Datos financieros, PII | Cifrado fuerte, auditoria, MFA |

### 4.2 Manejo de Informacion Clasificada
- Etiquetado obligatorio de documentos
- Almacenamiento en sistemas autorizados
- Transferencia segura (cifrado)
- Destruccion segura cuando ya no se necesite
- {manejo_informacion_clasificada}

### 4.3 Cifrado
- Datos en reposo: {algoritmo_cifrado_reposo}
- Datos en transito: TLS {version_tls} o superior
- Llaves de cifrado: Gestion centralizada y rotacion periodica
- {cifrado_adicional}

---

## 5. SEGURIDAD DE LA RED

### 5.1 Arquitectura de Seguridad
- Firewall perimetral con reglas de trafico
- Segmentacion de redes
- IDS/IPS para deteccion de intrusiones
- Monitoreo de trafico de red
- {arquitectura_seguridad_adicional}

### 5.2 Seguridad de Dispositivos Moviles
- Inscripcion obligatoria en MDM (Mobile Device Management)
- Cifrado obligatorio
- Bloqueo automatico tras {bloqueo_automatico} minutos
- Prohibicion de jailbreak/root
- Capacidad de borrado remoto
- {seguridad_dispositivos_moviles}

### 5.3 Seguridad WiFi
- Red corporativa cifrada (WPA3 o superior)
- Red de invitados separada
- Prohibicion de usar redes publicas sin VPN
- {seguridad_wifi_adicional}

---

## 6. SEGURIDAD DE APLICACIONES

### 6.1 Desarrollo Seguro
- Metodologia de desarrollo seguro (SDLC)
- Revisiones de codigo de seguridad
- Pruebas de penetracion antes de cada release
- Gestion segura de repositorios de codigo
- {desarrollo_seguro_adicional}

### 6.2 Gestion de Vulnerabilidades
- Escaneo de vulnerabilidades: {frecuencia_escaneo}
- Pruebas de penetracion: {frecuencia_pentesting}
- Gestion de parches: {plazo_parches_criticos} dias para criticos, {plazo_parches_no_criticos} para no criticos
- Programa de divulgacion responsable
- {gestion_vulnerabilidades_adicional}

---

## 7. RESPUESTA A INCIDENTES

### 7.1 Clasificacion de Incidentes

| Nivel | Descripcion | Tiempo de Respuesta |
|---|---|---|
| **Critico** | Ruptura de datos masiva, ransomware, sabotaje | {tiempo_respuesta_critico} |
| **Alto** | Acceso no autorizado a sistemas criticos | {tiempo_respuesta_alto} |
| **Medio** | Malware detectado, intento de phishing exitoso | {tiempo_respuesta_medio} |
| **Bajo** | Intento fallido de acceso, eventos menores | {tiempo_respuesta_bajo} |

### 7.2 Equipo de Respuesta a Incidentes
- Lider del equipo: {lider_equipo_incidentes}
- Miembros: {miembros_equipo_incidentes}
- Contacto de emergencia: {contacto_emergencia_ciberseguridad}

### 7.3 Proceso de Respuesta
1. **Identificacion**: Deteccion y confirmacion del incidente
2. **Contencion**: Aislamiento de sistemas afectados
3. **Erradicacion**: Eliminacion de la amenaza
4. **Recuperacion**: Restauracion de sistemas y datos
5. **Lecciones Aprendidas**: Analisis post-incidente y mejoras
6. **Notificacion**: Comunicacion a autoridades y afectados (cuando aplique)

### 7.4 Notificacion de Brechas
- Autoridad de proteccion de datos: {plazo_notificacion_datos} horas
- Autoridad judicial/policial: Inmediata en caso de delito
- Clientes afectados: {plazo_notificacion_clientes} horas
- Directorio: Inmediata para incidentes criticos
- {notificaciones_brechas_adicionales}

---

## 8. CONTINUIDAD DEL NEGOCIO

### 8.1 Plan de Continuidad
- Objetivos de recuperacion: RPO {rpo} / RTO {rto}
- Copias de seguridad: {frecuencia_backups}
- Pruebas de recuperacion: {frecuencia_pruebas_recuperacion}
- Sitio alternativo: {sitio_alternativo}
- {plan_continuidad_adicional}

### 8.2 Respaldo de Datos
- Backup diario de datos criticos
- Backup semanal completo
- Almacenamiento off-site y en la nube
- Pruebas de restauracion: {frecuencia_pruebas_restauracion}
- Retencion de backups: {retencion_backups} dias

---

## 9. SEGURIDAD FISICA DE LA INFRAESTRUCTURA

- Control de acceso a centros de datos
- Videovigilancia 24/7
- Proteccion contra incendios y inundaciones
- Climatizacion controlada
- Registro de visitas y mantenimiento
- {seguridad_fisica_adicional}

---

## 10. CAPACITACION Y CONCIENZACION

### 10.1 Programa de Concienciacion
- Capacitacion de induccion: {duracion_induccion_ciberseguridad}
- Campanas de concienciacion: {frecuencia_campanas}
- Simulacros de phishing: {frecuencia_simulacros_phishing}
- Evaluaciones de conocimiento: {frecuencia_evaluaciones_ciberseguridad}

### 10.2 Capacitacion Especifica
- Equipo de TI: {horas_capacitacion_ti} horas/ano
- Desarrolladores: {horas_capacitacion_desarrolladores} horas/ano
- Alta Direccion: {horas_capacitacion_direccion} horas/ano
"""""

# =============================================================================
# TEMPLATE 12: POLITICA DE TELETRABAJO
# =============================================================================
TELETRABAJO_TEMPLATE = r"""# POLITICA DE TELETRABAJO
## {empresa_nombre} ({empresa_sigla})

**Version:** {version}  
**Fecha de Aprobacion:** {fecha_aprobacion}  
**Proxima Revision:** {fecha_revision}  
**Responsable:** {responsable_politica_teletrabajo}  
**Norma de Referencia:** Ley 27.555 de Teletrabajo  
**Clasificacion:** Documento de Cumplimiento

---

## 1. OBJETIVO Y ALCANCE

### 1.1 Objetivo
Establecer las condiciones, requisitos y procedimientos para el desarrollo de tareas laborales en modalidad de teletrabajo, garantizando la productividad, la seguridad de la informacion, el bienestar de los colaboradores y el cumplimiento de la Ley 27.555.

### 1.2 Alcance
Esta politica aplica a:
- Todos los empleados de {empresa_nombre} que soliciten o sean designados para teletrabajo
- Modalidades: {modalidades_teletrabajo} (parcial, total, ocasional)
- {personas_adicionales_teletrabajo}

### 1.3 Marco Normativo
- Ley 27.555 de Teletrabajo (trabajo a distancia mediated by technology)
- Ley 20.744 de Contrato de Trabajo
- Ley 25.326 de Proteccion de Datos Personales
- ISO 27001 (seguridad de la informacion)
- {normas_teletrabajo_adicionales}

---

## 2. DEFINICIONES

| Termino | Definicion |
|---|---|
| **Teletrabajo** | Modalidad de organizacion y/o realizacion de actividad laboral que se vale de tecnologias de la informacion y comunicacion |
| **Jornada de Teletrabajo** | Tiempo durante el cual el teletrabajador esta disponible y desarrolla tareas |
| **Lugar de Teletrabajo** | Espacio fisico designado por el teletrabajador para el desarrollo de sus tareas, fuera de las instalaciones de la empresa |
| **Derecho a la Desconexion** | Derecho del teletrabajador a no estar disponible fuera de la jornada laboral |
| {definiciones_teletrabajo_adicionales} |

---

## 3. REQUISITOS PARA EL TELETRABAJO

### 3.1 Requisitos del Colaborador
- Estar dado de alta en la empresa con antiguedad minima de {antiguedad_minima} meses (si aplica)
- Tener un desempeno satisfactorio evaluado en la ultima revision
- Contar con las condiciones adecuadas en el lugar de teletrabajo
- Firmar el acuerdo de teletrabajo
- Aprobar la evaluacion de riesgos del lugar de trabajo
- {requisitos_colaborador_adicionales}

### 3.2 Requisitos del Lugar de Teletrabajo
- Espacio adecuado, seguro y ergonomico
- Conexion a internet estable ({velocidad_minima_internet} Mbps minimo)
- Electricidad confiable (fuente de alimentacion ininterrumpida recomendada)
- Iluminacion y ventilacion adecuadas
- Privacidad para conversaciones confidenciales
- {requisitos_lugar_adicionales}

### 3.3 Evaluacion del Lugar de Teletrabajo
- Declaracion jurada del colaborador sobre las condiciones del lugar
- Inspeccion remota o presencial (opcional segun riesgo)
- Evaluacion de riesgos ergonomicos
- Plan de contingencia ante emergencias
- {evaluacion_lugar_adicional}

---

## 4. ACUERDO DE TELETRABAJO

### 4.1 Contenido Obligatorio
El acuerdo de teletrabajo debera incluir:
- Identificacion de las partes
- Modalidad y porcentaje de jornada de teletrabajo
- Lugar de teletrabajo
- Horario de disponibilidad y desconexion
- Equipamiento proporcionado por la empresa
- Responsabilidades de cada parte
- Seguros aplicables
- Politica de seguridad de la informacion
- Procedimientos de comunicacion
- {contenido_acuerdo_adicionales}

### 4.2 Modificaciones
- Cualquier cambio debera formalizarse por escrito
- El colaborador puede solicitar la reversion a modalidad presencial
- La empresa puede solicitar el retorno a las instalaciones bajo condiciones especificas
- {condiciones_modificacion}

---

## 5. JORNADA LABORAL Y DERECHO A LA DESconexion

### 5.1 Jornada de Teletrabajo
- Horario de trabajo: {horario_teletrabajo}
- Disponibilidad obligatoria: {horas_disponibilidad}
- Pausas activas: {frecuencia_pausas} minutos cada {intervalo_pausas} horas
- {jornada_teletrabajo_adicional}

### 5.2 Derecho a la Desconexion
- **Horario de desconexion**: {horario_desconexion}
- **Emergencias fuera de horario**: {procedimiento_emergencias}
- **Notificaciones**: Prohibicion de envio de comunicaciones fuera de horario salvo urgencia
- **Sanciones**: {sanciones_violacion_desconexion}
- **Registro de consultas fuera de horario**: {registro_consultas_fuera_horario}

### 5.3 Flexibilidad Horaria
- {flexibilidad_horaria}
- Core hours: {horas_nucleo}
- Limites de flexibilidad: {limites_flexibilidad}

---

## 6. EQUIPAMIENTO Y HERRAMIENTAS

### 6.1 Equipamiento Proporcionado por la Empresa
- Computadora portatil: {marca_equipo} ({especificaciones_equipo})
- Monitor externo: {monitor_externo}
- Teclado y mouse: {teclado_mouse}
- Auriculares con microfono: {auriculares}
- Webcam: {webcam}
- {equipamiento_adicional}

### 6.2 Herramientas de Trabajo
- Suite ofimatica: {suite_ofimatica}
- Comunicacion: {herramienta_comunicacion}
- Gestion de proyectos: {herramienta_gestion}
- VPN corporativa: {proveedor_vpn}
- Acceso remoto: {herramienta_acceso_remoto}
- {herramientas_adicionales}

### 6.3 Soporte Tecnico
- Helpdesk: {contacto_helpdesk}
- Horario de soporte: {horario_soporte}
- Soporte remoto: {soporte_remoto}
- Resolucion de problemas: {plazo_resolucion_problemas}
- {soporte_tecnico_adicional}

### 6.4 Conectividad
- La empresa proporciona: {proveedor_internet_empresa}
- Si el colaborador provee su propio internet, la empresa contribuira con: {monto_subsidio_internet}
- Requisitos minimos de velocidad: {velocidad_minima_internet} Mbps
- {conectividad_adicional}

---

## 7. SEGURIDAD DE LA INFORMACION EN TELETRABAJO

### 7.1 Principios de Seguridad
- Los datos de la empresa deben tratarse con la misma confidencialidad que en la oficina
- Uso exclusivo de dispositivos y herramientas autorizadas por la empresa
- Prohibicion de almacenar datos sensibles en dispositivos personales
- Obligacion de reportar incidentes de seguridad inmediatamente
- {principios_seguridad_teletrabajo}

### 7.2 Medidas de Seguridad
- VPN obligatoria para acceder a sistemas corporativos
- Cifrado de dispositivos de la empresa
- Autenticacion multifactor (MFA)
- Bloqueo automatico de pantalla tras {bloqueo_pantalla} minutos
- Prohibicion de usar redes publicas sin VPN
- Prohibicion de compartir dispositivos con terceros
- {medidas_seguridad_teletrabajo}

### 7.3 Incidentes de Seguridad
- Reporte inmediato al {contacto_seguridad_teletrabajo}
- Procedimiento de contencion: {procedimiento_contencion_teletrabajo}
- Plazo de notificacion: {plazo_notificacion_incidente_teletrabajo}
- {protocolo_incidentes_teletrabajo}

---

## 8. BIENESTAR Y SALUD

### 8.1 Ergonomia
- Evaluacion ergonomica del puesto de teletrabajo
- Recomendaciones de postura y equipamiento
- Pausas activas obligatorias
- {programa_ergonomia_teletrabajo}

### 8.2 Salud Mental
- Acceso a programas de apoyo psicologico
- Prevencion del aislamiento social
- {programa_salud_mental_teletrabajo}

### 8.3 Seguros y Cobertura
- ART aplicable a accidentes en el lugar de teletrabajo
- Seguro de vida: {seguro_vida_teletrabajo}
- {seguros_adicionales_teletrabajo}

---

## 9. GASTOS Y COMPENSACION

### 9.1 Gastos Asumidos por la Empresa
- Equipamiento de trabajo: {gastos_equipamiento}
- Software y licencias: {gastos_software}
- {gastos_empresa_adicionales}

### 9.2 Gastos Asumidos por el Colaborador
- Servicios basicos del hogar (agua, luz, gas)
- Alimentacion
- {gastos_colaborador_adicionales}

### 9.3 Compensacion por Gastos
- Subsidio mensual: {monto_subsidio_teletrabajo}
- Reembolso de gastos justificados: {monto_reembolso_teletrabajo}
- {condiciones_compensacion_teletrabajo}

---

## 10. SEGUIMIENTO Y EVALUACION

### 10.1 Metricas de Desempeno
- Evaluacion por objetivos y resultados
- Reuniones periodicas con supervisor: {frecuencia_reuniones_teletrabajo}
- Evaluacion trimestral de productividad
- {metricas_desempeno_teletrabajo}

### 10.2 Revision de la Politica
- Revision anual de la politica
- Encuesta de satisfaccion: {frecuencia_encuesta_teletrabajo}
- {revision_politica_teletrabajo}
"""""
