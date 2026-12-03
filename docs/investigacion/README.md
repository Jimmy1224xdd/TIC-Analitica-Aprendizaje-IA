# Investigación y Diseño Metodológico — Componente B

Documentación fundamentada correspondiente a la **Fase de Diseño de TIC (48 h)** del **Componente B: Plataforma Web y Tablero de Indicadores** (*Sebastián Mateo Correa Defaz — EPN 2026-B*), alineada al formulario aprobado `F_AA_233A` y al contrato API REST del **Componente A** (*Jimmy Damian Arias Morales*).

## Índice de Documentos

1. [01. Revisión de Buenas Prácticas en Tableros de Learning Analytics y Levantamiento de Requerimientos](./01_revision_tableros_la_y_buenas_practicas.md)  
   Síntesis de revisiones sistemáticas sobre *Learning Analytics Dashboards* (Bodily & Verbert, 2017; Sedrakyan et al., 2018; Matcha et al., 2019 — modelo MULAS), requerimientos de docentes e investigadores de la EPN, lecciones de antecedentes web de la FIS-EPN y referencias IEEE.
2. [02. Arquitectura Web, Módulos del Tablero e Integración con la API del Componente A](./02_arquitectura_web_y_consumo_api_componente_a.md)  
   Arquitectura Front-End / Back-End / Base de Datos, especificación de los 5+ módulos de visualización interactiva, módulo de generación automática de reportes (PDF/CSV), mapa exacto de consumo de los endpoints `/api/v1/` del Componente A y despliegue en servidores EPN.
3. [03. Prototipado Accesible (Figma), Conformidad WCAG 2.1 AA (`axe-core`) y Protocolo de Usabilidad Docente (SUS)](./03_accesibilidad_wcag21_prototipado_y_usabilidad.md)  
   Criterios **WCAG 2.1 AA** aplicados a gráficos de analítica, estrategia de verificación automatizada con **`axe-core`** y manual, lineamientos de wireframes en **Figma** y protocolo de evaluación de usabilidad con **mínimo 8 docentes** (escenarios, Heurísticas de Nielsen y escala **SUS**).
