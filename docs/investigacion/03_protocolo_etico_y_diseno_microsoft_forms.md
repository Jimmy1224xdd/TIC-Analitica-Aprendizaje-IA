# 03. Protocolo Ético, Consentimiento Informado y Diseño de Encuesta en Microsoft Forms (EPN)

**Componente:** Componente A — Instrumentación y Motor de Analítica de Aprendizaje  
**Responsable:** Jimmy Damian Arias Morales (`jimmy.arias@epn.edu.ec`)  
**Actividad del Plan TIC:** Semanas 2 y 3 (Diseño de TIC, 32 h) — Protocolo ético de recolección con consentimiento informado y diseño de encuestas y escalas digitales validadas.

---

## 1. Protocolo Ético y Cumplimiento Normativo (LOPDP Ecuador)

El presente protocolo garantiza el cumplimiento de la **Ley Orgánica de Protección de Datos Personales (LOPDP)** del Ecuador (Arts. 5, 7, 8, 12 y 13) y de los principios éticos para investigación educativa con seres humanos:

1. **Participación voluntaria y no condicionada:** La decisión de participar o declinar en el estudio **no afecta en ningún grado** las calificaciones, evaluaciones ni situación académica del estudiante en la asignatura.
2. **Consentimiento informado previo y bloqueante:** La primera sección del formulario en Microsoft Forms presenta la hoja informativa y exige una respuesta afirmativa explícita. Si el estudiante selecciona *"No acepto participar"*, la ramificación del formulario finaliza inmediatamente sin registrar respuestas de las secciones posteriores. Además, el pipeline de ingesta en Python aplica una **doble barrera técnica**: descarta automáticamente cualquier registro cuyo campo de consentimiento no sea exactamente afirmativo.
3. **Seudonimización criptográfica (`SHA-256 + salt`):**
   - Para vincular de manera precisa las respuestas de motivación y uso de IA con los indicadores objetivos de rendimiento académico del curso piloto, se utiliza el correo institucional EPN (`nombre.apellido@epn.edu.ec`) capturado por Microsoft Forms y presente en las actas/exportaciones de Moodle del docente.
   - **Transformación irreversible en la capa de ingesta:** Antes de persistir cualquier registro en PostgreSQL, el servicio de seudonimización normaliza el correo (`strip().lower()`) y calcula:
     $$\text{student\_hash} = \text{SHA-256}(\text{PSEUDONYMIZATION\_SALT} + \text{":"} + \text{email\_normalizado})$$
   - El `PSEUDONYMIZATION_SALT` (cadena aleatoria criptográfica de ≥32 bytes) se gestiona exclusivamente como variable de entorno fuera del control de versiones (`.env` excluido en `.gitignore`).
   - Los archivos brutos exportados (`.xlsx`/`.csv`) se conservan únicamente en el almacenamiento institucional restringido (OneDrive EPN) durante la etapa de validación y **nunca se suben a Git, Azure DevOps, GitHub ni a la base de datos analítica**.
4. **Cero exposición de PII en el Componente B:** La API REST (`/api/v1/`) expone únicamente indicadores agregados, estadísticas grupales, clústeres y métricas de modelos (aplicando supresión de celdas si algún subgrupo tiene $n < 5$ para impedir reidentificación indirecta).

---

## 2. Configuración Requerida en Microsoft Forms (Cuenta Institucional EPN)

Para ejecutar la recolección piloto en mínimo 2 cursos universitarios (≥120 estudiantes) usando la cuenta institucional `jimmy.arias@epn.edu.ec`:

- **Quién puede rellenar este formulario:** Seleccionar **"Solo las personas de mi organización pueden responder"** (garantiza autenticación institucional EPN y evita respuestas externas).
- **Opciones de respuesta:**
  - Activar **"Registrar nombre"** (registra automáticamente la columna `Correo electrónico` / `Email` `@epn.edu.ec`, evitando errores de digitación al cruzar con calificaciones).
  - Activar **"Una respuesta por persona"** (control primario de duplicados, reforzado luego en el pipeline por `(student_hash, course_id)`).
  - Activar **"Mostrar barra de progreso"** para transparencia de avance (duración estimada: 6–8 minutos).
- **Ramificación obligatoria en Pregunta 1 (Consentimiento):**
  - *"Sí, acepto participar voluntariamente"* → Ir a **Sección 2**.
  - *"No acepto participar"* → **Fin del formulario**.

---

## 3. Texto Formal del Consentimiento Informado (Listo para Microsoft Forms)

