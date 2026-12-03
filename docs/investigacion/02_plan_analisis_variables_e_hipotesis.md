# 02. Plan de Análisis: Operacionalización de Variables, Hipótesis y Métodos Estadísticos / ML

**Componente:** Componente A — Instrumentación y Motor de Analítica de Aprendizaje  
**Responsable:** Jimmy Damian Arias Morales (`jimmy.arias@epn.edu.ec`)  
**Actividad del Plan TIC:** Semana 2 (Diseño de TIC, 16 h) — Plan de análisis (variables, hipótesis y métodos) y diseño metodológico.

---

## 1. Marco Metodológico Integrado

Siguiendo las mejores prácticas validadas en el antecedente institucional **Data Hub EPN** (Escobar Armijos, 2026) y el Plan TIC aprobado (`F_AA_234A`), el Componente A articula dos niveles metodológicos complementarios:

1. **Gestión del desarrollo de software (Scrum + Azure DevOps / GitHub):** Organización incremental por hitos alineados a las 4 fases del Plan TIC (288 h), con trazabilidad en repositorios espejo (Azure DevOps ↔ GitHub) y contrato OpenAPI acordado con el Componente B (Sebastián Correa).
2. **Ciclo de vida analítico (CRISP-DM):**
   - *Comprensión del problema académico:* Cuantificar el impacto del uso de IA generativa en rendimiento y motivación en la EPN.
   - *Comprensión de los datos:* Análisis exploratorio (EDA), tasas de consentimiento, valores faltantes, anomalías y confiabilidad psicométrica ($\alpha$ de Cronbach).
   - *Preparación de datos:* Seudonimización (`SHA-256 + salt`), limpieza, inversión de ítems negativos ($8 - x$), cálculo de puntajes por subescala, cruce con rendimiento académico y control estricto contra *data leakage*.
   - *Modelado estadístico y ML:* Pruebas comparativas con tamaños de efecto e IC 95 %, modelos supervisados (predicción/explicación de rendimiento y motivación) y clustering no supervisado (perfiles de uso de IA).
   - *Evaluación:* Validación cruzada estratificada, análisis de residuos, explicabilidad (importancia por permutación / SHAP) y verificación de coherencia pedagógica.
   - *Despliegue:* Exposición de indicadores, métricas y metadatos de validez mediante API REST documentada (FastAPI + Docker).

### Diseño del Estudio Piloto y Potencia Estadística
- **Diseño:** Estudio cuantitativo, observacional-comparativo (o cuasi-experimental según disponibilidad docente) en **mínimo 2 cursos universitarios de la EPN** con una muestra mínima de **$n \ge 120$ estudiantes** con consentimiento informado válido.
- **Justificación de potencia estadística (Cohen, 1988):** Para una comparación bilateral entre dos grupos independientes ($\alpha = 0.05$, potencia estadística $1 - \beta = 0.80$) orientada a detectar un tamaño de efecto mediano ($d = 0.50$, consistente con el rango $0.45\text{–}0.55$ reportado por los meta-análisis de Deng et al., 2025 y Wu & Yu, 2024), el tamaño muestral mínimo requerido es de $n \approx 64$ por grupo ($N = 128$ total) o $n \ge 120$ con potencia $1 - \beta \approx 0.78\text{–}0.80$. El criterio mínimo institucional ($N \ge 120$) garantiza rigor inferencial suficiente.

---

## 2. Matriz de Operacionalización de Variables

