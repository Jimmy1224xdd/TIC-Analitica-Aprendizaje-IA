# 01. Revisión de Buenas Prácticas en Tableros de Learning Analytics y Requerimientos

**Proyecto:** Desarrollo de una Plataforma de Analítica de Aprendizaje para Evaluar el Impacto de la IA Generativa en el Rendimiento Académico y la Motivación Estudiantil  
**Componente:** Componente B — Plataforma Web y Tablero de Indicadores  
**Responsable:** Sebastián Mateo Correa Defaz (`sebastian.correa@epn.edu.ec`)  
**Contraparte Componente A:** Jimmy Damian Arias Morales (`jimmy.arias@epn.edu.ec`)  
**Director:** Dr. Enrique Andrés Larco Ampudia, PhD. (`andres.larco@epn.edu.ec`)  
**Actividad del Plan TIC (`F_AA_233A`):** Actividad 1 (Diseño de TIC, 16 h) — Análisis de requerimientos con docentes e investigadores y revisión de buenas prácticas en tableros de *learning analytics*.

---

## 1. Fundamentos y Estado del Arte en Tableros de Analítica de Aprendizaje (LAD)

Los tableros de analítica de aprendizaje (*Learning Analytics Dashboards*, LAD) son aplicaciones visuales que consolidan indicadores de comportamiento, rendimiento y estados afectivo-motivacionales para apoyar la toma de decisiones pedagógicas e institucionales [1], [2]. Sin embargo, las principales revisiones sistemáticas del campo —Bodily y Verbert [1], Sedrakyan et al. [2] y Matcha et al. [3]— evidencian debilidades recurrentes en implementaciones tradicionales que este componente aborda por diseño:

1. **Superar la falacia de *"ver equivale a cambiar"*:** Matcha et al. [3] demostraron que gran parte de los tableros universitarios muestran métricas descriptivas aisladas sin vínculo con teorías de aprendizaje ni acciones pedagógicas. Para evitarlo, adoptamos el enfoque **MULAS** (*Model for User-Centered Learning Analytics Systems*): $\text{Teoría (MSLQ/IMI)} \rightarrow \text{Diseño Centrado en el Usuario} \rightarrow \text{Retroalimentación Interpretable} \rightarrow \text{Evaluación Empírica}$.
2. **Retroalimentación orientada al proceso y no solo al resultado:** Sedrakyan et al. [2] resaltan que exponer únicamente promedios de notas resulta tardío e insuficiente; el tablero debe vincular el rendimiento académico con **estrategias de uso de IA generativa** (*exploratorio, asistido, automatizado*) y **dimensiones motivacionales** (autoeficacia, valor de la tarea, autorregulación, interés/disfrute y presión/tensión).
3. **Transparencia estadística para docentes e investigadores:** En lugar de mostrar diferencias simples de promedios que pueden inducir conclusiones erróneas, cada visualización comparativa debe presentar explícitamente el tamaño muestral ($n$), la magnitud práctica del efecto ($d$ de Cohen o $r$), los intervalos de confianza al 95 % y el nivel de confiabilidad de los instrumentos ($\alpha$ de Cronbach) provenientes de la API del Componente A.
4. **Privacidad y ética visual:** En concordancia con la **LOPDP del Ecuador** [4] y el protocolo del Componente A, la plataforma web **nunca muestra identidades ni datos personales de estudiantes**, presentando únicamente agregados por curso, grupo de uso o perfil latente (y respetando las banderas de supresión estadística cuando $n < 5$).

---

## 2. Lecciones de los Antecedentes Web de la FIS-EPN

A partir de la revisión de los trabajos previos de la misma línea de investigación en la Facultad de Ingeniería de Sistemas (EPN):

- **Piuri Herrera (2025–2026) — Plataforma Web para Generador de Material Didáctico con IA:** Demostró la eficacia de una arquitectura web desacoplada consumiendo microservicios analíticos/IA en Python mediante contratos REST documentados en Swagger y desplegada en infraestructura institucional (DGIP-EPN).
- **Ruiz Acevedo (Ene. 2026) — Analizador de Sesgos en Contenido Educativo con IA:** Validó el stack **React 18 + Tailwind CSS** con componentes accesibles (ARIA), tarjetas KPI superiores, paneles de detalle sincronizados y paletas con contraste **WCAG 2.1** verificadas en contextos educativos de la EPN.
- **Data Hub EPN (Caiza, Defaz, Escobar & Rojas, Jul. 2026):** Confirmó el modelo de consumo desacoplado de endpoints JSON de modelos predictivos y clústeres (FastAPI) hacia tableros interactivos para usuarios no técnicos, destacando la importancia de comunicar **intervalos de confianza** y **explicabilidad (importancia de variables / SHAP)** de forma comprensible.

---

## 3. Análisis de Requerimientos (Docentes, Investigadores y Administradores)

### 3.1 Perfiles de Usuario y Roles
- **Docente EPN:** Consulta el comportamiento de sus cursos piloto (participación, uso de IA, comparación de rendimiento y motivación) y descarga reportes resumidos para orientar estrategias didácticas.
- **Investigador / Director de TIC:** Explora comparaciones entre cursos, tamaños de efecto ($d$ de Cohen, IC 95 %), confiabilidad psicométrica ($\alpha$ de Cronbach), clústeres ML e importancia de variables, y exporta reportes estructurados (PDF/CSV) para publicación académica.
- **Administrador de Plataforma:** Gestiona cuentas/roles, visibilidad de cursos piloto, configuración de conexión con la API analítica del Componente A y mantenimiento institucional en servidores EPN.

