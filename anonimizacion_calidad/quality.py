"""Reglas automatizadas de control de calidad ética y psicométrica."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import pandas as pd

from anonimizacion_calidad.pseudonymizer import Pseudonymizer
from instrumentos import get_subscale_definitions

QUALITY_FLAGS = (
    "NO_CONSENT",
    "INVALID_INSTITUTIONAL_ID",
    "DUPLICATE_SUBMISSION",
    "INCOMPLETE_SUBSCALE",
    "STRAIGHT_LINING",
    "SPEEDING_RESPONSE",
)

ACCEPTED_CONSENT_TOKENS = {
    "sí, acepto participar voluntariamente",
    "si, acepto participar voluntariamente",
    "sí",
    "si",
    "acepto",
    "true",
    "1",
}


@dataclass
class QualitySummary:
    """Resumen agregado de calidad y ética de una importación (Cero PII)."""

    raw_rows: int = 0
    accepted_rows: int = 0
    rejected_no_consent: int = 0
    rejected_invalid_email: int = 0
    duplicates_resolved: int = 0
    flagged_incomplete_subscale: int = 0
    flagged_straight_lining: int = 0
    flagged_speeding: int = 0
    flagged_total_unique: int = 0
    flag_counts: dict[str, int] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        consent_denom = max(self.raw_rows - self.rejected_invalid_email, 1)
        return {
            "raw_rows": self.raw_rows,
            "accepted_rows": self.accepted_rows,
            "rejected_no_consent": self.rejected_no_consent,
            "rejected_invalid_email": self.rejected_invalid_email,
            "duplicates_resolved": self.duplicates_resolved,
            "flagged_incomplete_subscale": self.flagged_incomplete_subscale,
            "flagged_straight_lining": self.flagged_straight_lining,
            "flagged_speeding": self.flagged_speeding,
            "flagged_total_unique": self.flagged_total_unique,
            "consent_rate_pct": round((1.0 - self.rejected_no_consent / consent_denom) * 100.0, 2),
            "flag_counts": dict(self.flag_counts),
        }


def _is_consent_accepted(value: object) -> bool:
    if value is None or pd.isna(value):
        return False
    normalized = str(value).strip().lower()
    if normalized in ACCEPTED_CONSENT_TOKENS:
        return True
    return normalized.startswith("sí, acepto") or normalized.startswith("si, acepto")


def _detect_email_column(df: pd.DataFrame) -> str:
    candidates = [
        "Correo electrónico",
        "Email",
        "email",
        "correo_electronico",
        "correo",
        "Correo institucional",
    ]
    for col in candidates:
        if col in df.columns:
            return col
    raise ValueError(
        "No se encontró la columna de correo institucional (ej. 'Correo electrónico' o 'Email')."
    )


def _compute_duration_seconds(df: pd.DataFrame) -> pd.Series:
    start_col = next((c for c in ("Hora de inicio", "Start time", "start_time") if c in df.columns), None)
    end_col = next((c for c in ("Hora de finalización", "Completion time", "completion_time") if c in df.columns), None)
    if not start_col or not end_col:
        return pd.Series([None] * len(df), index=df.index, dtype="float64")
    start_dt = pd.to_datetime(df[start_col], errors="coerce", utc=True)
    end_dt = pd.to_datetime(df[end_col], errors="coerce", utc=True)
    return (end_dt - start_dt).dt.total_seconds()


def evaluate_survey_quality(
    raw_df: pd.DataFrame,
    pseudonymizer: Pseudonymizer,
    speeding_threshold_seconds: int = 90,
) -> tuple[pd.DataFrame, QualitySummary]:
    """Aplica la doble barrera ética, seudonimiza y marca banderas de calidad.

    Retorna:
        - DataFrame limpio sin correo electrónico (solo `student_hash`).
        - QualitySummary con conteos agregados sin PII.
    """
    summary = QualitySummary(raw_rows=len(raw_df))
    if raw_df.empty:
        return pd.DataFrame(), summary

    email_col = _detect_email_column(raw_df)
    consent_col = next(
        (c for c in ("CONSENT_01", "Consentimiento", "consent_accepted") if c in raw_df.columns),
        None,
    )
    if consent_col is None:
        raise ValueError("El archivo de encuesta no contiene la columna obligatoria 'CONSENT_01'.")

    work = raw_df.copy()
    work["duration_seconds"] = _compute_duration_seconds(work)

    # 1. Validar correo institucional
    valid_email_mask = work[email_col].apply(pseudonymizer.is_valid_institutional_email)
    summary.rejected_invalid_email = int((~valid_email_mask).sum())
    work = work[valid_email_mask].copy()

    # 2. Doble barrera ética de consentimiento
    consent_mask = work[consent_col].apply(_is_consent_accepted)
    summary.rejected_no_consent = int((~consent_mask).sum())
    work = work[consent_mask].copy()

    if work.empty:
        summary.flag_counts = {
            "NO_CONSENT": summary.rejected_no_consent,
            "INVALID_INSTITUTIONAL_ID": summary.rejected_invalid_email,
        }
        return pd.DataFrame(), summary

    # 3. Seudonimización irreversible y eliminación inmediata de PII
    work["student_hash"] = work[email_col].apply(pseudonymizer.hash_identifier)
    pii_columns = [
        c
        for c in work.columns
        if c.lower() in {"correo electrónico", "email", "correo", "nombre", "name", "cedula", "cédula"}
    ]
    work = work.drop(columns=pii_columns, errors="ignore")

    # 4. Deduplicación por (student_hash, course_code) conservando la última respuesta
    course_col = "CTX_01" if "CTX_01" in work.columns else "course_code"
    if course_col not in work.columns:
        work["CTX_01"] = "CURSO-PILOTO"
        course_col = "CTX_01"

    end_col = next((c for c in ("Hora de finalización", "Completion time", "completion_time") if c in work.columns), None)
    if end_col:
        work["_sort_ts"] = pd.to_datetime(work[end_col], errors="coerce", utc=True)
        work = work.sort_values("_sort_ts", kind="mergesort")

    before_dedup = len(work)
    work = work.drop_duplicates(subset=["student_hash", course_col], keep="last").copy()
    summary.duplicates_resolved = int(before_dedup - len(work))
    work = work.drop(columns=["_sort_ts"], errors="ignore")

    # 5. Banderas de calidad a nivel de fila (no destructivas para análisis de sensibilidad)
    subscales = get_subscale_definitions()
    mslq_items = [item for k, v in subscales.items() if k.startswith("mslq_") for item in v["items"] if item in work.columns]
    imi_items = [item for k, v in subscales.items() if k.startswith("imi_") for item in v["items"] if item in work.columns]

    row_flags: list[list[str]] = []
    for _, row in work.iterrows():
        flags: list[str] = []

        # 5a. Respuesta apresurada (< 90s)
        dur = row.get("duration_seconds")
        if pd.notna(dur) and float(dur) < float(speeding_threshold_seconds):
            flags.append("SPEEDING_RESPONSE")

        # 5b. Straight-lining (varianza cero en toda MSLQ o toda IMI)
        mslq_vals = pd.to_numeric(row[mslq_items], errors="coerce").dropna() if mslq_items else pd.Series(dtype=float)
        imi_vals = pd.to_numeric(row[imi_items], errors="coerce").dropna() if imi_items else pd.Series(dtype=float)
        if (len(mslq_vals) >= 10 and mslq_vals.nunique() <= 1) or (len(imi_vals) >= 8 and imi_vals.nunique() <= 1):
            flags.append("STRAIGHT_LINING")

        # 5c. Subescala incompleta (> 20 % ítems faltantes)
        incomplete = False
        for sub_def in subscales.values():
            present_cols = [c for c in sub_def["items"] if c in work.columns]
            if not present_cols:
                continue
            missing_ratio = pd.to_numeric(row[present_cols], errors="coerce").isna().mean()
            if missing_ratio > 0.20:
                incomplete = True
                break
        if incomplete:
            flags.append("INCOMPLETE_SUBSCALE")

        row_flags.append(flags)

    work["quality_flags"] = row_flags
    work["is_flagged_quality"] = work["quality_flags"].apply(lambda fl: len(fl) > 0)

    summary.accepted_rows = len(work)
    summary.flagged_speeding = int(work["quality_flags"].apply(lambda fl: "SPEEDING_RESPONSE" in fl).sum())
    summary.flagged_straight_lining = int(work["quality_flags"].apply(lambda fl: "STRAIGHT_LINING" in fl).sum())
    summary.flagged_incomplete_subscale = int(work["quality_flags"].apply(lambda fl: "INCOMPLETE_SUBSCALE" in fl).sum())
    summary.flagged_total_unique = int(work["is_flagged_quality"].sum())
    summary.flag_counts = {
        "NO_CONSENT": summary.rejected_no_consent,
        "INVALID_INSTITUTIONAL_ID": summary.rejected_invalid_email,
        "DUPLICATE_SUBMISSION": summary.duplicates_resolved,
        "INCOMPLETE_SUBSCALE": summary.flagged_incomplete_subscale,
        "STRAIGHT_LINING": summary.flagged_straight_lining,
        "SPEEDING_RESPONSE": summary.flagged_speeding,
    }

    return work.reset_index(drop=True), summary