> **Título del Formulario:** Estudio Académico sobre Uso de Inteligencia Artificial Generativa, Motivación y Aprendizaje (EPN 2026-B)
>
> **Descripción / Hoja Informativa (Sección 1):**  
> Estimado/a estudiante de la Escuela Politécnica Nacional:  
> Te invitamos a participar en el estudio *"Evaluación del Impacto de la IA Generativa en el Rendimiento Académico y la Motivación Estudiantil"*, desarrollado como Trabajo de Integración Curricular en la Facultad de Ingeniería de Sistemas (Estudiante investigador: Jimmy Damian Arias Morales; Director: Dr. Enrique Andrés Larco Ampudia, PhD.).
>
> - **Propósito:** Comprender cómo el uso de herramientas de IA generativa (como ChatGPT, GitHub Copilot, Gemini, DeepSeek, entre otras) se relaciona con la motivación, estrategias de aprendizaje y desempeño académico en cursos universitarios de la EPN.
> - **Carácter voluntario:** Tu participación es completamente voluntaria. Puedes rechazar participar o retirarte en cualquier momento sin ninguna consecuencia sobre tus calificaciones o relación con la asignatura.
> - **Privacidad y seudonimización (LOPDP):** Tu correo institucional se utilizará únicamente para enlazar tus respuestas de forma automatizada mediante un código criptográfico irreversible (*hash SHA-256*). Ningún dato personal (nombre, correo o cédula) será almacenado en la base analítica ni mostrado en reportes o tableros públicos; todos los resultados se presentarán exclusivamente de forma agregada y anónima.
> - **Tiempo estimado:** 6 a 8 minutos.
> - **Contacto:** `jimmy.arias@epn.edu.ec` / `andres.larco@epn.edu.ec`.

**Pregunta `P01_CONSENT` (Opción única — Obligatoria — Con ramificación):**  
*"Declaro que he leído la información anterior, comprendo el propósito del estudio y acepto participar voluntariamente bajo el protocolo de seudonimización descrito."*
- `Sí, acepto participar voluntariamente`
- `No acepto participar`

---

## 4. Estructura Exacta del Cuestionario en Microsoft Forms (Secciones 2 a 4)

### Sección 2: Contexto Académico y Uso de IA Generativa (10 preguntas)

| Código | Pregunta (texto exacto para Microsoft Forms) | Tipo | Opciones / Escala |
| :--- | :--- | :--- | :--- |
| `CTX_01` | Selecciona el curso / asignatura desde el cual participas en este estudio: | Opción única | *(Lista de cursos piloto participantes, p. ej., Curso A, Curso B, ...)* |
| `CTX_02` | ¿Qué semestre estás cursando actualmente en su mayoría? | Opción única | 1.º–2.º, 3.º–4.º, 5.º–6.º, 7.º–8.º, 9.º–10.º |
| `IA_01` | Durante este período académico, ¿con qué frecuencia utilizas herramientas de IA generativa (ChatGPT, Copilot, Gemini, Claude, DeepSeek, etc.) para tus actividades de esta asignatura? | Opción única | `0` Nunca · `1` Rara vez (1–2 veces al mes) · `2` Ocasionalmente (1–2 veces por semana) · `3` Frecuentemente (3–5 veces por semana) · `4` Diariamente |
| `IA_02` | ¿Qué herramientas de IA generativa utilizas habitualmente para estudiar o realizar tareas? *(Selecciona todas las que correspondan)* | Multiselección | ChatGPT (OpenAI), GitHub Copilot, Google Gemini, Claude (Anthropic), DeepSeek, Perplexity, Ninguna, Otra |
| `IA_03` | ¿Qué tipo de acceso tienes principalmente a estas herramientas? | Opción única | No utilizo IA generativa · Solo versiones gratuitas · Suscripción paga o licencia educativa (ej. GitHub Student Pack / Plus / Pro) |
| `IA_04` | ¿Para qué tipos de actividades académicas utilizas la IA generativa en esta asignatura? *(Selecciona todas las que correspondan)* | Multiselección | Explicar conceptos difíciles · Depurar errores o entender código · Redactar, resumir o mejorar textos · Preparar exámenes o cuestionarios de práctica · Generar soluciones completas de tareas/proyectos · No utilizo IA generativa |
| `IA_05` | ¿Cuál de las siguientes descripciones refleja mejor tu forma principal de interactuar con la IA generativa? | Opción única | No la utilizo · **Uso exploratorio** (explorar conceptos e ideas iniciales) · **Uso asistido** (pedir pistas, ejemplos y retroalimentación mientras resuelvo por mi cuenta) · **Uso automatizado** (solicitar la solución o código final y adaptarlo) |
| `DEP_01` | Me resulta difícil completar las tareas o prácticas de esta asignatura sin ayuda de una herramienta de IA generativa. | Likert 1–7 | `1` Totalmente en desacuerdo … `7` Totalmente de acuerdo |
| `DEP_02` | *(R)* Siempre verifico, comprendo y pruebo críticamente cada respuesta o fragmento de código generado por la IA antes de usarlo. | Likert 1–7 **(Invertido)** | `1` Totalmente en desacuerdo … `7` Totalmente de acuerdo |
| `DEP_03` | Siento que dependo cada vez más de la IA generativa para resolver problemas técnicos que antes resolvía por mi cuenta. | Likert 1–7 | `1` Totalmente en desacuerdo … `7` Totalmente de acuerdo |
| `DEP_04` | En ocasiones entrego o utilizo soluciones sugeridas por la IA sin comprender completamente cómo funcionan internamente. | Likert 1–7 | `1` Totalmente en desacuerdo … `7` Totalmente de acuerdo |

