"""Script auxiliar para exportar el contrato OpenAPI 3.x a api_rest/openapi_v1.json."""

from __future__ import annotations

import json
from pathlib import Path

from api_rest.main import app

OUTPUT_PATH = Path(__file__).resolve().parent / "openapi_v1.json"


def export_openapi() -> Path:
    schema = app.openapi()
    OUTPUT_PATH.write_text(json.dumps(schema, ensure_ascii=False, indent=2), encoding="utf-8")
    return OUTPUT_PATH


if __name__ == "__main__":
    out = export_openapi()
    print(f"Contrato OpenAPI exportado en: {out}")
