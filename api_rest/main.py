"""Aplicación FastAPI del Componente A — Contrato REST /api/v1/.

Expone indicadores agregados sin PII para el consumo directo del Componente B
(Plataforma Web y Tablero de Indicadores — Sebastián Correa).
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

import pandas as pd
from fastapi import FastAPI, File, Query, Request, UploadFile
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from anonimizacion_calidad.pseudonymizer import Pseudonymizer
from api_rest.config import settings
from api_rest.schemas import (
    HealthResponse,
    ImportAcademicResponse,
    ImportFormsResponse,
    ProblemDetail,
)
from instrumentos import load_instrument_schema
from instrumentos.generar_datos_piloto_sinteticos import (
    FORMS_CSV_PATH,
    MOODLE_CSV_PATH,
    write_synthetic_pilot_files,
)
from motor_analitico import (
    compute_ai_usage_analysis,
    compute_comparative_analysis,
    compute_course_summary,
    compute_ml_patterns,
    compute_reliability_analysis,
    get_courses_catalog,
)
from pipeline_etl.processor import ETLDataset, ETLPipeline, read_tabular_bytes, read_tabular_path


class AnalyticsStore:
    """Almacén en memoria del dataset ETL activo (reemplazable por PostgreSQL en producción)."""

    def __init__(self) -> None:
        self.pseudonymizer = Pseudonymizer(
            salt=settings.pseudonymization_salt,
            institutional_domain=settings.institutional_email_domain,
        )
        self.pipeline = ETLPipeline(
            pseudonymizer=self.pseudonymizer,
            speeding_threshold_seconds=settings.speeding_threshold_seconds,
        )
        self._raw_forms_df: pd.DataFrame | None = None
        self._raw_academic_df: pd.DataFrame | None = None
        self.dataset: ETLDataset | None = None

    def load_synthetic_demo(self) -> ETLDataset:
        if not FORMS_CSV_PATH.exists() or not MOODLE_CSV_PATH.exists():
            write_synthetic_pilot_files()
        self._raw_forms_df = read_tabular_path(FORMS_CSV_PATH)
        self._raw_academic_df = read_tabular_path(MOODLE_CSV_PATH)
        self.dataset = self.pipeline.build_dataset(
            self._raw_forms_df,
            self._raw_academic_df,
            is_synthetic_demo=True,
        )
        return self.dataset

    def ingest_forms(self, raw_forms_df: pd.DataFrame) -> ETLDataset:
        self._raw_forms_df = raw_forms_df
        self.dataset = self.pipeline.build_dataset(
            self._raw_forms_df,
            self._raw_academic_df,
            is_synthetic_demo=False,
        )
        return self.dataset

    def ingest_academic(self, raw_academic_df: pd.DataFrame) -> ETLDataset:
        self._raw_academic_df = raw_academic_df
        if self._raw_forms_df is None:
            raise ValueError(
                "Debe importar primero las encuestas de Microsoft Forms (/api/v1/imports/forms) "
                "antes de cruzar calificaciones."
            )
        self.dataset = self.pipeline.build_dataset(
            self._raw_forms_df,
            self._raw_academic_df,
            is_synthetic_demo=False,
        )
        return self.dataset

    def require_dataset(self) -> ETLDataset:
        if self.dataset is None:
            self.load_synthetic_demo()
        assert self.dataset is not None
        return self.dataset


store = AnalyticsStore()
if settings.auto_load_synthetic_pilot:
    store.load_synthetic_demo()


def _problem_response(
    request: Request,
    *,
    status_code: int,
    title: str,
    detail: str,
    error_slug: str,
) -> JSONResponse:
    problem = ProblemDetail(
        type=f"https://epn.edu.ec/tic/errors/{error_slug}",
        title=title,
        status=status_code,
        detail=detail,
        instance=str(request.url.path),
    )
    return JSONResponse(
        status_code=status_code,
        content=problem.model_dump(),
        media_type="application/problem+json",
    )


app = FastAPI(
    title="API REST — Motor de Analítica de Aprendizaje e IA Generativa (EPN 2026-B)",
    version="1.0.0",
    description=(
        "**Componente A** del Trabajo de Integración Curricular (FIS — EPN).\n\n"
        "- **Responsable:** Jimmy Damian Arias Morales (`jimmy.arias@epn.edu.ec`)\n"
        "- **Consumidor:** Componente B — Plataforma Web y Tablero WCAG 2.1 (Sebastián Correa)\n"
        "- **Privacidad (LOPDP):** Cero PII en almacenamiento y respuestas; seudonimización irreversible "
        "`SHA-256 + salt` y supresión automática de subgrupos con $n < 5$.\n"
        "- **Errores:** Formato estándar RFC 7807 (`application/problem+json`)."
    ),
    contact={
        "name": "Jimmy Damian Arias Morales — EPN",
        "email": "jimmy.arias@epn.edu.ec",
    },
    responses={
        400: {"model": ProblemDetail, "description": "Solicitud inválida (RFC 7807)"},
        404: {"model": ProblemDetail, "description": "Recurso no encontrado (RFC 7807)"},
        422: {"model": ProblemDetail, "description": "Error de validación (RFC 7807)"},
    },
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(KeyError)
async def handle_key_error(request: Request, exc: KeyError) -> JSONResponse:
    detail = exc.args[0] if exc.args else str(exc)
    return _problem_response(
        request,
        status_code=404,
        title="Recurso no encontrado",
        detail=str(detail),
        error_slug="resource-not-found",
    )


@app.exception_handler(ValueError)
async def handle_value_error(request: Request, exc: ValueError) -> JSONResponse:
    return _problem_response(
        request,
        status_code=400,
        title="Parámetro o archivo inválido",
        detail=str(exc),
        error_slug="invalid-input",
    )


@app.exception_handler(RequestValidationError)
async def handle_validation_error(request: Request, exc: RequestValidationError) -> JSONResponse:
    return _problem_response(
        request,
        status_code=422,
        title="Error de validación de solicitud",
        detail=str(exc.errors()),
        error_slug="validation-error",
    )


@app.get(
    "/api/v1/health",
    response_model=HealthResponse,
    tags=["Sistema y Metadatos"],
    summary="Estado de salud de la API y del dataset analítico",
)
def get_health() -> HealthResponse:
    ds = store.require_dataset()
    return HealthResponse(
        status="ok",
        service="tic-analitica-componente-a",
        api_version="1.0.0",
        pipeline_version=ds.pipeline_version,
        dataset_loaded=not ds.merged_df.empty,
        is_synthetic_demo=ds.is_synthetic_demo,
        sample_size_n=int(len(ds.merged_df)),
        dataset_hash=ds.dataset_hash,
        privacy_mode="zero_pii_sha256_salted",
        timestamp_utc=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    )


@app.get(
    "/api/v1/instruments",
    tags=["Sistema y Metadatos"],
    summary="Esquema declarativo de instrumentos (MSLQ, IMI, Uso de IA)",
)
def get_instruments() -> dict[str, Any]:
    return load_instrument_schema()


@app.get(
    "/api/v1/courses",
    tags=["Cursos Piloto"],
    summary="Catálogo de cursos piloto activos y tamaño muestral agregado",
)
def list_courses() -> dict[str, Any]:
    ds = store.require_dataset()
    return get_courses_catalog(ds)


@app.get(
    "/api/v1/courses/{course_id}/summary",
    tags=["Tablero — Módulo 1: Resumen General"],
    summary="KPIs ejecutivos, consentimiento, cruce académico y calidad de datos",
)
def get_course_summary(course_id: str) -> dict[str, Any]:
    ds = store.require_dataset()
    return compute_course_summary(ds, course_id=course_id)


@app.get(
    "/api/v1/analytics/comparative",
    tags=["Tablero — Módulos 2 y 3: Rendimiento y Motivación"],
    summary="Comparación estadística (Welch / Mann-Whitney, d de Cohen, IC 95 %, FDR)",
)
def get_comparative_analytics(
    course_id: str = Query(default="all", description="Código del curso piloto o 'all'."),
    group_by: str = Query(
        default="ai_user_group",
        description="Variable de agrupación: 'ai_user_group' (con_ia vs sin_ia) o 'ai_pedagogical_mode' (asistido vs automatizado).",
    ),
    exclude_flagged: bool = Query(
        default=False,
        description="Si es true, excluye registros marcados con flags de calidad (análisis de sensibilidad).",
    ),
) -> dict[str, Any]:
    ds = store.require_dataset()
    return compute_comparative_analysis(
        ds,
        course_id=course_id,
        group_by=group_by,
        exclude_flagged=exclude_flagged,
        min_cell_size=settings.min_cell_size,
    )


@app.get(
    "/api/v1/analytics/ai-usage",
    tags=["Tablero — Módulo 4: Patrones de Uso de IA"],
    summary="Distribuciones agregadas de frecuencia, herramientas, tareas, modalidad y dependencia",
)
def get_ai_usage_analytics(
    course_id: str = Query(default="all", description="Código del curso piloto o 'all'."),
) -> dict[str, Any]:
    ds = store.require_dataset()
    return compute_ai_usage_analysis(ds, course_id=course_id, min_cell_size=settings.min_cell_size)


@app.get(
    "/api/v1/analytics/ml-patterns",
    tags=["Tablero — Módulo 5: Modelos ML y Perfiles"],
    summary="Clústeres PCA + K-Means (Silhouette) y modelos predictivos validados (Random Forest / Ridge)",
)
def get_ml_patterns(
    course_id: str = Query(default="all", description="Código del curso piloto o 'all'."),
) -> dict[str, Any]:
    ds = store.require_dataset()
    return compute_ml_patterns(ds, course_id=course_id, min_cell_size=settings.min_cell_size)


@app.get(
    "/api/v1/analytics/reliability",
    tags=["Tablero — Módulo 6: Confiabilidad Psicométrica"],
    summary="Coeficientes alfa de Cronbach por subescala (MSLQ, IMI, Dependencia IA)",
)
def get_reliability_analytics(
    course_id: str = Query(default="all", description="Código del curso piloto o 'all'."),
) -> dict[str, Any]:
    ds = store.require_dataset()
    return compute_reliability_analysis(ds, course_id=course_id)


@app.post(
    "/api/v1/imports/forms",
    response_model=ImportFormsResponse,
    tags=["Ingesta Ética (Componente A)"],
    summary="Importar exportación .csv/.xlsx de Microsoft Forms con seudonimización SHA-256",
)
async def import_microsoft_forms(
    file: UploadFile = File(..., description="Archivo .csv o .xlsx exportado desde Microsoft Forms EPN"),
) -> ImportFormsResponse:
    content = await file.read()
    raw_df = read_tabular_bytes(content, file.filename or "forms.csv")
    ds = store.ingest_forms(raw_df)
    return ImportFormsResponse(
        status="imported",
        filename=file.filename or "forms.csv",
        dataset_hash=ds.dataset_hash,
        processed_at=ds.processed_at,
        quality_report=ds.survey_quality.to_dict(),
        courses_detected=list(ds.courses_meta.keys()),
        privacy_notice="Correos institucionales transformados mediante SHA-256 + salt y eliminados de memoria analítica (cero PII).",
    )


@app.post(
    "/api/v1/imports/academic-records",
    response_model=ImportAcademicResponse,
    tags=["Ingesta Ética (Componente A)"],
    summary="Importar calificaciones .csv/.xlsx de Moodle/docente y cruzar por student_hash",
)
async def import_academic_records(
    file: UploadFile = File(..., description="Archivo .csv o .xlsx de calificaciones del curso piloto"),
) -> ImportAcademicResponse:
    content = await file.read()
    raw_df = read_tabular_bytes(content, file.filename or "notas.csv")
    ds = store.ingest_academic(raw_df)
    return ImportAcademicResponse(
        status="imported",
        filename=file.filename or "notas.csv",
        dataset_hash=ds.dataset_hash,
        processed_at=ds.processed_at,
        academic_import_report=ds.academic_summary.to_dict(),
        privacy_notice="Cruce encuesta-calificaciones ejecutado exclusivamente sobre student_hash (cero PII).",
    )


@app.post(
    "/api/v1/demo/reset",
    tags=["Sistema y Metadatos"],
    summary="Recargar dataset piloto sintético de demostración (128 estudiantes ficticios)",
)
def reset_synthetic_demo() -> dict[str, Any]:
    ds = store.load_synthetic_demo()
    return {
        "status": "reset_ok",
        "is_synthetic_demo": True,
        "sample_size_n": int(len(ds.merged_df)),
        "dataset_hash": ds.dataset_hash,
    }
