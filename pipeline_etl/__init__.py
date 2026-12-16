"""Módulo ETL reproducible de limpieza, scoring MSLQ/IMI y consolidación sin PII."""

from .processor import ETLDataset, ETLPipeline

__all__ = ["ETLDataset", "ETLPipeline"]