### 3.2 Matriz de Requerimientos Funcionales del Componente B

| Código | Requerimiento Funcional | Prioridad | Trazabilidad `F_AA_233A` |
| :--- | :--- | :---: | :--- |
| `RF-B01` | Autenticación segura y control de acceso basado en roles (`admin`, `researcher`, `faculty`). | Alta | Actividad 5 (Gestión de usuarios y roles) |
| `RF-B02` | **Módulo 1 — Resumen Ejecutivo y Calidad de Muestra:** KPIs de $N$ participantes, tasa de consentimiento, cursos piloto y registros cruzados encuesta-notas. | Alta | Actividad 6 (Tablero $\ge 5$ módulos) |
| `RF-B03` | **Módulo 2 — Impacto en Rendimiento Académico:** Comparativa visual con/sin IA y por modalidad didáctica con medias, medianas, $d$ de Cohen e IC 95 %. | Alta | Actividad 6 y 7 |
| `RF-B04` | **Módulo 3 — Perfil Motivacional (MSLQ e IMI):** Visualización comparativa de subescalas motivacionales y de autorregulación (radar/barras agrupadas con IC 95 % y vista tabular accesible). | Alta | Actividad 6 y 7 |
| `RF-B05` | **Módulo 4 — Hábitos y Patrones de Uso de IA Generativa:** Distribución de frecuencia, herramientas (ChatGPT, Copilot, Gemini, DeepSeek), tareas, brecha gratuito/pago e índice de dependencia. | Alta | Actividad 6 y 7 |
| `RF-B06` | **Módulo 5 — Analítica Avanzada (ML y Perfiles):** Visualización de clústeres de estudiantes (centroides y Silhouette), desempeño de modelos predictivos y ranking de importancia de variables (SHAP/permutación). | Alta | Actividad 6 y 7 |
| `RF-B07` | **Módulo 6 (Complementario) — Confiabilidad Psicométrica:** Semáforo y tabla de $\alpha$ de Cronbach por subescala MSLQ/IMI para transparencia científica. | Media | Actividad 6 y 7 |
| `RF-B08` | **Generación Automática de Reportes:** Exportación descargable en **PDF** (informe ejecutivo con gráficos y tablas estadísticas) y **CSV** (tablas agregadas sin PII) según los filtros activos. | Alta | Actividad 8 (Reportes descargables) |
| `RF-B09` | **Alternativa Tabular y Filtros Accesibles:** Todo gráfico interactivo debe ofrecer alternancia a tabla HTML semántica (`<table>`) y navegación completa por teclado. | Alta | Actividad 3 y 9 (WCAG 2.1 AA) |

### 3.3 Requerimientos No Funcionales
- **Accesibilidad:** Conformidad **WCAG 2.1 Nivel AA** verificada con `axe-core` (cero violaciones críticas/serias) y auditoría manual de teclado.
- **Usabilidad:** Puntaje **SUS $\ge 68$** (objetivo $\ge 75$) validado en pruebas con **mínimo 8 docentes** de la EPN.
- **Rendimiento:** Tiempo de carga inicial del tablero $\le 3\text{ s}$ y respuesta de filtros con caché inteligente de la API del Componente A.
- **Despliegue Institucional:** Contenedorización con Docker lista para operación en servidores de la EPN, acompañada de manual técnico de administración.

---

## 4. Referencias Bibliográficas (Formato IEEE)

[1] R. Bodily y K. Verbert, «Review of Research on Student-Facing Learning Analytics Dashboards and Educational Recommender Systems,» *IEEE Transactions on Learning Technologies*, vol. 10, n.º 4, págs. 405-418, 2017. DOI: 10.1109/TLT.2017.2740172.

[2] G. Sedrakyan, J. Malmberg, K. Verbert, S. Järvelä y P. A. Kirschner, «Linking learning behavior analytics and learning science concepts: Designing a learning analytics dashboard for feedback to support learning regulation,» *Computers in Human Behavior*, vol. 107, pág. 105512, 2020 (en línea 2018). DOI: 10.1016/j.chb.2018.05.004.

[3] W. Matcha, N. A. Uzir, D. Gašević y A. Pardo, «A Systematic Review of Empirical Studies on Learning Analytics Dashboards: A Self-Regulated Learning Perspective,» *IEEE Transactions on Learning Technologies*, vol. 13, n.º 2, págs. 226-245, 2020 (en línea 2019). DOI: 10.1109/TLT.2019.2916802.

[4] Asamblea Nacional del Ecuador, *Ley Orgánica de Protección de Datos Personales (LOPDP)*, Registro Oficial Suplemento n.º 459, 26 de mayo de 2021.

[5] C. A. Ruiz Acevedo, *Desarrollo de un simulador de clases personalizadas con IA generativa para el aprendizaje universitario — Componente: Analizador de sesgos en contenido educativo con IA*, TIC, FIS-EPN, Quito, Ecuador, ene. 2026.

[6] A. S. Escobar Armijos, *Plataforma web inteligente para la visualización interactiva, análisis predictivo y prescriptivo de datos públicos del Ecuador*, TIC, FIS-EPN, Quito, Ecuador, jul. 2026.
