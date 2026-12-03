# 02. Arquitectura Web, Módulos del Tablero e Integración con la API del Componente A

**Componente:** Componente B — Plataforma Web y Tablero de Indicadores  
**Responsable:** Sebastián Mateo Correa Defaz (`sebastian.correa@epn.edu.ec`)  
**Actividad del Plan TIC (`F_AA_233A`):** Actividad 2 (Diseño de TIC, 17 h) — Diseño de la arquitectura del sistema (front-end, back-end, base de datos e integración con la API analítica).

---

## 1. Arquitectura de Referencia del Componente B

La plataforma web adopta una arquitectura desacoplada **BFF (*Backend for Frontend*) + SPA Accesible**, separando completamente la gestión institucional (usuarios, roles, reportes, bitácoras) del motor estadístico/ML del **Componente A**:

```mermaid
flowchart TB
    subgraph Users["Usuarios Institucionales EPN"]
        DOC["Docentes (≥8 en pruebas)"]
        INV["Investigadores / Director"]
        ADM["Administrador"]
    end

    subgraph CompB["Componente B — Plataforma Web (Servidores EPN / Docker)"]
        FE["Front-End SPA\nReact + TypeScript + Tailwind CSS\nGráficos Accesibles + Vista Tabular\nWCAG 2.1 AA (axe-core)"]
        BE["Back-End Web (API REST)\nGestión Usuarios/Roles (RBAC + JWT)\nProxy/Caché hacia API Comp. A\nMotor de Reportes (PDF / CSV)"]
        DBB[("Base de Datos Web (PostgreSQL)\nusers, roles, saved_reports,\naudit_logs, dashboard_configs")]
    end

    subgraph CompA["Componente A — API Analítica (Jimmy Arias)"]
        APIA["FastAPI /api/v1/\nOpenAPI 3.x / Swagger\nJSON snake_case (Cero PII)"]
    end

    DOC --> FE
    INV --> FE
    ADM --> FE
    FE -- "HTTPS + JWT" --> BE
    BE --> DBB
    BE -- "HTTP REST /api/v1/\n(Caché TTL + Reintentos)" --> APIA
```

### Ventajas Arquitectónicas de la Frontera Desacoplada
1. **Desarrollo independiente y verificable:** El Componente B puede construirse y probarse desde el inicio contra un servidor *mock* generado automáticamente a partir del esquema **OpenAPI 3.x** del Componente A (`openapi_v1.json`).
2. **Aislamiento de seguridad:** El navegador nunca requiere credenciales directas hacia la API interna del Componente A; el Back-End del Componente B aplica autenticación JWT, RBAC, caché de respuestas agregadas y auditoría de generación de reportes.
3. **Resiliencia ante fallos:** Si la API analítica no responde momentáneamente, el Back-End del Componente B interpreta los errores estándar **RFC 7807** y entrega mensajes claros y accesibles al usuario (o sirve el último snapshot válido en caché con marca de tiempo visible).

---

## 2. Mapeo Exacto: Módulos del Tablero vs. Endpoints del Componente A

Cada uno de los **6 módulos del tablero** (superando el mínimo de 5 exigido en `F_AA_233A`) se alimenta de endpoints específicos del contrato `/api/v1/` acordado con el Componente A:

