"""Pruebas unitarias de seudonimización SHA-256 + salt y control de calidad."""

import pandas as pd
import pytest

from anonimizacion_calidad import Pseudonymizer, evaluate_survey_quality


def test_pseudonymizer_deterministic_and_normalized() -> None:
    p = Pseudonymizer(salt="salt-institucional-epn-2026b-test-32bytes")
    h1 = p.hash_identifier("  Jimmy.Arias@EPN.edu.ec ")
    h2 = p.hash_identifier("jimmy.arias@epn.edu.ec")
    assert h1 == h2
    assert len(h1) == 64
    assert "jimmy" not in h1


def test_pseudonymizer_rejects_short_salt_and_empty_email() -> None:
    with pytest.raises(ValueError):
        Pseudonymizer(salt="short")

    p = Pseudonymizer(salt="salt-institucional-epn-2026b-test-32bytes")
    assert p.is_valid_institutional_email("usuario@epn.edu.ec") is True
    assert p.is_valid_institutional_email("usuario@gmail.com") is False
    with pytest.raises(ValueError):
        p.hash_identifier("   ")


def test_quality_blocks_no_consent_and_invalid_email_and_drops_pii() -> None:
    p = Pseudonymizer(salt="salt-institucional-epn-2026b-test-32bytes")
    raw = pd.DataFrame(
        [
            {
                "Hora de inicio": "2026-11-20T10:00:00Z",
                "Hora de finalización": "2026-11-20T10:05:00Z",
                "Correo electrónico": "valido@epn.edu.ec",
                "CONSENT_01": "Sí, acepto participar voluntariamente",
                "CTX_01": "ISWD543-IA",
            },
            {
                "Hora de inicio": "2026-11-20T10:00:00Z",
                "Hora de finalización": "2026-11-20T10:00:20Z",
                "Correo electrónico": "rechaza@epn.edu.ec",
                "CONSENT_01": "No acepto participar",
                "CTX_01": "ISWD543-IA",
            },
            {
                "Hora de inicio": "2026-11-20T10:00:00Z",
                "Hora de finalización": "2026-11-20T10:04:00Z",
                "Correo electrónico": "externo@gmail.com",
                "CONSENT_01": "Sí, acepto participar voluntariamente",
                "CTX_01": "ISWD543-IA",
            },
            # Duplicado más reciente de valido@epn.edu.ec
            {
                "Hora de inicio": "2026-11-20T12:00:00Z",
                "Hora de finalización": "2026-11-20T12:01:00Z",
                "Correo electrónico": "valido@epn.edu.ec",
                "CONSENT_01": "Sí, acepto participar voluntariamente",
                "CTX_01": "ISWD543-IA",
            },
        ]
    )

    clean_df, summary = evaluate_survey_quality(raw, p, speeding_threshold_seconds=90)
    assert len(clean_df) == 1
    assert summary.rejected_no_consent == 1
    assert summary.rejected_invalid_email == 1
    assert summary.duplicates_resolved == 1
    assert summary.flagged_speeding == 1  # segunda respuesta duró 60 s (< 90 s)
    assert "Correo electrónico" not in clean_df.columns
    assert "student_hash" in clean_df.columns