---

### Sección 3: Motivación y Estrategias de Aprendizaje — Escala MSLQ (21 ítems, Likert 1–7)
*Instrucción en Forms:* **"Indica qué tan verdadera es cada afirmación respecto a tu experiencia en esta asignatura (`1 = Nada verdadero en mi caso` hasta `7 = Totalmente verdadero en mi caso`)."**

*(Adaptación modular en español de Pintrich et al., 1991 [2]. Los ítems marcados con `(R)` se invierten con $8 - x$ en el pipeline).*

| Código | Subescala MSLQ | Ítem | Invertido |
| :--- | :--- | :--- | :---: |
| `MSLQ_INT_01` | Orientación Intrínseca | En una asignatura como esta, prefiero material que realmente me rete para poder aprender cosas nuevas. | No |
| `MSLQ_INT_02` | Orientación Intrínseca | En esta asignatura, prefiero contenidos que despierten mi curiosidad, aunque sean difíciles de aprender. | No |
| `MSLQ_INT_03` | Orientación Intrínseca | Lo más satisfactorio para mí en esta asignatura es intentar comprender el contenido con la mayor profundidad posible. | No |
| `MSLQ_EXT_01` | Orientación Extrínseca | Obtener una buena calificación en esta asignatura es lo más satisfactorio para mí en este momento. | No |
| `MSLQ_EXT_02` | Orientación Extrínseca | Lo más importante para mí ahora es mejorar mi promedio general, por lo que mi principal preocupación es obtener una buena nota. | No |
| `MSLQ_EXT_03` | Orientación Extrínseca | Quiero obtener mejores resultados en esta asignatura que la mayoría de los demás estudiantes. | No |
| `MSLQ_TV_01` | Valor de la Tarea | Considero que podré utilizar lo que aprendo en esta asignatura en otros cursos o en mi vida profesional. | No |
| `MSLQ_TV_02` | Valor de la Tarea | Es importante para mí aprender los contenidos de esta asignatura. | No |
| `MSLQ_TV_03` | Valor de la Tarea | Me interesa mucho el área de conocimiento de esta asignatura. | No |
| `MSLQ_TV_04` | Valor de la Tarea | Considero que los contenidos de esta asignatura son muy útiles para aprender. | No |
| `MSLQ_SE_01` | Autoeficacia | Confío en que puedo comprender los conceptos más complejos que presenta el docente en esta asignatura. | No |
| `MSLQ_SE_02` | Autoeficacia | Confío en que puedo realizar un excelente trabajo en las tareas, prácticas y exámenes de esta asignatura. | No |
| `MSLQ_SE_03` | Autoeficacia | Estoy seguro/a de que puedo dominar las habilidades que se enseñan en esta asignatura. | No |
| `MSLQ_SE_04` | Autoeficacia | Considerando la dificultad de la asignatura y mis habilidades, creo que tendré un buen desempeño. | No |
| `MSLQ_MSR_01` | Autorregulación Metacognitiva | Cuando estudio para esta asignatura, me formulo preguntas para ayudar a enfocar mi comprensión. | No |
| `MSLQ_MSR_02` | Autorregulación Metacognitiva | Cuando me confundo con algo que estoy estudiando, regreso sobre el tema e intento aclararlo por mí mismo/a. | No |
| `MSLQ_MSR_03` | Autorregulación Metacognitiva | Intento reflexionar sobre un tema y decidir qué debo aprender de él en lugar de simplemente leerlo o copiarlo. | No |
| `MSLQ_MSR_04` | Autorregulación Metacognitiva | *(R)* A menudo estudio o realizo actividades de esta asignatura de manera mecánica, sin detenerme a pensar si realmente las comprendí. | **Sí (R)** |
| `MSLQ_ER_01` | Regulación del Esfuerzo | Me esfuerzo por tener éxito en esta asignatura incluso cuando los temas no me resultan interesantes. | No |
| `MSLQ_ER_02` | Regulación del Esfuerzo | Incluso cuando el material del curso es aburrido o difícil, logro seguir trabajando hasta terminarlo. | No |
| `MSLQ_ER_03` | Regulación del Esfuerzo | *(R)* A menudo me siento tan desanimado/a o distraído/a al estudiar para esta asignatura que abandono antes de terminar lo planeado. | **Sí (R)** |