| Grupo | Código | Variable | Tipo / Escala | Fuente | Definición Operacional / Cálculo |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Uso de IA Generativa (Independientes)** | `ai_user_group` | Grupo de uso de IA generativa | Categórica binaria (`con_ia` / `sin_ia`) | Microsoft Forms | `con_ia` si frecuencia $\ge$ ocasional (mensual/semanal/diaria); `sin_ia` si nunca/casi nunca (o según corte experimental de curso). |
| | `ai_usage_level` | Nivel de intensidad de uso | Ordinal (0–4) | Microsoft Forms | 0: Nunca, 1: Rara vez, 2: Semanal (1–2 días), 3: Frecuente (3–5 días), 4: Diario. |
| | `ai_tools_used` | Herramientas de IAg utilizadas | Multiselección (dummies binarias) | Microsoft Forms | ChatGPT, GitHub Copilot, Gemini, Claude, DeepSeek, Perplexity, Otra. |
| | `ai_task_types` | Tipos de tareas académicas asistidas | Multiselección | Microsoft Forms | Comprensión de conceptos, depuración/código, redacción/resúmenes, preparación de exámenes, generación completa de entregas. |
| | `ai_pedagogical_mode` | Modalidad de uso didáctico (taxonomía Yerovi, 2025) | Categórica nominal (3 niveles) | Microsoft Forms | `exploratorio` (comprensión/ideas), `asistido` (retroalimentación/tutoría), `automatizado` (delegación directa de solución). |
| | `ai_dependency_score` | Índice de dependencia percibida de IA | Continua (1.0–7.0) | Microsoft Forms | Media de 4 ítems Likert (1–7) sobre dificultad para resolver tareas sin IA y verificación crítica de respuestas (ítems críticos invertidos). |
| **Motivación — MSLQ (Dependientes)** | `mslq_intrinsic` | Orientación a metas intrínsecas | Continua (1.0–7.0) | Microsoft Forms | Media de 3 ítems Likert (1–7) adaptados de Pintrich et al. (1991). |
| | `mslq_extrinsic` | Orientación a metas extrínsecas | Continua (1.0–7.0) | Microsoft Forms | Media de 3 ítems Likert (1–7). |
| | `mslq_task_value` | Valor de la tarea | Continua (1.0–7.0) | Microsoft Forms | Media de 4 ítems Likert (1–7). |
| | `mslq_self_efficacy` | Autoeficacia para el aprendizaje y desempeño | Continua (1.0–7.0) | Microsoft Forms | Media de 4 ítems Likert (1–7). |
| | `mslq_metacog_selfreg` | Autorregulación metacognitiva | Continua (1.0–7.0) | Microsoft Forms | Media de 4 ítems Likert (1–7), con inversión ($8 - x$) de ítems negativos `(R)`. |
| | `mslq_effort_reg` | Regulación del esfuerzo | Continua (1.0–7.0) | Microsoft Forms | Media de 3 ítems Likert (1–7), con inversión ($8 - x$) de ítems negativos `(R)`. |
| **Motivación — IMI (Dependientes)** | `imi_interest` | Interés / Disfrute (motivación intrínseca directa) | Continua (1.0–7.0) | Microsoft Forms | Media de 4 ítems Likert (1–7) adaptados de Ryan & Deci / McAuley et al., con inversión `(R)`. |
| | `imi_competence` | Competencia percibida | Continua (1.0–7.0) | Microsoft Forms | Media de 3 ítems Likert (1–7). |
| | `imi_choice` | Elección percibida (autonomía) | Continua (1.0–7.0) | Microsoft Forms | Media de 3 ítems Likert (1–7), con inversión `(R)`. |
| | `imi_pressure` | Presión / Tensión (correlato negativo) | Continua (1.0–7.0) | Microsoft Forms | Media de 3 ítems Likert (1–7), con inversión `(R)` (mayor puntaje = mayor presión/tensión). |
| **Rendimiento Académico (Dependientes)** | `grade_normalized` | Calificación académica normalizada | Continua (0.0–10.0) | Exportación Moodle / Docente | Calificación final o parcial estandarizada a escala institucional EPN (0–10). |
| | `approval_status` | Estado de aprobación | Binaria (`1` aprobado / `0` reprobado) | Exportación Moodle / Docente | Basada en nota mínima de aprobación institucional ($\ge 7.0/10$ o umbral de la asignatura). |
| | `submission_rate` | Tasa de entrega / asistencia | Continua (0.0–1.0) | Exportación Moodle / Docente | Proporción de actividades entregadas o asistencia registrada (si está disponible en el curso piloto). |
| **Control / Covariables** | `course_id` | Curso / asignatura piloto | Categórica | Sistema / Forms | Identificador del paralelo/asignatura participante. |
| | `semester_level` | Nivel / semestre cursado | Ordinal | Microsoft Forms | Semestre actual del estudiante (1.º a 10.º). |
| | `ai_access_tier` | Tipo de acceso a herramientas IA | Categórica | Microsoft Forms | Solo gratuito vs. suscripción paga / licencia educativa (control de brecha digital señalada en Yerovi, 2025). |
| **Trazabilidad Ética** | `student_hash` | Identificador seudonimizado | String hex (64 chars) | Servicio `SHA-256 + salt` | Clave determinista para cruzar encuesta y calificaciones sin almacenar PII. |

