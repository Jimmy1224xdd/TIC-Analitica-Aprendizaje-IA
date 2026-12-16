"""Pipeline ETL reproducible para encuestas Microsoft Forms y actas Moodle (Cero PII)."""

from __future__ import annotations

import hashlib
import io
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from anonimizacion_calidad.pseudonymizer import Pseudonymizer
from anonimizacion_calidad.quality import QualitySummary, evaluate_survey_quality
from instrumentos import get_reverse_coded_items, get_subscale_definitions


@dataclass
class AcademicImportSummary:
    """Resumen agregado de ingesta de calificaciones (Cero PII)."""

    raw_rows: int = 0
    valid_rows: int = 0
    rejected_invalid_email: int = 0
    matched_students: int = 0
    match_rate_pct: float = 0.0

    def to_dict(self) -> dict[str, Any]:
        return {
            "raw_rows": self.raw_rows,
            "valid_rows": self.valid_rows,
            "rejected_invalid_email": self.rejected_invalid_email,
            "matched_students": self.matched_students,
            "match_rate_pct": round(self.match_rate_pct, 2),
        }


@dataclass
class ETLDataset:
    """Dataset estructurado sin PII listo para el motor analítico."""

    merged_df: pd.DataFrame
    scored_items_df: pd.DataFrame
    academic_df: pd.DataFrame
    survey_quality: QualitySummary
    academic_summary: AcademicImportSummary
    courses_meta: dict[str, dict[str, Any]] = field(default_factory=dict)
    dataset_hash: str = ""
    pipeline_version: str = "1.0.0"
    processed_at: str = ""
    is_synthetic_demo: bool = False


def read_tabular_bytes(content: bytes, filename: str) -> pd.DataFrame:
    """Lee archivos .csv o .xlsx desde memoria (subida HTTP o disco)."""
    lower = filename.lower()
    if lower.endswith(".csv"):
        return pd.read_csv(io.BytesIO(content), encoding="utf-8-sig")
    if lower.endswith((".xlsx", ".xls")):
        return pd.read_excel(io.BytesIO(content), engine="openpyxl")
    raise ValueError(f"Formato no soportado '{filename}'. Use archivos .csv o .xlsx.")


def read_tabular_path(path: Path) -> pd.DataFrame:
    """Lee un archivo .csv o .xlsx desde ruta local."""
    return read_tabular_bytes(path.read_bytes(), path.name)


def _normalize_pedagogical_mode(raw: object) -> str:
    if raw is None or pd.isna(raw):
        return "ninguno"
    text = str(raw).strip().lower()
    if "asist" in text:
        return "asistido"
    if "autom" in text:
        return "automatizado"
    if "explor" in text:
        return "exploratorio"
    return "ninguno"


