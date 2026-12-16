# Croquis de Arquitectura y Contrato API REST — Componente A

**Proyecto TIC:** Plataforma de Analítica de Aprendizaje para Evaluar el Impacto de la IA Generativa en el Rendimiento Académico y la Motivación Estudiantil (EPN 2026-B)  
**Responsable Componente A:** Jimmy Damian Arias Morales (`jimmy.arias@epn.edu.ec`)  
**Contraparte Componente B:** Sebastián Mateo Correa Defaz (`sebastian.correa@epn.edu.ec`)  
**Director:** Dr. Enrique Andrés Larco Ampudia, PhD.

---

## 1. Croquis de Flujo de Datos (De Microsoft Forms/Moodle al Tablero del Componente B)

```mermaid
flowchart LR
    subgraph Recoleccion["1. Recolección Institucional EPN"]
        MF["Microsoft Forms (@epn.edu.ec)\n45 preguntas: Consentimiento +\nUso IA + MSLQ (21) + IMI (13)"]
        MD["Actas / Moodle Docente\nCalificaciones + Asistencia\n(.csv / .xlsx)"]
    end

    subgraph CompA["2. Componente A — Motor Analítico y API (Jimmy Arias)"]
        A1["anonimizacion_calidad/\nDoble barrera consentimiento\nSHA-256 + salt (Cero PII)\n6 flags de calidad"]
        A2["pipeline_etl/\nInversión ítems (8 - x)\n11 subescalas MSLQ/IMI/IA\nCruce 1:1 por student_hash"]
        A3["motor_analitico/\nWelch / Mann-Whitney + FDR\nd de Cohen + IC 95% bootstrap\nAlfa Cronbach + PCA/K-Means + RF"]
        A4["api_rest/ (FastAPI)\n/api/v1/* + Swagger (/docs)\nErrores RFC 7807\nSupresión celdas n < 5"]
    end

    subgraph CompB["3. Componente B — Tablero WCAG 2.1 (Sebastián Correa)"]
        B1["Croquis Interactivo / React\n6 Módulos Visuales + Tablas\nFiltros por Curso y Sensibilidad\nExportación PDF / CSV"]
    end

    MF --> A1
    MD --> A1
    A1 --> A2
    A2 --> A3
    A3 --> A4
    A4 -- "JSON snake_case (Cero PII)" --> B1
```

---

## 2. Mapa de Endpoints API REST `/api/v1/` (Frontera de Integración)

| Módulo en el Tablero (Componente B) | Endpoint Componente A | Qué entrega (Cero PII) |
| :--- | :--- | :--- |
| **Estado / Conexión** | `GET /api/v1/health` | Estado del servicio, `dataset_hash`, versión del pipeline y `privacy_mode`. |
| **Metadatos del Instrumento** | `GET /api/v1/instruments` | Esquema declarativo de los 45 ítems (MSLQ, IMI, Uso IA) e ítems invertidos `(R)`. |
| **Filtro Global de Cursos** | `GET /api/v1/courses` | Cursos piloto activos (`ISWD543-IA`, `ISWD613-WEB`) y tamaño muestral `n`. |
| **Módulo 1: Resumen General** | `GET /api/v1/courses/{course_id}/summary` | KPIs (muestra, tasa de cruce, adopción de IA, promedio, aprobación) y reporte de calidad/ética. |
| **Módulos 2 y 3: Rendimiento y Motivación** | `GET /api/v1/analytics/comparative` | Comparación `con_ia` vs. `sin_ia` y `asistido` vs. `automatizado`: prueba automática (Welch / Mann-Whitney), $p$-valor FDR, **$d$ de Cohen e IC 95 % bootstrap**. |
| **Módulo 4: Patrones de Uso de IA** | `GET /api/v1/analytics/ai-usage` | Frecuencia, herramientas, tareas académicas, acceso gratuito/pago, modalidad didáctica y dependencia. |
| **Módulo 5: Perfiles ML y Predicción** | `GET /api/v1/analytics/ml-patterns` | Clústeres `PCA + K-Means` (Silhouette y arquetipos) + `Random Forest` / `Ridge` (5-Fold CV: $R^2$, MAE, RMSE e importancia de variables). |
| **Módulo 6: Confiabilidad Psicométrica** | `GET /api/v1/analytics/reliability` | Coeficiente $\alpha$ de Cronbach por cada subescala MSLQ, IMI y Dependencia IA. |
| **Ingesta Microsoft Forms** | `POST /api/v1/imports/forms` | Sube `.csv`/`.xlsx`, aplica doble barrera ética, seudonimiza y retorna reporte de calidad sin PII. |
| **Ingesta Calificaciones Moodle** | `POST /api/v1/imports/academic-records` | Sube `.csv`/`.xlsx` de notas, seudonimiza y cruza contra encuestas por `student_hash`. |

---

## 3. Cómo ejecutar la demostración en vivo (Avance)

```powershell
# 1. Activar entorno virtual (desde TIC-Analitica-Aprendizaje-IA)
.\.venv\Scripts\Activate.ps1

# 2. Iniciar la API REST con datos piloto sintéticos precargados (128 estudiantes ficticios)
uvicorn api_rest.main:app --reload --port 8000
```

- **Documentación interactiva Swagger UI:** `http://localhost:8000/docs`
- **Contrato OpenAPI descargable:** `http://localhost:8000/openapi.json` (también versionado en [`api_rest/openapi_v1.json`](../api_rest/openapi_v1.json)).
- **Integración en vivo con el croquis del Componente B:** Al abrir `prototipo_croquis_tablero.html` con la API encendida, el tablero consume automáticamente los datos reales de `http://localhost:8000/api/v1/`.
