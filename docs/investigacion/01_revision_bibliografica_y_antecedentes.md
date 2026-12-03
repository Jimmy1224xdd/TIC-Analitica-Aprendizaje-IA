# 01. Revisión Bibliográfica y Análisis de Antecedentes Institucionales

**Proyecto:** Desarrollo de una Plataforma de Analítica de Aprendizaje para Evaluar el Impacto de la IA Generativa en el Rendimiento Académico y la Motivación Estudiantil  
**Componente:** Componente A — Instrumentación y Motor de Analítica de Aprendizaje  
**Responsable:** Jimmy Damian Arias Morales (`jimmy.arias@epn.edu.ec`)  
**Director:** Dr. Enrique Andrés Larco Ampudia, PhD. (`andres.larco@epn.edu.ec`)  
**Institución:** Escuela Politécnica Nacional (EPN) — Facultad de Ingeniería de Sistemas — Ingeniería de Software (Período 2026-B)  
**Actividad del Plan TIC:** Semana 1 (Diseño de TIC, 16 h) — Revisión bibliográfica de *learning analytics*, instrumentos validados de motivación (MSLQ, IMI), métricas de rendimiento académico y línea base institucional.

---

## 1. Fundamentos de Analítica de Aprendizaje (*Learning Analytics*)

La analítica de aprendizaje (*Learning Analytics*, LA) se define formalmente como la medición, recolección, análisis y reporte de datos sobre los estudiantes y sus contextos, con el propósito de comprender y optimizar el aprendizaje y los entornos en los que ocurre [1]. En su artículo fundacional *"Penetrating the Fog: Analytics in Learning and Education"*, Siemens y Long [1] argumentan que las instituciones de educación superior han operado históricamente en una "niebla" de decisiones basadas en intuición o tradición, y proponen el ciclo integrado de datos educativos para generar evidencia accionable para docentes, estudiantes e investigadores.

En el contexto de este Trabajo de Integración Curricular (TIC), dicho ciclo se operacionaliza mediante el flujo técnico definido en el formulario aprobado `F_AA_233A`:

$$\text{Instrumentos Validados} \longrightarrow \text{Datos Seudonimizados} \longrightarrow \text{Motor Analítico (Estadística + ML)} \longrightarrow \text{API REST} \longrightarrow \text{Tablero Web (Componente B)}$$

Además del componente técnico, la literatura de *Learning Analytics* establece tres pilares de rigor metodológico y ético que rigen el diseño del Componente A:

1. **Validez psicométrica de la instrumentación:** Medir constructos latentes como la motivación estudiantil requiere escalas validadas empíricamente y verificación de consistencia interna ($\alpha$ de Cronbach) sobre la muestra local [2], [3].
2. **Cuantificación práctica del impacto:** Más allá de la significancia estadística ($p$-valor), los estudios empíricos en educación deben reportar **tamaños de efecto** (p. ej., $d$ de Cohen o $g$ de Hedges) e **intervalos de confianza al 95 %** para evaluar la relevancia pedagógica real [4].
3. **Privacidad y gobernanza ética:** La recolección de huellas académicas y encuestas exige consentimiento informado explícito y salvaguardas técnicas como la **seudonimización criptográfica**, en cumplimiento con los principios internacionales de ética en IA educativa [5] y la normativa ecuatoriana vigente [6].

---

## 2. Evidencia Empírica Reciente sobre IA Generativa en Educación Superior (2023–2025)

La irrupción masiva de modelos de lenguaje de gran escala (LLM) como ChatGPT, GitHub Copilot, Gemini y DeepSeek ha motivado múltiples síntesis cuantitativas y revisiones sistemáticas en educación superior:

