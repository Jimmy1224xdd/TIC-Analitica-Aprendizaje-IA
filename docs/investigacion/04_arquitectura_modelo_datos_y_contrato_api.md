# 04. Arquitectura Técnica, Modelo de Datos y Contrato API REST (Frontera Componente A → Componente B)

**Componente:** Componente A — Instrumentación y Motor de Analítica de Aprendizaje  
**Responsable Componente A:** Jimmy Damian Arias Morales (`jimmy.arias@epn.edu.ec`)  
**Contraparte Componente B:** Sebastián Mateo Correa Defaz (`sebastian.correa@epn.edu.ec`)  
**Actividad del Plan TIC:** Semanas 2 y 3 (Diseño de TIC) — Diseño del modelo de datos, arquitectura del componente, selección tecnológica y frontera de integración REST.

---

## 1. Arquitectura Modular del Componente A

Alineada a los 5 módulos definidos en `COMPONENTE_A.md` y a las convenciones probadas en los antecedentes de la FIS-EPN (`03. Cruz/Pazmiño`, `04. Ruiz`, `2026A Data Hub EPN`), la arquitectura separa estrictamente la ingesta ética, el procesamiento reproducible, el motor estadístico/ML y la exposición REST:

```mermaid
flowchart LR
    subgraph Recoleccion["1. Recolección Institucional EPN"]
        MF["Microsoft Forms EPN\n(Consentimiento + Uso IA + MSLQ + IMI)\nExport .xlsx / .csv"]
        MD["Moodle / Actas Docentes\n(Calificaciones y Asistencia)\nExport .xlsx / .csv"]
    end

    subgraph CompA["2. Componente A (Python 3.11+ / FastAPI / Docker)"]
        PSE["anonimizacion_calidad/\nSHA-256 + Salt (sin PII)\nControl de Calidad"]
        ETL["pipeline_etl/\npandas + openpyxl\nScoring MSLQ/IMI (8 - x)"]
        DB[("PostgreSQL\nSQLAlchemy 2.0 + Alembic\n(Cero PII)")]
        ENG["motor_analitico/\nSciPy / statsmodels\n(d de Cohen, IC 95% bootstrap)\nscikit-learn + SHAP"]
        API["api_rest/\nFastAPI /api/v1/\nOpenAPI 3.x / Swagger\nErrores RFC 7807"]
    end

    subgraph CompB["3. Componente B (Sebastián Correa)"]
        DASH["Plataforma Web + Tablero\n(5+ módulos, Reportes, WCAG 2.1)"]
    end

    MF --> PSE
    MD --> PSE
    PSE --> ETL
    ETL --> DB
    DB --> ENG
    ENG --> DB
    DB --> API
    ENG --> API
    API -- "JSON (snake_case, sin PII)" --> DASH
```

### Justificación del Stack Tecnológico (Basada en Antecedentes EPN)

| Capa | Tecnología | Justificación Técnica y Precedente EPN |
| :--- | :--- | :--- |
| **Lenguaje** | Python 3.11+ | Requerido por `F_AA_234A` y estándar transversal de la línea de investigación (Pazmiño, 2026; Ruiz, 2026; Escobar, 2026). |
| **Recolección** | Microsoft Forms (EPN) | Autenticación `@epn.edu.ec` nativa, cero sobrecarga de mantenimiento web para encuestas, validado en Ruiz (2026). |
| **Ingesta y ETL** | `pandas`, `numpy`, `openpyxl` | Lectura determinista de `.xlsx`/`.csv`, limpieza reproducible y aserciones de integridad en cruces (Escobar, 2026). |
| **Estadística y ML** | `SciPy`, `statsmodels`, `scikit-learn`, `shap` | Pruebas paramétricas/no paramétricas, $\alpha$ de Cronbach, IC 95 % por bootstrap, Ridge/RF/GB, PCA+K-Means/GMM y explicabilidad SHAP. |
| **Persistencia** | PostgreSQL + SQLAlchemy 2.0 + Alembic | Integridad relacional, migraciones versionadas, SQLite en memoria solo para pruebas unitarias `pytest`. |
| **API REST** | FastAPI + Pydantic v2 + Uvicorn | OpenAPI/Swagger automático (`/docs`), validación tipada y alto rendimiento (Pazmiño, 2026; Escobar, 2026). |
| **Empaquetado y QA** | Docker / Docker Compose, `pytest`, `ruff`, `mypy` | Reproducibilidad total en despliegue local/institucional y cobertura de pruebas objetivo $\ge 80\,\%$. |

---

## 2. Modelo de Datos Relacional (Cero PII)