---

## 3. Hipótesis de Investigación

- **$H_1$ (Efecto en rendimiento académico):**
  - $H_{01}$: No existe diferencia estadísticamente significativa en el rendimiento académico (`grade_normalized`) entre los estudiantes con uso pedagógico/frecuente de IA generativa y aquellos sin uso (o uso bajo).
  - $H_{a1}$: Existe una diferencia estadísticamente significativa en el rendimiento académico entre ambos grupos (evaluada mediante prueba bilateral y magnitud de efecto $d$ de Cohen / $r$).
- **$H_2$ (Efecto en motivación estudiantil — MSLQ e IMI):**
  - $H_{02}$: No existe diferencia estadísticamente significativa en las subescalas de motivación (autoeficacia, valor de la tarea, interés/disfrute, competencia percibida y autonomía) entre grupos con y sin uso de IA generativa.
  - $H_{a2}$: Los estudiantes que utilizan IA generativa de forma exploratoria o asistida presentan diferencias significativas en sus puntajes de motivación intrínseca y autoeficacia respecto al grupo de contraste.
- **$H_3$ (Efecto diferenciador de la modalidad de uso y dependencia):**
  - $H_{03}$: La modalidad de uso (`exploratorio`, `asistido`, `automatizado`) y el índice de dependencia (`ai_dependency_score`) no se asocian con el rendimiento académico ni con la autorregulación metacognitiva (`mslq_metacog_selfreg`).
  - $H_{a3}$: El uso `automatizado` con alta dependencia se asocia con menor autorregulación metacognitiva o menor desempeño en evaluaciones individuales frente al uso `asistido`/`exploratorio`.
- **$H_4$ (Patrones latentes y capacidad explicativa ML):**
  - Existen perfiles diferenciados de estudiantes (clústeres latentes) definidos conjuntamente por sus hábitos de uso de IA, perfil motivacional y desempeño académico, verificables mediante métricas de calidad de agrupamiento (Silhouette) y modelos predictivos validados con validación cruzada.

---

## 4. Plan de Métodos Estadísticos y de Aprendizaje Automático

### 4.1 Análisis de Confiabilidad Psicométrica
Antes de cualquier comparación inferencial, se calcula el coeficiente **$\alpha$ de Cronbach** para cada subescala de MSLQ, IMI e índice de dependencia de IA:
- $\alpha \ge 0.70$: confiabilidad aceptable a buena (criterio estándar para análisis confirmatorio).
- $0.60 \le \alpha < 0.70$: aceptable en subescalas cortas/exploratorias (conforme al manual original de Pintrich et al., 1991), documentando la limitación en el informe analítico.
- $\alpha < 0.60$: se evalúa la correlación ítem-total corregida para detectar ítems problemáticos antes de agregar la subescala.