- **Impacto en el rendimiento académico:** Meta-análisis recientes enfocados en diseños experimentales y cuasi-experimentales —como Deng et al. [7] en *Computers & Education* y Wu & Yu [8] en *British Journal of Educational Technology*— reportan efectos positivos de magnitud moderada a significativa en los resultados de aprendizaje cuando las herramientas de IA generativa se integran como apoyo formativo o tutor conversacional (tamaños de efecto típicos en el rango $d \approx 0.45\text{–}0.55$). En carreras de informática e ingeniería de software, estudios empíricos documentan mejoras en productividad y depuración con asistentes como GitHub Copilot [9], aunque advierten que la eficiencia en la entrega no equivale automáticamente a comprensión conceptual profunda.
- **Impacto en la motivación y compromiso estudiantil:** Desde la Teoría de la Autodeterminación (SDT), revisiones recientes muestran que la retroalimentación inmediata y no punitiva de los modelos conversacionales tiende a incrementar la percepción de competencia, el interés/disfrute y la autoeficacia estudiantil [10], [11], especialmente cuando existe mediación docente estructurada.
- **Riesgos cognitivos y pedagógicos (*Cognitive Offloading* e ilusión de competencia):** Autores como Stahl y Eke [12], Cotton et al. [13] y Kasneci et al. [14] advierten que el uso no guiado o puramente automatizado (delegación total de tareas) puede generar una *"ilusión de competencia"*, dependencia tecnológica y debilitamiento de la autorregulación y del pensamiento crítico.
- **Nota de rigor científico sobre la literatura emergente:** Dada la rapidez de publicación en el área, es indispensable aplicar evaluación crítica de fuentes. Por ejemplo, algunos meta-análisis recientes ampliamente difundidos en 2025 (como Wang & Fan, 2025) han recibido notas de retracción editorial por inconsistencias de datos pospublicación; por ello, el presente TIC fundamenta sus referencias de referencia exclusivamente en literatura revisada por pares sin alertas editoriales [7], [8], [12]–[14].

---

## 3. Análisis Crítico de los Antecedentes Institucionales de la EPN

El presente TIC se inserta directamente en la línea de investigación de **Sistemas de Información e Interacción Humano-Computador** de la Facultad de Ingeniería de Sistemas (EPN), dirigida por el **Dr. Enrique Andrés Larco Ampudia, PhD.** Se analizaron de forma directa las memorias y planes de los cinco trabajos precedentes alojados en `04.Antecedentes Proyecto IA generativa/`:

| N.º | Antecedente EPN (Autor/es y Año) | Enfoque y Producto | Stack / Metodología Clave | Aporte Directo y Lecciones Reutilizables para el Componente A |
| :---: | :--- | :--- | :--- | :--- |
| **1** | **Yerovi Usiña, J. G. (Jul. 2025)** — *Revisión Sistemática de la Literatura sobre el Impacto de la IAg en la Educación Universitaria* | Revisión sistemática bajo protocolo **PRISMA** (32 estudios, 2014–2025) sobre ChatGPT, Copilot, Gemini y DeepSeek. | PRISMA, análisis temático inductivo (Braun & Clarke), citación IEEE. | **Justificación empírica directa de nuestro TIC:** reporta 63 % de estudios con mejoras en rendimiento, 55 % en motivación y 47 % con riesgos éticos. En sus **Secciones 3.2.3 y 3.3.1** identifica explícitamente la **ausencia de evaluación cuantitativa directa con estudiantes reales y grupos de control** como trabajo futuro prioritario. Además provee la taxonomía de uso didáctico (*exploratorio, asistido, automatizado*). |
| **2** | **Collaguazo, Piuri & Rengifo (2025–2026)** — *Generador Automático de Material Didáctico con IA Generativa* | Plataforma web modular + microservicios de generación de resúmenes y cuestionarios (T5 / PLN) alojada en infraestructura DGIP-EPN. | Scrum, arquitectura desacoplada/hexagonal, Python, FastAPI/Flask, Swagger, Docker, GitHub. | Valida la separación limpia entre motor analítico/IA y plataforma web consumidora mediante contratos REST documentados en Swagger y contenedores Docker. |
| **3** | **Cruz & Pazmiño Ramírez, L. N. (Ene. 2026)** — *Prototipo de Chatbot con Flujos Predefinidos y RAG para la FIS-EPN* | Motor lógico de chatbot híbrido (flujos declarativos JSON + RAG con Ollama/Qdrant) expuesto vía API REST. | Extreme Programming (XP), Python, **FastAPI**, Swagger (OAS 3.1), Docker, patrón declarativo JSON (*Data-Driven Navigation*). | Confirma el estándar de backend de la línea de investigación (**Python + FastAPI + Swagger/OpenAPI + Docker**) y demuestra la ventaja de desacoplar configuraciones (en nuestro caso, definiciones de instrumentos MSLQ/IMI/IA) en archivos declarativos JSON/YAML. |
| **4** | **Córdova, Pillaga, Sánchez & Ruiz Acevedo, C. A. (Ene. 2026)** — *Simulador de Clases Personalizadas con IA Generativa (Analizador de Sesgos con NLP)* | Detector de sesgos lingüísticos en textos educativos en español + motor de recomendación ética + interfaz React accesible. | **DSR + Scrum**, Python, **FastAPI**, `scikit-learn` (SVM, Random Forest), React 18, Tailwind CSS, WCAG 2.1, **Microsoft Forms**. | Confirma dos decisiones clave del proyecto: (a) uso de **Microsoft Forms** como instrumento ágil y validado en la FIS-EPN para recolección con estudiantes/docentes, y (b) arquitectura FastAPI + `scikit-learn` consumida por un frontend React con criterios WCAG 2.1 (alineado con el Componente B). |
| **5** | **Caiza, Defaz, Escobar Armijos, A. S. & Rojas (Jul. 2026)** — *Data Hub EPN: Plataforma Web Inteligente de Datos Públicos del Ecuador* | Sistema predictivo y de clustering en 5 dominios (seguridad, desempleo, economía, demografía, pobreza) expuesto como servicio REST. | **Scrum (Azure DevOps) + CRISP-DM**, Python, `pandas`, `scikit-learn`, **SHAP**, **bootstrap IC 95 %**, **PCA + K-Means / GMM**, **FastAPI**, Docker. | **Precedente metodológico y analítico central para el Componente A:** establece las buenas prácticas que adoptamos directamente: (1) combinación **Scrum + CRISP-DM**, (2) control estricto de integridad en `merge` (`assert` sin duplicación) y prevención de *data leakage*, (3) prueba **Shapiro-Wilk** para decidir intervalos de confianza por **bootstrap al 95 %**, (4) evaluación de clustering por método del codo + **Silhouette**, (5) explicabilidad con importancia por permutación / **SHAP**, y (6) exposición modular de resultados JSON mediante **FastAPI + Docker**. |

