# Investigación y Diseño Metodológico — Componente A

Documentación fundamentada correspondiente a la **Fase de Diseño de TIC (48 h)** del **Componente A: Instrumentación y Motor de Analítica de Aprendizaje** (*Jimmy Damian Arias Morales — EPN 2026-B*).

## Índice de Documentos

1. [01. Revisión Bibliográfica y Análisis de Antecedentes Institucionales](./01_revision_bibliografica_y_antecedentes.md)  
   *Learning Analytics* (Siemens & Long), síntesis crítica de los 5 antecedentes EPN (`Yerovi 2025`, `Collaguazo/Piuri/Rengifo`, `Cruz/Pazmiño 2026`, `Córdova/Pillaga/Sánchez/Ruiz 2026` y `Data Hub EPN 2026`), meta-análisis recientes (2023–2025), fundamentación psicométrica de **MSLQ** e **IMI**, marco legal **LOPDP Ecuador** y referencias en formato IEEE.
2. [02. Plan de Análisis: Operacionalización de Variables, Hipótesis y Métodos Estadísticos / ML](./02_plan_analisis_variables_e_hipotesis.md)  
   Enfoque híbrido **Scrum + CRISP-DM**, potencia estadística ($N \ge 120$), matriz completa de operacionalización, hipótesis ($H_1\text{–}H_4$), pruebas paramétricas/no paramétricas ($d$ de Cohen, bootstrap IC 95 %, FDR), modelos supervisados/no supervisados (`scikit-learn`) y explicabilidad (SHAP).
3. [03. Protocolo Ético, Consentimiento Informado y Diseño de Encuesta en Microsoft Forms (EPN)](./03_protocolo_etico_y_diseno_microsoft_forms.md)  
   Cumplimiento LOPDP, seudonimización `SHA-256 + salt`, texto formal de consentimiento informado, cuestionario exacto de 45 preguntas listo para crear en **Microsoft Forms institucional** (uso de IA, MSLQ e IMI con ítems invertidos) y reglas automáticas de control de calidad.
4. [04. Arquitectura Técnica, Modelo de Datos y Contrato API REST (Componente A → Componente B)](./04_arquitectura_modelo_datos_y_contrato_api.md)  
   Arquitectura modular alineada a `COMPONENTE_A.md`, diagrama ER sin PII, catálogo de endpoints `/api/v1/` (`snake_case`, RFC 7807, OpenAPI/Swagger) para el tablero del Componente B (Sebastián Correa) y estrategia de ramas espejo Azure DevOps ↔ GitHub.