### 4.2 Análisis Estadístico Comparativo (Con vs. Sin IA / Por Niveles)
1. **Verificación de supuestos:**
   - Normalidad por grupo: prueba de **Shapiro-Wilk** ($\alpha = 0.05$) y gráficos Q-Q.
   - Homogeneidad de varianzas: prueba de **Levene**.
2. **Pruebas de contraste y tamaños de efecto:**
   - **Caso paramétrico (normalidad cumplida):** Prueba **$t$ de Welch** (robusta ante varianzas desiguales) con tamaño de efecto **$d$ de Cohen** (o **$g$ de Hedges** para corrección de muestra finita) e **intervalo de confianza al 95 %**. Para $>2$ grupos (p. ej., niveles o modalidades de uso): ANOVA de Welch + $\eta^2_p$ y post-hoc Games-Howell.
   - **Caso no paramétrico (normalidad rechazada):** Prueba **$U$ de Mann-Whitney** con tamaño de efecto **$r$ de Rosenthal** ($r = |Z|/\sqrt{N}$) y **$\delta$ de Cliff**, acompañados de **intervalos de confianza al 95 % mediante remuestreo bootstrap (1000–5000 iteraciones)**, siguiendo la estrategia validada en Data Hub EPN [18]. Para $>2$ grupos: Kruskal-Wallis + $\epsilon^2$ y post-hoc Dunn con corrección de Holm-Bonferroni.
3. **Corrección por comparaciones múltiples:** Control de tasa de falsos descubrimientos (**Benjamini-Hochberg FDR**) al contrastar simultáneamente múltiples subescalas de MSLQ e IMI.
4. **Interpretación estándar de $d$ de Cohen [4]:** $|d| \approx 0.20$ pequeño, $|d| \approx 0.50$ mediano, $|d| \ge 0.80$ grande.

### 4.3 Modelos de Aprendizaje Automático (`scikit-learn`)
Todo el modelado se implementa mediante `sklearn.pipeline.Pipeline` (escalado `StandardScaler` ajustado exclusivamente dentro de cada fold de entrenamiento para garantizar **cero *data leakage***) y semilla fija (`random_state=42`):

1. **Aprendizaje Supervisado (Predicción y Factores Asociados al Rendimiento):**
   - **Regresión** (target: `grade_normalized`): comparación de **Regresión Ridge** (baseline lineal interpretable ante colinealidad entre subescalas MSLQ/IMI), **Random Forest Regressor** y **Gradient Boosting Regressor**.
   - **Clasificación** (target: `approval_status` o desempeño alto/medio/bajo): **Regresión Logística regularizada (L2)** y **Random Forest Classifier**.
   - **Validación:** Validación cruzada repetida/estratificada (`RepeatedKFold` / `StratifiedKFold`, $k = 5$) reportando MAE, RMSE, $R^2$ (regresión) y F1-macro, ROC-AUC, Precisión y Recall (clasificación), contrastados contra un modelo *baseline* (`DummyRegressor` / `DummyClassifier`).
   - **Explicabilidad (XAI):** Importancia de variables por permutación (`permutation_importance`) y valores **SHAP** (heredados de Data Hub EPN) para exponer al Componente B qué variables de uso de IA y motivación explican mejor el desempeño.
2. **Aprendizaje No Supervisado (Identificación de Perfiles de Uso y Desempeño):**
   - Reducción de dimensionalidad con **PCA** (criterio de Kaiser y varianza acumulada $\ge 75\text{–}80\,\%$) sobre variables estandarizadas de uso de IA, subescalas MSLQ/IMI y calificación.
   - Comparación de **K-Means** y **Gaussian Mixture Models (GMM)** para $k \in \{2, 3, 4, 5\}$, seleccionando el $k$ óptimo por método del codo, **coeficiente de Silhouette**, índice de Calinski-Harabasz y coherencia pedagógica de los centroides (p. ej., *Uso Crítico-Asistido / Alto Desempeño*, *Uso Moderado / Equilibrado*, *Uso Automatizado-Dependiente / Riesgo*).