### Síntesis de la Brecha Científica que Cierra Nuestro TIC
Mientras los antecedentes 02, 03 y 04 construyeron prototipos de herramientas educativas basadas en IA generativa y el antecedente 01 (Yerovi, 2025) sintetizó cualitativamente la literatura señalando la falta de medición empírica local, **ninguno de ellos implementó una plataforma de analítica de aprendizaje con instrumentos psicométricos validados (MSLQ, IMI), protocolos de seudonimización LOPDP y modelos estadísticos/ML para cuantificar en cursos reales de la EPN (≥2 cursos, ≥120 estudiantes) el efecto del uso de IA generativa sobre el rendimiento académico y la motivación estudiantil**.

---

## 4. Fundamentación Psicométrica de los Instrumentos Validados

### 4.1 Motivated Strategies for Learning Questionnaire (MSLQ)
Desarrollado por Pintrich, Smith, García y McKeachie (1991, 1993) [2], [15], el **MSLQ** es un instrumento de autorreporte diseñado específicamente para estudiantes universitarios en el contexto de un curso concreto.

- **Estructura original:** 81 ítems distribuidos en 15 subescalas en dos secciones: *Motivación* (6 subescalas, 31 ítems) y *Estrategias de Aprendizaje* (9 subescalas, 50 ítems). El manual original señala explícitamente que las subescalas son **modulares** y pueden seleccionarse individualmente según los objetivos del estudio [2].
- **Formato de respuesta:** Escala Likert de **7 puntos**, desde `1` (*"Nada verdadero en mi caso"*) hasta `7` (*"Totalmente verdadero en mi caso"*).
- **Ítems invertidos (*reverse-coded*):** Los ítems redactados negativamente deben invertirse antes de promediar la subescala aplicando:
  $$x_{\text{inv}} = 8 - x_{\text{raw}}$$
- **Cálculo de puntaje:** Media aritmética de los ítems de cada subescala (manteniendo la métrica interpretable de 1 a 7).
- **Confiabilidad de referencia:** En el manual de Pintrich et al. [2], los coeficientes $\alpha$ de Cronbach de las subescalas motivacionales se sitúan entre **0.62 y 0.93** (destacando *Autoeficacia para el Aprendizaje y Desempeño* con $\alpha = 0.93$ y *Valor de la Tarea* con $\alpha = 0.90$), mientras que en *Estrategias de Aprendizaje* oscilan entre **0.52 y 0.80** (p. ej., *Autorregulación Metacognitiva* $\alpha = 0.79$, *Pensamiento Crítico* $\alpha = 0.80$, *Regulación del Esfuerzo* $\alpha = 0.69$).

### 4.2 Intrinsic Motivation Inventory (IMI)
Basado en la **Teoría de la Autodeterminación (SDT)** de Ryan y Deci (2000) [3] y validado psicométricamente por McAuley, Duncan y Tammen (1989) [16], el **IMI** evalúa la experiencia subjetiva del estudiante frente a una actividad académica específica.

