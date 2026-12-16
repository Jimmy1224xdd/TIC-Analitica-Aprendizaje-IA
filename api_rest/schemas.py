"""Esquemas Pydantic v2 para documentación OpenAPI/Swagger y RFC 7807."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class ProblemDetail(BaseModel):
    """Respuesta de error estandarizada según RFC 7807."""

    type: str = Field(..., examples=["https://epn.edu.ec/tic/errors/resource-not-found"])
    title: str = Field(..., examples=["Recurso no encontrado"])
    status: int = Field(..., examples=[404])
    detail: str = Field(..., examples=["Curso 'ISWD999' no encontrado en el dataset activo."])
    instance: str = Field(..., examples=["/api/v1/courses/ISWD999/summary"])


class HealthResponse(BaseModel):
    status: str = Field(..., examples=["ok"])
    service: str = Field(..., examples=["tic-analitica-componente-a"])
    api_version: str = Field(..., examples=["1.0.0"])
    pipeline_version: str = Field(..., examples=["1.0.0"])
    dataset_loaded: bool
    is_synthetic_demo: bool
    sample_size_n: int
    dataset_hash: str
    privacy_mode: str = Field(..., examples=["zero_pii_sha256_salted"])
    timestamp_utc: str


class ImportFormsResponse(BaseModel):
    status: str
    filename: str
    dataset_hash: str
    processed_at: str
    quality_report: dict[str, Any]
    courses_detected: list[str]
    privacy_notice: str


class ImportAcademicResponse(BaseModel):
    status: str
    filename: str
    dataset_hash: str
    processed_at: str
    academic_import_report: dict[str, Any]
    privacy_notice: str
