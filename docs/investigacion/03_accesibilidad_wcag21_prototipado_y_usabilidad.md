# 03. Prototipado Accesible (Figma), Conformidad WCAG 2.1 AA (`axe-core`) y Protocolo de Usabilidad Docente

**Componente:** Componente B — Plataforma Web y Tablero de Indicadores  
**Responsable:** Sebastián Mateo Correa Defaz (`sebastian.correa@epn.edu.ec`)  
**Actividades del Plan TIC (`F_AA_233A`):** Actividad 3 (Diseño de TIC, 15 h — Prototipado en Figma con WCAG 2.1) y Actividad 9 (TIC, 25 h — Pruebas de usabilidad con $\ge 8$ docentes y auditoría WCAG 2.1 con `axe-core`).

---

## 1. Matriz de Conformidad WCAG 2.1 Nivel AA para Tableros de Analítica

Las visualizaciones interactivas representan un reto específico de accesibilidad [1]. Los wireframes en **Figma** y la implementación en **React + Tailwind CSS** deberán cumplir explícitamente los siguientes criterios de éxito de **WCAG 2.1 Nivel AA** [1]:

| Principio | Criterio WCAG 2.1 | Nivel | Aplicación Concreta en el Tablero del Componente B |
| :--- | :--- | :---: | :--- |
| **Perceptible** | **1.1.1 Contenido no textual** | A | Todo gráfico SVG/Canvas incluye `role="img"`, `aria-label` descriptivo con hallazgo resumido y un botón de alternancia **"Ver como tabla de datos"** (`<table>` semántica con `<caption>`, `<th scope="col|row">`). |
| | **1.3.1 Información y relaciones** | A | Uso estricto de *landmarks* HTML5 (`<header>`, `<nav>`, `<main>`, `<section aria-labelledby="...">`), jerarquía ordenada de encabezados (`h1` → `h2` → `h3`) y etiquetas `<label>` explícitas en todos los filtros. |
| | **1.4.1 Uso del color** | A | El color **nunca** es el único portador de significado: las series de gráficos combinan paleta daltónico-segura (*colorblind-safe*, ej. Okabe-Ito) con **patrones/tramas, formas de marcador distintas y etiquetas numéricas directas**. |
| | **1.4.3 Contraste (mínimo)** | AA | Relación de contraste $\ge \mathbf{4.5:1}$ para texto normal y $\ge \mathbf{3:1}$ para texto grande, bordes de inputs, ejes y objetos gráficos (verificado desde los *tokens* de color en Figma). |
| | **1.4.10 Reajuste (*Reflow*)** | AA | Diseño responsivo sin desplazamiento horizontal en pantallas de `320 px` o con zoom del navegador al `200 %` / `400 %`. |
| **Operable** | **2.1.1 Teclado** | A | Navegación completa sin ratón (`Tab`, `Shift+Tab`, `Enter`, `Space`, `Escape`, flechas en pestañas y puntos de datos) en filtros, módulos del tablero y exportación de reportes. |
| | **2.4.1 Evitar bloques** | A | Enlace visible al recibir foco *"Saltar al contenido principal"* (`Skip to main content`) al inicio de cada vista. |
| | **2.4.7 Foco visible** | AA | Anillo de foco de alto contraste (`focus-visible:ring-2`) persistente en todos los controles interactivos. |
| **Comprensible** | **3.3.1 / 3.3.2 Errores y etiquetas** | A | Mensajes claros ante filtros vacíos, errores RFC 7807 de la API o celdas suprimidas ($n < 5$), anunciados con regiones vivas `aria-live="polite"`. |
| **Robusto** | **4.1.2 Nombre, función, valor** | A | Componentes interactivos con estados ARIA válidos (`aria-expanded`, `aria-selected`, `aria-pressed`) sin atributos duplicados ni roles inválidos. |

---

## 2. Lineamientos de Prototipado en Figma (Actividad 3 — Diseño de TIC)

El prototipo interactivo en Figma estructurará un sistema de diseño institucional sobrio (inspirado en la identidad EPN y buenas prácticas validadas en Ruiz Acevedo, 2026) con 5 pantallas base:
1. **Inicio de sesión institucional** (acceso por rol con mensajes de error accesibles).
2. **Vista general del Tablero (Módulo 1):** barra lateral colapsable, filtro global por curso/período, 4 tarjetas KPI con iconos + etiquetas y resumen de calidad.
3. **Vistas Analíticas (Módulos 2, 3 y 4):** pestañas accesibles (*Rendimiento*, *Motivación MSLQ/IMI*, *Uso de IA*) con interruptor *"Gráfico / Tabla"* visible en cada tarjeta y *tooltips* interpretativos sobre $d$ de Cohen e IC 95 %.
4. **Vista de Patrones ML y Confiabilidad (Módulos 5 y 6):** perfiles de clústeres, ranking SHAP/permutación y tabla de $\alpha$ de Cronbach.
5. **Centro de Reportes:** previsualización de filtros aplicados y botones claros de descarga en **PDF** y **CSV**.