- **Estructura modular:** Hasta 7 dimensiones (*Interés/Disfrute*, *Competencia Percibida*, *Esfuerzo/Importancia*, *Presión/Tensión*, *Elección Percibida/Autonomía*, *Valor/Utilidad* y *Relación*). La subescala **Interés/Disfrute** constituye la medida directa de motivación intrínseca, mientras que **Presión/Tensión** actúa como predictor negativo [3], [16].
- **Formato de respuesta:** Escala Likert de **7 puntos**, desde `1` (*"Nada cierto"*) hasta `7` (*"Muy cierto"*).
- **Ítems invertidos y puntuación:** Se invierten los ítems formulados en sentido inverso con $x_{\text{inv}} = 8 - x_{\text{raw}}$ y se calcula la **media aritmética por subescala** (rango 1–7).
- **Justificación de uso combinado (MSLQ + IMI):** Combinar subescalas modulares de MSLQ (orientación motivacional, autoeficacia, pensamiento crítico y autorregulación) con subescalas clave de IMI (interés/disfrute, competencia percibida, autonomía y presión/tensión) permite capturar tanto la **motivación académica orientada a metas y autorregulación** como la **experiencia intrínseca y afectiva** al estudiar con o sin IA generativa, manteniendo una extensión práctica (~5–8 minutos en Microsoft Forms) que minimiza la fatiga y maximiza la tasa de respuesta en el piloto.

---

## 5. Marco Normativo y Ético (Ecuador — LOPDP y UNESCO)

En el Ecuador, el tratamiento de datos estudiantiles con fines de investigación académica se rige por la **Ley Orgánica de Protección de Datos Personales (LOPDP)** [6] y las resoluciones técnicas de la Superintendencia de Protección de Datos Personales (SPDP):

- **Principios rectores (Art. 5 LOPDP):** Licitud, lealtad, transparencia, finalidad, pertinencia y **minimización de datos personales**, proporcionalidad, confidencialidad y seguridad.
- **Legitimación y Consentimiento Informado (Arts. 7, 8, 12 y 13 LOPDP):** El consentimiento debe ser **libre, específico, informado e inequívoco**, otorgado mediante acción afirmativa verificable antes de procesar los datos, garantizando el derecho de retiro voluntario sin repercusiones académicas.
- **Seudonimización como salvaguarda técnica en investigación científica:** La LOPDP diferencia la *anonimización* irreversible de la *seudonimización*, definiendo esta última como el tratamiento de datos personales de manera tal que ya no puedan atribuirse a un titular sin utilizar información adicional conservada por separado bajo medidas técnicas de seguridad. En nuestro Componente A, aplicar un **hash criptográfico determinista (`SHA-256` con `salt` secreto en variable de entorno)** sobre el correo institucional (`@epn.edu.ec`) permite cruzar las encuestas de Microsoft Forms con los registros de rendimiento académico sin almacenar nunca nombres, cédulas ni correos en la base de datos analítica ni exponerlos en la API REST.
- **Directrices éticas internacionales:** Se incorporan los principios de la UNESCO sobre IA en educación [5]: transparencia, supervisión humana, equidad e inclusión.

---

## 6. Referencias Bibliográficas (Formato IEEE)

[1] G. Siemens y P. Long, «Penetrating the Fog: Analytics in Learning and Education,» *EDUCAUSE Review*, vol. 46, n.º 5, págs. 30-40, 2011.

[2] P. R. Pintrich, D. A. F. Smith, T. García y W. J. McKeachie, *A Manual for the Use of the Motivated Strategies for Learning Questionnaire (MSLQ)*. Ann Arbor, MI, EE. UU.: National Center for Research to Improve Postsecondary Teaching and Learning, Univ. of Michigan, 1991.

[3] R. M. Ryan y E. L. Deci, «Intrinsic and Extrinsic Motivations: Classic Definitions and New Directions,» *Contemporary Educational Psychology*, vol. 25, n.º 1, págs. 54-67, 2000. DOI: 10.1006/ceps.1999.1020.

[4] J. Cohen, *Statistical Power Analysis for the Behavioral Sciences*, 2.ª ed. Hillsdale, NJ, EE. UU.: Lawrence Erlbaum Associates, 1988.

[5] UNESCO, *Artificial Intelligence and Education: Guidance for Policy-makers*. París, Francia: Organización de las Naciones Unidas para la Educación, la Ciencia y la Cultura, 2021.

[6] Asamblea Nacional del Ecuador, *Ley Orgánica de Protección de Datos Personales (LOPDP)*, Registro Oficial Suplemento n.º 459, 26 de mayo de 2021.

[7] R. Deng, M. Jiang, X. Yu, Y. Lu y S. Liu, «Does ChatGPT Enhance Student Learning? A Systematic Review and Meta-Analysis of Experimental Studies,» *Computers & Education*, vol. 227, pág. 105224, 2025. DOI: 10.1016/j.compedu.2024.105224.