Ninguna tabla almacena nombres, correos electrónicos ni números de cédula. La clave de cruce entre encuestas y calificaciones es exclusivamente `student_hash` (`CHAR(64)`).

```mermaid
erDiagram
    COURSES ||--o{ CONSENT_RECORDS : "registra"
    COURSES ||--o{ SURVEY_SUBMISSIONS : "recibe"
    COURSES ||--o{ ACADEMIC_RECORDS : "contiene"
    INSTRUMENTS ||--o{ SURVEY_SUBMISSIONS : "estructura"
    SURVEY_SUBMISSIONS ||--o{ SURVEY_ANSWERS : "detalla"
    SURVEY_SUBMISSIONS ||--o{ SUBSCALE_SCORES : "resume"
    ANALYTICS_RUNS ||--o{ ANALYTICS_RESULTS : "genera"

    COURSES {
        uuid id PK
        varchar code UK
        varchar name
        varchar term
        boolean is_active
        timestamptz created_at
    }

    INSTRUMENTS {
        uuid id PK
        varchar slug UK
        varchar name
        varchar version
        jsonb schema_json
        boolean is_active
        timestamptz created_at
    }

    CONSENT_RECORDS {
        uuid id PK
        char64 student_hash
        uuid course_id FK
        varchar consent_version
        boolean accepted
        timestamptz recorded_at
    }

    SURVEY_SUBMISSIONS {
        uuid id PK
        char64 student_hash
        uuid course_id FK
        uuid instrument_id FK
        varchar ai_user_group
        int ai_usage_level
        varchar ai_pedagogical_mode
        varchar ai_access_tier
        jsonb ai_tools_used
        jsonb ai_task_types
        int duration_seconds
        boolean is_flagged_quality
        jsonb quality_flags
        timestamptz submitted_at
    }

    SURVEY_ANSWERS {
        uuid id PK
        uuid submission_id FK
        varchar item_code
        int raw_value
        int scored_value
    }

    SUBSCALE_SCORES {
        uuid id PK
        uuid submission_id FK
        varchar instrument_family
        varchar subscale_code
        float mean_score
        int answered_items
        int expected_items
    }

    ACADEMIC_RECORDS {
        uuid id PK
        char64 student_hash
        uuid course_id FK
        varchar assessment_name
        float raw_score
        float max_score
        float grade_normalized
        boolean approval_status
        float attendance_rate
        timestamptz imported_at
    }

    ANALYTICS_RUNS {
        uuid id PK
        varchar pipeline_version
        varchar dataset_hash
        int sample_size_n
        jsonb parameters_json
        timestamptz executed_at
    }

    ANALYTICS_RESULTS {
        uuid id PK
        uuid run_id FK
        varchar result_type
        varchar scope_key
        jsonb payload_json
    }
```

### Restricciones de Integridad Clave
- `CONSENT_RECORDS`: índice único `(student_hash, course_id, consent_version)`.
- `SURVEY_SUBMISSIONS`: índice único `(student_hash, course_id, instrument_id)` para impedir respuestas duplicadas del mismo estudiante en un mismo curso e instrumento.
- `ACADEMIC_RECORDS`: índice único `(student_hash, course_id, assessment_name)` para permitir reimportaciones idempotentes sin duplicar notas.

---

## 3. Contrato API REST `/api/v1/` (Frontera con Componente B)

Diseñado para cubrir directamente los **5+ módulos del tablero interactivo** y la **generación de reportes** descritos en `COMPONENTE_B.md` (Sebastián Correa):

### Convenciones Globales
- **Prefijo versionado:** `/api/v1/`
- **Nomenclatura JSON:** `snake_case` estricto y fechas ISO 8601 en UTC (`2026-12-02T23:00:00Z`).
- **Errores estándar:** RFC 7807 (`application/problem+json` con `type`, `title`, `status`, `detail`, `instance`).
- **Privacidad:** Ningún endpoint retorna `student_hash` ni datos individuales identificables en rutas analíticas; subgrupos con $n < 5$ se suprimen (`"suppressed": true`).
- **Documentación interactiva:** Swagger UI en `/docs` y esquema descargable en `/openapi.json`.

### Catálogo de Endpoints