---

## 3. Estrategia de Verificación de Accesibilidad con `axe-core`

La verificación de accesibilidad se integrará en dos capas complementarias [2]:

1. **Auditoría automatizada continua (`axe-core`):**
   - Ejecución de pruebas automatizadas sobre todas las rutas y estados del tablero mediante `@axe-core/playwright` (reglas `wcag2a`, `wcag2aa`, `wcag21a`, `wcag21aa`), además de la extensión *axe DevTools* para el informe de evidencias de la Actividad 9.
   - **Criterio de aceptación:** **0 violaciones críticas y 0 violaciones serias** en todas las vistas principales del tablero y reportes.
2. **Auditoría manual complementaria (lo que `axe-core` no detecta automáticamente):**
   - Recorrido completo solo con teclado verificando orden lógico de tabulación y ausencia de trampas de foco.
   - Prueba con lector de pantalla (NVDA en Windows) confirmando que los títulos de gráficos, actualizaciones `aria-live` y tablas alternativas son comprensibles para un docente.

---

## 4. Protocolo de Pruebas de Usabilidad con Docentes (Mínimo 8 Participantes)

Conforme a la Actividad 9 de `F_AA_233A`, se ejecutará un estudio formal de usabilidad en dos fases [3]–[5]:

1. **Evaluación Heurística Formativa (previa al piloto con docentes):** Inspección interna contra las **10 Heurísticas de Usabilidad de Nielsen** [5] (visibilidad del estado del sistema, correspondencia con el lenguaje académico real, consistencia, prevención de errores y diseño minimalista).
2. **Pruebas Sumativas con $\ge 8$ Docentes e Investigadores de la EPN:**
   - **Escenarios realistas cronometrados (5 tareas):**
     - *T1:* Filtrar por un curso piloto y verificar tasa de consentimiento y tamaño de muestra ($n$).
     - *T2:* Identificar si existe una diferencia estadísticamente significativa y el tamaño del efecto ($d$ de Cohen) en rendimiento académico entre estudiantes con y sin uso de IA.
     - *T3:* Localizar la subescala de MSLQ o IMI con mayor brecha entre modalidades de uso y alternar a la vista tabular accesible.
     - *T4:* Interpretar el clúster de mayor riesgo y las 3 variables más influyentes según el modelo ML.
     - *T5:* Generar y descargar un reporte en formato PDF con los resultados del curso filtrado.
   - **Métricas objetivas registradas:** tasa de finalización exitosa ($\ge 85\,\%$), tiempo por tarea y número de errores/asistencias.
   - **Evaluación subjetiva estandarizada — System Usability Scale (SUS):** Al finalizar las tareas, cada docente completa el cuestionario validado de 10 ítems de **Brooke (1996)** [3] (escala Likert 1–5, puntaje transformado a 0–100).
   - **Criterio de aceptación (Bangor, Kortum & Miller, 2008 [4]):** Puntaje promedio **SUS $\ge 68$** (promedio de referencia de la industria), fijando como meta de calidad **SUS $\ge 75$** (*Bueno / Excelente*).

---

## 5. Referencias Bibliográficas (Formato IEEE)

[1] W3C, *Web Content Accessibility Guidelines (WCAG) 2.1*, W3C Recommendation, jun. 2018 (actualizado 2023). Disponible: https://www.w3.org/TR/WCAG21/

[2] Deque Systems, *axe-core: Accessibility engine for automated Web UI testing*, documentación técnica oficial. Disponible: https://github.com/dequelabs/axe-core

[3] J. Brooke, «SUS: A quick and dirty usability scale,» en *Usability Evaluation in Industry*, P. W. Jordan, B. Thomas, B. A. Weerdmeester y I. L. McClelland, Eds. Londres, Reino Unido: Taylor & Francis, 1996, págs. 189-194.

[4] A. Bangor, P. T. Kortum y J. T. Miller, «An Empirical Evaluation of the System Usability Scale,» *International Journal of Human-Computer Interaction*, vol. 24, n.º 6, págs. 574-594, 2008. DOI: 10.1080/10447310802205776.

[5] J. Nielsen, «10 Usability Heuristics for User Interface Design,» Nielsen Norman Group, 1994 (actualizado 2024). Disponible: https://www.nngroup.com/articles/ten-usability-heuristics/