[8] R. Wu y Z. Yu, «Do AI Chatbots Improve Students Learning Outcomes? Evidence from a Meta-Analysis,» *British Journal of Educational Technology*, vol. 55, n.º 1, págs. 10-33, 2024. DOI: 10.1111/bjet.13334.

[9] P. Vaithilingam, T. Zhang y E. L. Glassman, «Expectation vs. Experience: Evaluating the Usability of Code Generation Tools Powered by Large Language Models,» en *CHI Conference on Human Factors in Computing Systems Extended Abstracts*, 2022. DOI: 10.1145/3491101.3519665.

[10] A. Tlili et al., «What if the devil is my guardian angel: ChatGPT as a case study of using chatbots in education,» *Smart Learning Environments*, vol. 10, pág. 15, 2023. DOI: 10.1186/s40561-023-00237-3.

[11] M. Anshari et al., «Adoption of artificial intelligence tools in higher education: Pedagogical strategies and ethical practices,» *Education and Information Technologies*, vol. 29, 2024. DOI: 10.1007/s10639-024-12213-9.

[12] B. C. Stahl y D. Eke, «The ethics of ChatGPT — Exploring the ethical issues of an emerging technology,» *International Journal of Information Management*, vol. 74, pág. 102700, 2024. DOI: 10.1016/j.ijinfomgt.2023.102700.

[13] D. R. E. Cotton, P. A. Cotton y J. R. Shipway, «Chatting and cheating: Ensuring academic integrity in the era of ChatGPT,» *Innovations in Education and Teaching International*, vol. 61, n.º 2, págs. 228-239, 2024. DOI: 10.1080/14703297.2023.2190148.

[14] E. Kasneci et al., «ChatGPT for good? On opportunities and challenges of large language models for education,» *Learning and Individual Differences*, vol. 103, pág. 102274, 2023. DOI: 10.1016/j.lindif.2023.102274.

[15] P. R. Pintrich, D. A. F. Smith, T. García y W. J. McKeachie, «Reliability and Predictive Validity of the Motivated Strategies for Learning Questionnaire (MSLQ),» *Educational and Psychological Measurement*, vol. 53, n.º 3, págs. 801-813, 1993. DOI: 10.1177/0013164493053003024.

[16] E. McAuley, T. Duncan y V. V. Tammen, «Psychometric Properties of the Intrinsic Motivation Inventory in a Competitive Sport Setting: A Confirmatory Factor Analysis,» *Research Quarterly for Exercise and Sport*, vol. 60, n.º 1, págs. 48-58, 1989. DOI: 10.1080/02701367.1989.10607413.

[17] J. G. Yerovi Usiña, *Revisión sistemática de la literatura sobre el impacto de la inteligencia artificial generativa en la educación universitaria*, Trabajo de Integración Curricular, Facultad de Ingeniería de Sistemas, Escuela Politécnica Nacional, Quito, Ecuador, jul. 2025.

[18] A. S. Escobar Armijos, *Plataforma web inteligente para la visualización interactiva, análisis predictivo y prescriptivo de datos públicos del Ecuador — Componente: Modelos predictivos de indicadores socioeconómicos y demográficos*, Trabajo de Integración Curricular, Facultad de Ingeniería de Sistemas, Escuela Politécnica Nacional, Quito, Ecuador, jul. 2026.

[19] L. N. Pazmiño Ramírez, *Desarrollo de un prototipo de chatbot integrando flujos predefinidos y un modelo de IA (RAG) para consultas académicas y administrativas en la FIS-EPN*, Trabajo de Integración Curricular, Facultad de Ingeniería de Sistemas, Escuela Politécnica Nacional, Quito, Ecuador, ene. 2026.

[20] C. A. Ruiz Acevedo, *Desarrollo de un simulador de clases personalizadas con IA generativa para el aprendizaje universitario — Componente: Analizador de sesgos en contenido educativo con IA*, Trabajo de Integración Curricular, Facultad de Ingeniería de Sistemas, Escuela Politécnica Nacional, Quito, Ecuador, ene. 2026.

[21] W. McKinney, *Python for Data Analysis: Data Wrangling with pandas, NumPy, and Jupyter*, 3.ª ed. Sebastopol, CA, EE. UU.: O'Reilly Media, 2022.

[22] F. Pedregosa et al., «Scikit-learn: Machine Learning in Python,» *Journal of Machine Learning Research*, vol. 12, págs. 2825-2830, 2011.