class ETLPipeline:
    """Orquesta ingesta ética, scoring psicométrico (8 - x) y cruce por student_hash."""

    PIPELINE_VERSION = "1.0.0"

    def __init__(
        self,
        pseudonymizer: Pseudonymizer,
        speeding_threshold_seconds: int = 90,
    ) -> None:
        self._pseudonymizer = pseudonymizer
        self._speeding_threshold_seconds = speeding_threshold_seconds
        self._reverse_items = get_reverse_coded_items()
        self._subscales = get_subscale_definitions()

    def process_forms(self, raw_forms_df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, QualitySummary]:
        """Limpia, seudonimiza, invierte ítems (R) y calcula subescalas MSLQ/IMI/IA."""
        clean_df, quality = evaluate_survey_quality(
            raw_forms_df,
            pseudonymizer=self._pseudonymizer,
            speeding_threshold_seconds=self._speeding_threshold_seconds,
        )
        if clean_df.empty:
            return pd.DataFrame(), pd.DataFrame(), quality

        df = clean_df.copy()
        df["course_code"] = df["CTX_01"].astype(str).str.strip()
        if "CTX_01_NAME" in df.columns:
            df["course_name"] = df["CTX_01_NAME"].fillna(df["course_code"]).astype(str).str.strip()
        else:
            df["course_name"] = df["course_code"]

        df["semester"] = df["CTX_02"].astype(str).str.strip() if "CTX_02" in df.columns else "No especificado"
        ia_level_series = df["IA_01"] if "IA_01" in df.columns else pd.Series(0, index=df.index)
        df["ai_usage_level"] = pd.to_numeric(ia_level_series, errors="coerce").fillna(0).astype(int)
        df["ai_user_group"] = np.where(df["ai_usage_level"] >= 1, "con_ia", "sin_ia")
        df["ai_pedagogical_mode"] = (
            df["IA_05"].apply(_normalize_pedagogical_mode) if "IA_05" in df.columns else "ninguno"
        )
        df.loc[df["ai_usage_level"] == 0, "ai_pedagogical_mode"] = "ninguno"
        df["ai_tools_raw"] = (
            df["IA_02"].fillna("Ninguna").astype(str) if "IA_02" in df.columns else "Ninguna"
        )
        df["ai_access_tier"] = (
            df["IA_03"].fillna("No utilizo IA generativa").astype(str)
            if "IA_03" in df.columns
            else "No utilizo IA generativa"
        )
        df["ai_tasks_raw"] = (
            df["IA_04"].fillna("No utilizo IA generativa").astype(str)
            if "IA_04" in df.columns
            else "No utilizo IA generativa"
        )

        # Invertir ítems Likert marcados con reverse_coded usando fórmula 8 - x
        all_item_cols: list[str] = []
        for sub_def in self._subscales.values():
            all_item_cols.extend(sub_def["items"])
        present_item_cols = [c for c in all_item_cols if c in df.columns]

        scored_items = pd.DataFrame(index=df.index)
        scored_items["student_hash"] = df["student_hash"]
        scored_items["course_code"] = df["course_code"]
        scored_items["is_flagged_quality"] = df["is_flagged_quality"]

        for col in present_item_cols:
            numeric_series = pd.to_numeric(df[col], errors="coerce")
            numeric_series = numeric_series.where((numeric_series >= 1) & (numeric_series <= 7), np.nan)
            if col in self._reverse_items:
                scored_items[col] = 8.0 - numeric_series
            else:
                scored_items[col] = numeric_series

        # Calcular puntaje medio por subescala (NaN si faltan > 20 % ítems)
        for sub_key, sub_def in self._subscales.items():
            cols = [c for c in sub_def["items"] if c in scored_items.columns]
            if not cols:
                df[sub_key] = np.nan
                continue
            sub_matrix = scored_items[cols]
            missing_ratio = sub_matrix.isna().mean(axis=1)
            sub_mean = sub_matrix.mean(axis=1)
            df[sub_key] = sub_mean.where(missing_ratio <= 0.20, np.nan).round(4)

        # Índices compuestos útiles para resúmenes ejecutivos
        mslq_cols = [c for c in self._subscales if c.startswith("mslq_") and c in df.columns]
        imi_pos_cols = [
            c
            for c in ("imi_interest_enjoyment", "imi_perceived_competence", "imi_perceived_choice")
            if c in df.columns
        ]
        df["mslq_composite"] = df[mslq_cols].mean(axis=1).round(4) if mslq_cols else np.nan
        df["imi_positive_composite"] = df[imi_pos_cols].mean(axis=1).round(4) if imi_pos_cols else np.nan

        # Conservar solo columnas analíticas y metadatos sin PII
        keep_cols = [
            "student_hash",
            "course_code",
            "course_name",
            "semester",
            "duration_seconds",
            "is_flagged_quality",
            "quality_flags",
            "ai_usage_level",
            "ai_user_group",
            "ai_pedagogical_mode",
            "ai_tools_raw",
            "ai_access_tier",
            "ai_tasks_raw",
            *list(self._subscales.keys()),
            "mslq_composite",
            "imi_positive_composite",
        ]
        survey_clean = df[[c for c in keep_cols if c in df.columns]].copy()
        return survey_clean.reset_index(drop=True), scored_items.reset_index(drop=True), quality

    def process_academic_records(
        self, raw_academic_df: pd.DataFrame
    ) -> tuple[pd.DataFrame, AcademicImportSummary]:
        """Seudonimiza y normaliza registros académicos de Moodle/docentes (0–10)."""
        summary = AcademicImportSummary(raw_rows=len(raw_academic_df))
        if raw_academic_df.empty:
            return pd.DataFrame(), summary

        email_col = next(
            (
                c
                for c in ("Correo electrónico", "Email", "email", "correo_electronico", "correo")
                if c in raw_academic_df.columns
            ),
            None,
        )
        if email_col is None:
            raise ValueError("El archivo de notas debe incluir columna de correo institucional.")

        work = raw_academic_df.copy()
        valid_email = work[email_col].apply(self._pseudonymizer.is_valid_institutional_email)
        summary.rejected_invalid_email = int((~valid_email).sum())
        work = work[valid_email].copy()
        if work.empty:
            return pd.DataFrame(), summary

        work["student_hash"] = work[email_col].apply(self._pseudonymizer.hash_identifier)
        work = work.drop(columns=[email_col], errors="ignore")

        work["course_code"] = (
            work["course_code"].astype(str).str.strip()
            if "course_code" in work.columns
            else "CURSO-PILOTO"
        )
        if "course_name" not in work.columns:
            work["course_name"] = work["course_code"]
        if "assessment_name" not in work.columns:
            work["assessment_name"] = "Promedio General"

        raw_score = pd.to_numeric(work["raw_score"], errors="coerce")
        max_score = pd.to_numeric(work.get("max_score", 10.0), errors="coerce").replace(0, np.nan).fillna(10.0)
        work["grade_normalized"] = ((raw_score / max_score) * 10.0).clip(0.0, 10.0).round(3)
        work["attendance_rate"] = pd.to_numeric(work.get("attendance_rate", np.nan), errors="coerce").clip(0.0, 100.0)

        # Idempotencia por (student_hash, course_code, assessment_name)
        work = work.drop_duplicates(subset=["student_hash", "course_code", "assessment_name"], keep="last")

        # Consolidar por (student_hash, course_code)
        agg_df = (
            work.groupby(["student_hash", "course_code"], as_index=False)
            .agg(
                grade_normalized=("grade_normalized", "mean"),
                attendance_rate=("attendance_rate", "mean"),
                assessments_count=("assessment_name", "count"),
            )
        )
        agg_df["grade_normalized"] = agg_df["grade_normalized"].round(3)
        agg_df["attendance_rate"] = agg_df["attendance_rate"].round(2)
        agg_df["approval_status"] = agg_df["grade_normalized"] >= 7.0

        summary.valid_rows = len(agg_df)
        return agg_df, summary

    def build_dataset(
        self,
        raw_forms_df: pd.DataFrame,
        raw_academic_df: pd.DataFrame | None = None,
        is_synthetic_demo: bool = False,
    ) -> ETLDataset:
        """Ejecuta el pipeline completo y verifica aserciones de integridad de cruce."""
        survey_df, scored_items_df, quality = self.process_forms(raw_forms_df)
        if raw_academic_df is not None and not raw_academic_df.empty:
            academic_df, acad_summary = self.process_academic_records(raw_academic_df)
        else:
            academic_df, acad_summary = pd.DataFrame(), AcademicImportSummary()

        if survey_df.empty:
            merged_df = pd.DataFrame()
        elif academic_df.empty:
            merged_df = survey_df.copy()
            merged_df["grade_normalized"] = np.nan
            merged_df["attendance_rate"] = np.nan
            merged_df["approval_status"] = pd.Series([None] * len(merged_df), dtype="object")
        else:
            merged_df = survey_df.merge(
                academic_df[["student_hash", "course_code", "grade_normalized", "attendance_rate", "approval_status"]],
                on=["student_hash", "course_code"],
                how="left",
                validate="one_to_one",
            )
            # Aserción de integridad de conteo de filas
            if len(merged_df) != len(survey_df):
                raise RuntimeError(
                    f"Violación de integridad en cruce ETL: {len(merged_df)} != {len(survey_df)}"
                )

        if not merged_df.empty:
            matched_count = int(merged_df["grade_normalized"].notna().sum())
            acad_summary.matched_students = matched_count
            acad_summary.match_rate_pct = (matched_count / max(len(merged_df), 1)) * 100.0

        courses_meta: dict[str, dict[str, Any]] = {}
        if not merged_df.empty:
            for c_code, grp in merged_df.groupby("course_code"):
                courses_meta[str(c_code)] = {
                    "course_id": str(c_code),
                    "code": str(c_code),
                    "name": str(grp["course_name"].iloc[0]),
                    "term": "2026-B",
                    "sample_size_n": int(len(grp)),
                    "matched_academic_n": int(grp["grade_normalized"].notna().sum()),
                }

        # Hash reproducible del dataset (sin PII)
        hasher = hashlib.sha256()
        if not merged_df.empty:
            for sh in sorted(merged_df["student_hash"].astype(str).tolist()):
                hasher.update(sh.encode("utf-8"))
        hasher.update(f"|n={len(merged_df)}|m={acad_summary.matched_students}".encode("utf-8"))

        return ETLDataset(
            merged_df=merged_df,
            scored_items_df=scored_items_df,
            academic_df=academic_df,
            survey_quality=quality,
            academic_summary=acad_summary,
            courses_meta=courses_meta,
            dataset_hash=hasher.hexdigest()[:16],
            pipeline_version=self.PIPELINE_VERSION,
            processed_at=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            is_synthetic_demo=is_synthetic_demo,
        )