| Módulo del Tablero | Pregunta Pedagógica que Responde | Endpoint(s) del Componente A | Visualizaciones + Alternativa Accesible |
| :--- | :--- | :--- | :--- |
| **1. Resumen Ejecutivo y Muestra** | ¿Cuántos estudiantes participaron, qué tasa de consentimiento se logró y qué calidad tienen los datos del piloto? | `GET /api/v1/courses`<br>`GET /api/v1/courses/{course_id}/summary` | Tarjetas KPI (N total, % consentimiento, registros cruzados, alertas de calidad) + gráfico de barras por curso + tabla resumen. |
| **2. Impacto en Rendimiento Académico** | ¿Existen diferencias significativas en calificaciones y aprobación entre estudiantes con y sin uso de IA generativa? | `GET /api/v1/analytics/comparative?metric=grade_normalized` | Gráfico de barras/intervalos de error (IC 95 %), caja y bigotes por grupo/modalidad, insignia de $d$ de Cohen y $p$-valor FDR + tabla estadística. |
| **3. Perfil Motivacional (MSLQ e IMI)** | ¿Cómo varían la autoeficacia, el valor de la tarea, la autorregulación, el interés y la presión entre grupos? | `GET /api/v1/analytics/comparative?family=mslq,imi` | Gráfico de barras horizontales comparativas / radar accesible por subescala con bandas IC 95 % + tabla descargable. |
| **4. Uso de IA Generativa y Dependencia** | ¿Qué herramientas usan, con qué frecuencia, en qué tareas y qué nivel de dependencia reportan? | `GET /api/v1/analytics/ai-usage` | Barras apiladas con patrones/etiquetas (no solo color) para herramientas, frecuencia, modalidad (*exploratorio/asistido/automatizado*) y distribución del índice de dependencia. |
| **5. Patrones ML y Factores Explicativos** | ¿Qué perfiles de estudiantes emergen y qué variables explican mejor el rendimiento? | `GET /api/v1/analytics/ml-patterns` | Tarjetas de perfiles de clústeres (PCA + K-Means/GMM con centroides y Silhouette), ranking horizontal de importancia de variables (SHAP/permutación) y métricas de validación ($R^2$, MAE/F1). |
| **6. Confiabilidad y Rigor Metodológico** | ¿Son psicométricamente confiables las escalas aplicadas en la EPN? | `GET /api/v1/instruments`<br>`GET /api/v1/analytics/reliability` | Tabla semántica con $\alpha$ de Cronbach por subescala, $n$ válido e indicador textual + icono de umbral ($\ge 0.70$). |

---

## 3. Módulo de Generación Automática de Reportes

- **Reportes PDF:** Generados en el Back-End a partir de plantillas institucionales EPN incluyendo: portada (curso/período/fecha/versión del pipeline del Componente A), resumen ejecutivo de KPIs, tablas estadísticas comparativas ($d$ de Cohen, IC 95 %, $p$-valor FDR), síntesis de patrones ML, confiabilidad $\alpha$ de Cronbach y nota ética de anonimización LOPDP.
- **Exportación CSV:** Descarga limpia de las tablas agregadas visibles en cada módulo (codificación UTF-8 con BOM para apertura directa en Microsoft Excel sin caracteres rotos).
- **Supresión de celdas pequeñas:** Si el Componente A devuelve `"suppressed": true` ($n < 5$), la interfaz y el PDF muestran explícitamente *"Dato suprimido por privacidad ($n < 5$)"* en lugar de un cero o error.

---

## 4. Modelo de Datos Propio del Componente B

El Componente B mantiene únicamente entidades administrativas y de presentación (sin duplicar respuestas individuales de encuestas):
- `users` (`id`, `email`, `full_name`, `password_hash`, `role`, `is_active`, `created_at`)
- `generated_reports` (`id`, `user_id`, `course_scope`, `format`, `analytics_run_id`, `filters_json`, `file_path`, `created_at`)
- `dashboard_annotations` (`id`, `user_id`, `module_key`, `course_scope`, `note_text`, `updated_at`) — notas interpretativas para docentes e investigadores.
- `audit_logs` (`id`, `user_id`, `action`, `resource`, `ip_hash`, `created_at`)

---

## 5. Estrategia de Despliegue Institucional (Servidores EPN)

- Contenedores **Docker / Docker Compose** (`frontend` servido vía Nginx con cabeceras de seguridad CSP/HSTS, `backend-web`, `postgres-web`, conectados por red privada interna a `api-componente-a`).
- Configuración externalizada mediante variables de entorno (`COMPONENT_A_API_URL`, `JWT_SECRET`, `DATABASE_URL`, `ALLOWED_ORIGINS`), con guía reproducible en el manual de administrador (Actividad 10 de `F_AA_233A`).
