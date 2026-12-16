"""Configuración tipada del Componente A mediante variables de entorno."""

from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Parámetros de ejecución de la API REST y del pipeline ético."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    pseudonymization_salt: str = "epn-tic-2026b-demo-salt-cambiar-en-produccion-32chars"
    allowed_origins: str = "*"
    institutional_email_domain: str = "@epn.edu.ec"
    min_cell_size: int = 5
    speeding_threshold_seconds: int = 90
    auto_load_synthetic_pilot: bool = True

    @property
    def cors_origins_list(self) -> list[str]:
        raw = self.allowed_origins.strip()
        if raw == "*":
            return ["*"]
        return [origin.strip() for origin in raw.split(",") if origin.strip()]


settings = Settings()
