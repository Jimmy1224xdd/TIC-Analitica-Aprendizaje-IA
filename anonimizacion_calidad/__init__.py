"""Módulo de seudonimización criptográfica (SHA-256 + salt) y control de calidad."""

from .pseudonymizer import Pseudonymizer
from .quality import QUALITY_FLAGS, QualitySummary, evaluate_survey_quality

__all__ = [
    "Pseudonymizer",
    "QUALITY_FLAGS",
    "QualitySummary",
    "evaluate_survey_quality",
]
