"""Carga declarativa del instrumento MSLQ/IMI/IA EPN 2026-B."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

INSTRUMENT_FILE = Path(__file__).resolve().parent / "instrumento_epn_2026b.json"


@lru_cache(maxsize=1)
def load_instrument_schema() -> dict[str, Any]:
    """Retorna la definición declarativa completa del instrumento de 45 ítems."""
    with INSTRUMENT_FILE.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def get_reverse_coded_items() -> set[str]:
    """Retorna los códigos de ítems que requieren inversión (8 - x)."""
    schema = load_instrument_schema()
    reverse_items: set[str] = set()
    for section in schema["sections"]:
        for item in section["items"]:
            if item.get("reverse_coded", False):
                reverse_items.add(item["code"])
    return reverse_items


def get_subscale_definitions() -> dict[str, dict[str, Any]]:
    """Retorna el diccionario de subescalas y sus ítems asociados."""
    return load_instrument_schema()["subscales"]
