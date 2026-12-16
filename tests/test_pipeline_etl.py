"""Pruebas del pipeline ETL: inversión (8 - x), subescalas y cruce sin PII."""

import pandas as pd

from anonimizacion_calidad import Pseudonymizer
from instrumentos.generar_datos_piloto_sinteticos import generate_synthetic_pilot
from pipeline_etl import ETLPipeline


def test_reverse_scoring_and_subscale_calculation() -> None:
    p = Pseudonymizer(salt="salt-institucional-epn-2026b-test-32bytes")
    etl = ETLPipeline(pseudonymizer=p)

    # DEP_02 es invertido (8 - x). Si DEP_01=6, DEP_02=2 (inv -> 6), DEP_03=6, DEP_04=6 -> media 6.0
    row = {
        "Hora de inicio": "2026-11-20T10:00:00Z",
        "Hora de finalización": "2026-11-20T10:06:00Z",
        "Correo electrónico": "test.scoring@epn.edu.ec",
        "CONSENT_01": "Sí, acepto participar voluntariamente",
        "CTX_01": "ISWD543-IA",
        "CTX_02": "7.º–8.º",
        "IA_01": 3,
        "IA_05": "asistido",
        "DEP_01": 6,
        "DEP_02": 2,
        "DEP_03": 6,
        "DEP_04": 6,
    }
    survey_df, scored_items, _ = etl.process_forms(pd.DataFrame([row]))
    assert scored_items.loc[0, "DEP_02"] == 6.0
    assert survey_df.loc[0, "ai_dependency"] == 6.0
    assert survey_df.loc[0, "ai_user_group"] == "con_ia"


def test_synthetic_pilot_etl_integrity_and_zero_pii() -> None:
    p = Pseudonymizer(salt="salt-institucional-epn-2026b-test-32bytes")
    etl = ETLPipeline(pseudonymizer=p)
    raw_forms, raw_moodle = generate_synthetic_pilot(n_valid_students=128, seed=2026)

    ds = etl.build_dataset(raw_forms, raw_moodle, is_synthetic_demo=True)

    assert len(ds.merged_df) == 128
    assert ds.survey_quality.rejected_no_consent == 3
    assert ds.survey_quality.rejected_invalid_email == 2
    assert ds.survey_quality.duplicates_resolved == 3
    assert ds.survey_quality.flagged_straight_lining == 2
    assert ds.survey_quality.flagged_speeding == 2
    assert ds.academic_summary.matched_students == 124
    assert "Correo electrónico" not in ds.merged_df.columns
    assert set(ds.courses_meta.keys()) == {"ISWD543-IA", "ISWD613-WEB"}
