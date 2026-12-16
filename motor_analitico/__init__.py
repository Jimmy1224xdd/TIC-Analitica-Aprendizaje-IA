"""Motor analítico: estadística comparativa, confiabilidad psicométrica y ML."""

from .analytics import (
    compute_ai_usage_analysis,
    compute_comparative_analysis,
    compute_course_summary,
    compute_ml_patterns,
    compute_reliability_analysis,
    cronbach_alpha,
    get_courses_catalog,
)

__all__ = [
    "compute_ai_usage_analysis",
    "compute_comparative_analysis",
    "compute_course_summary",
    "compute_ml_patterns",
    "compute_reliability_analysis",
    "cronbach_alpha",
    "get_courses_catalog",
]