| Método | Ruta | Módulo del Tablero (Componente B) | Descripción |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/v1/health` | Monitoreo / Integración | Verifica estado de la API, BD PostgreSQL y versión del pipeline. |
| `GET` | `/api/v1/instruments` | Validez / Metadatos | Lista instrumentos declarativos activos (MSLQ, IMI, Uso de IA), subescalas y versiones. |
| `POST` | `/api/v1/imports/forms` | Administración / Ingesta (Comp. A) | Recibe `.xlsx`/`.csv` de Microsoft Forms, valida consentimiento, seudonimiza con SHA-256 + salt, puntúa subescalas y devuelve reporte de calidad sin PII. |
| `POST` | `/api/v1/imports/academic-records` | Administración / Ingesta (Comp. A) | Recibe `.xlsx`/`.csv` de calificaciones (Moodle/docente), seudonimiza y cruza contra encuestas. |
| `GET` | `/api/v1/courses` | Filtros Globales del Tablero | Lista los cursos piloto activos con tamaño muestral agregado (`n`). |
| `GET` | `/api/v1/courses/{course_id}/summary` | **Módulo 1: Resumen General** | KPIs de participación, tasa de consentimiento, registros cruzados encuesta-notas, calidad de datos y promedios generales. |
| `GET` | `/api/v1/analytics/comparative` | **Módulo 2 y 3: Impacto en Rendimiento y Motivación** | Comparación estadística entre grupos (`con_ia` vs. `sin_ia` o por `ai_pedagogical_mode`): medias, medianas, desviaciones, prueba usada (Welch / Mann-Whitney), $p$-valor, $p$-valor FDR, tamaño de efecto ($d$ de Cohen / $r$) e **IC 95 %**. |
| `GET` | `/api/v1/analytics/ai-usage` | **Módulo 4: Patrones de Uso de IA Generativa** | Distribuciones agregadas por frecuencia, herramientas usadas, tipos de tarea, modalidad didáctica, acceso gratuito/pago e índice de dependencia. |
| `GET` | `/api/v1/analytics/ml-patterns` | **Módulo 5: Modelos ML y Perfiles Estudiantiles** | Clústeres (PCA + K-Means/GMM con centroides, tamaños y Silhouette), métricas de validación cruzada de modelos predictivos ($R^2$, MAE, RMSE / F1) e importancia de variables (permutación / SHAP). |
| `GET` | `/api/v1/analytics/reliability` | **Módulo 6 / Reportes: Confiabilidad Psicométrica** | Coeficientes $\alpha$ de Cronbach por subescala (MSLQ, IMI, Dependencia IA), $n$ válido e interpretación de consistencia interna. |

### Ejemplo de Payload Clave (`GET /api/v1/analytics/comparative?course_id=all`)

```json
{
  "run_id": "2026-12-02-v1",
  "pipeline_version": "1.0.0",
  "generated_at": "2026-12-02T23:00:00Z",
  "sample_size_n": 134,
  "grouping_variable": "ai_user_group",
  "comparisons": [
    {
      "metric": "grade_normalized",
      "label": "Rendimiento Académico (0–10)",
      "group_a": { "name": "con_ia", "n": 86, "mean": 8.12, "sd": 0.94, "median": 8.20 },
      "group_b": { "name": "sin_ia", "n": 48, "mean": 7.54, "sd": 1.08, "median": 7.60 },
      "normality_p_values": { "con_ia": 0.142, "sin_ia": 0.218 },
      "test_used": "welch_t_test",
      "statistic": 3.12,
      "p_value": 0.0024,
      "p_value_fdr": 0.0096,
      "effect_size_type": "cohens_d",
      "effect_size": 0.58,
      "ci_95": [0.22, 0.94],
      "effect_interpretation": "medium"
    }
  ]
}
```

---

## 4. Gobernanza Colaborativa Git (Azure DevOps ↔ GitHub)

Para asegurar que el trabajo del Componente A (Jimmy Arias) y el Componente B (Sebastián Correa) se mantenga sincronizado en **ambos repositorios**:

- **Repositorios espejo configurados en `origin`:**
  - Azure DevOps: `https://dev.azure.com/JimmyArias/TIC-Analitica-Aprendizaje-IA/_git/TIC-Analitica-Aprendizaje-IA`
  - GitHub: `https://github.com/Jimmy1224xdd/TIC-Analitica-Aprendizaje-IA.git`
- **Estrategia de ramas:**
  - `main`: documentación general del proyecto y acuerdos transversales.
  - `componente-a`: código y entregables consolidados del Componente A.
  - `investigacion/componente-a`: rama dedicada de investigación, diseño metodológico, protocolo ético y contrato API del Componente A (lista para revisión y fusión hacia `componente-a`).
  - `componente-b`: código y entregables consolidados del Componente B (Sebastián Correa).
  - `investigacion/componente-b`: rama dedicada de documentación de investigación, arquitectura web, accesibilidad WCAG 2.1 y guía de consumo de la API para el Componente B.
- **Regla de seguridad:** Nunca versionar archivos `.xlsx`/`.csv` con respuestas reales de estudiantes ni archivos `.env` con el `PSEUDONYMIZATION_SALT`.