---

### Sección 4: Experiencia Motivacional Intrínseca — Escala IMI (13 ítems, Likert 1–7)
*Instrucción en Forms:* **"Indica qué tan cierta es cada afirmación sobre cómo te sientes al realizar las actividades y tareas de esta asignatura (`1 = Nada cierto` hasta `7 = Muy cierto`)."**

*(Adaptación modular en español de Ryan & Deci / McAuley et al. [3], [16]. Los ítems marcados con `(R)` se invierten con $8 - x$ en el pipeline).*

| Código | Subescala IMI | Ítem | Invertido |
| :--- | :--- | :--- | :---: |
| `IMI_INT_01` | Interés / Disfrute | Disfruto mucho realizando las actividades de aprendizaje de esta asignatura. | No |
| `IMI_INT_02` | Interés / Disfrute | Considero que las actividades de esta asignatura son muy interesantes. | No |
| `IMI_INT_03` | Interés / Disfrute | *(R)* Las actividades de esta asignatura no logran mantener mi atención en absoluto. | **Sí (R)** |
| `IMI_INT_04` | Interés / Disfrute | Describiría el trabajo en esta asignatura como muy entretenido o estimulante. | No |
| `IMI_CMP_01` | Competencia Percibida | Considero que soy bastante bueno/a resolviendo las actividades de esta asignatura. | No |
| `IMI_CMP_02` | Competencia Percibida | Me siento satisfecho/a con mi desempeño al realizar las tareas de esta asignatura. | No |
| `IMI_CMP_03` | Competencia Percibida | Después de trabajar un tiempo en los temas de esta asignatura, me siento bastante competente. | No |
| `IMI_AUT_01` | Elección Percibida (Autonomía) | Siento que tengo libertad para elegir cómo abordar y estudiar las actividades de esta asignatura. | No |
| `IMI_AUT_02` | Elección Percibida (Autonomía) | Realizo las actividades de esta asignatura porque quiero aprender y mejorar mis habilidades. | No |
| `IMI_AUT_03` | Elección Percibida (Autonomía) | *(R)* Siento que no tengo opciones sobre cómo desarrollar las actividades de esta asignatura; solo hago lo mínimo exigido. | **Sí (R)** |
| `IMI_PRS_01` | Presión / Tensión | Me siento muy tenso/a o estresado/a al realizar las actividades y evaluaciones de esta asignatura. | No |
| `IMI_PRS_02` | Presión / Tensión | Siento presión constante mientras intento cumplir con las tareas de esta asignatura. | No |
| `IMI_PRS_03` | Presión / Tensión | *(R)* Me siento relajado/a y tranquilo/a mientras realizo las actividades de esta asignatura. | **Sí (R)** |

*Nota de diseño:* Total de **45 preguntas breves** (1 consentimiento + 10 contexto/IA + 21 MSLQ + 13 IMI), organizadas en cuadrículas Likert nativas de Microsoft Forms para completarse en **6–8 minutos** desde celular o computadora.

---

## 5. Reglas Automatizadas de Control de Calidad de Datos

Al importar los archivos `.xlsx`/`.csv` de Microsoft Forms en el módulo `anonimizacion_calidad/`, el pipeline aplicará y registrará las siguientes validaciones:

| Regla | Código de Flag | Acción Automatizada |
| :--- | :--- | :--- |
| Consentimiento ausente o negativo | `NO_CONSENT` | **Rechazo estricto:** fila excluida de BD analítica; solo se contabiliza en métrica agregada de rechazo ético. |
| Correo institucional faltante o dominio distinto a `@epn.edu.ec` | `INVALID_INSTITUTIONAL_ID` | **Rechazo:** se registra en reporte de calidad sin guardar el valor original. |
| Respuesta duplicada para `(student_hash, course_id, instrument_version)` | `DUPLICATE_SUBMISSION` | Se conserva la última respuesta válida completada y se marca la duplicación en el reporte. |
| Más del 20 % de ítems faltantes en una subescala | `INCOMPLETE_SUBSCALE` | Subescala marcada como `NaN` (no se imputa artificialmente) y se levanta flag de calidad. |
| Varianza cero en toda la sección MSLQ o IMI (*straight-lining*, ej. todo `4`) | `STRAIGHT_LINING` | Se etiqueta el registro (`is_flagged_quality = true`) para análisis de sensibilidad (con y sin registros marcados). |
| Duración total `< 90 segundos` (calculada entre `Hora de inicio` y `Hora de finalización` de Forms) | `SPEEDING_RESPONSE` | Se etiqueta como respuesta apresurada para control de sensibilidad estadística. |
