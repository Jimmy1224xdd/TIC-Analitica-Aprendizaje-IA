# Investigación y Diseño Metodológico

## Componente B — Plataforma Web y Tablero de Indicadores

Documentación fundamentada correspondiente a la **Fase de Diseño de TIC (48 h)** del **Componente B: Plataforma Web y Tablero de Indicadores** (*Sebastián Mateo Correa Defaz — EPN 2026-B*), alineada al formulario aprobado `F_AA_233A` y al contrato API REST del **Componente A** (*Jimmy Damian Arias Morales*).

### Índice de Documentos

1. [01. Revisión de Buenas Prácticas en Tableros de Learning Analytics y Levantamiento de Requerimientos](./01_revision_tableros_la_y_buenas_practicas.md)  
   Síntesis de revisiones sistemáticas sobre *Learning Analytics Dashboards* (Bodily & Verbert, 2017; Sedrakyan et al., 2018; Matcha et al., 2019 — modelo MULAS), requerimientos de docentes e investigadores de la EPN, lecciones de antecedentes web de la FIS-EPN y referencias IEEE.
2. [02. Arquitectura Web, Módulos del Tablero e Integración con la API del Componente A](./02_arquitectura_web_y_consumo_api_componente_a.md)  
   Arquitectura Front-End / Back-End / Base de Datos, especificación de los 5+ módulos de visualización interactiva, módulo de generación automática de reportes (PDF/CSV), mapa exacto de consumo de los endpoints `/api/v1/` del Componente A y despliegue en servidores EPN.
3. [03. Prototipado Accesible (Figma), Conformidad WCAG 2.1 AA (`axe-core`) y Protocolo de Usabilidad Docente (SUS)](./03_accesibilidad_wcag21_prototipado_y_usabilidad.md)  
   Criterios **WCAG 2.1 AA** aplicados a gráficos de analítica, estrategia de verificación automatizada con **`axe-core`** y manual, lineamientos de wireframes en **Figma** y protocolo de evaluación de usabilidad con **mínimo 8 docentes** (escenarios, Heurísticas de Nielsen y escala **SUS**).

## Componente A — Instrumentación y Motor de Analítica de Aprendizaje

Documentación fundamentada correspondiente a la **Fase de Diseño de TIC (48 h)** del **Componente A: Instrumentación y Motor de Analítica de Aprendizaje** (*Jimmy Damian Arias Morales — EPN 2026-B*).

### Índice de Documentos

1. [01. Revisión Bibliográfica y Análisis de Antecedentes Institucionales](./01_revision_bibliografica_y_antecedentes.md)  
   *Learning Analytics* (Siemens & Long), síntesis crítica de los 5 antecedentes EPN (`Yerovi 2025`, `Collaguazo/Piuri/Rengifo`, `Cruz/Pazmiño 2026`, `Córdova/Pillaga/Sánchez/Ruiz 2026` y `Data Hub EPN 2026`), meta-análisis recientes (2023–2025), fundamentación psicométrica de **MSLQ** e **IMI**, marco legal **LOPDP Ecuador** y referencias en formato IEEE.
2. [02. Plan de Análisis: Operacionalización de Variables, Hipótesis y Métodos Estadísticos / ML](./02_plan_analisis_variables_e_hipotesis.md)  
   Enfoque híbrido **Scrum + CRISP-DM**, potencia estadística ($N \ge 120$), matriz completa de operacionalización, hipótesis ($H_1\text{–}H_4$), pruebas paramétricas/no paramétricas ($d$ de Cohen, bootstrap IC 95 %, FDR), modelos supervisados/no supervisados (`scikit-learn`) y explicabilidad (SHAP).
3. [03. Protocolo Ético, Consentimiento Informado y Diseño de Encuesta en Microsoft Forms (EPN)](./03_protocolo_etico_y_diseno_microsoft_forms.md)  
   Cumplimiento LOPDP, seudonimización `SHA-256 + salt`, texto formal de consentimiento informado, cuestionario exacto de 45 preguntas listo para crear en **Microsoft Forms institucional** (uso de IA, MSLQ e IMI con ítems invertidos) y reglas automáticas de control de calidad.
4. [04. Arquitectura Técnica, Modelo de Datos y Contrato API REST (Componente A → Componente B)](./04_arquitectura_modelo_datos_y_contrato_api.md)  
   Arquitectura modular alineada a `COMPONENTE_A.md`, diagrama ER sin PII, catálogo de endpoints `/api/v1/` (`snake_case`, RFC 7807, OpenAPI/Swagger) para el tablero del Componente B (Sebastián Correa) y estrategia de ramas espejo Azure DevOps ↔ GitHub.
