"""Pruebas del motor analítico: d de Cohen, IC 95 %, Cronbach y modelos ML."""

from anonimizacion_calidad import Pseudonymizer
from instrumentos.generar_datos_piloto_sinteticos import generate_synthetic_pilot
from motor_analitico import (
    compute_ai_usage_analysis,
    compute_comparative_analysis,
    compute_course_summary,
    compute_ml_patterns,
    compute_reliability_analysis,
)
from pipeline_etl import ETLPipeline


def _build_demo_dataset():
    p = Pseudonymizer(salt="salt-institucional-epn-2026b-test-32bytes")
    etl = ETLPipeline(pseudonymizer=p)
    forms_df, moodle_df = generate_synthetic_pilot(n_valid_students=128, seed=2026)
    return etl.build_dataset(forms_df, moodle_df, is_synthetic_demo=True)


def test_comparative_stats_cohens_d_ci_and_fdr() -> None:
    ds = _build_demo_dataset()
    comp = compute_comparative_analysis(ds, course_id="all", group_by="ai_user_group")
    assert comp["sample_size_n"] == 128
    grade_row = next(c for c in comp["comparisons"] if c["metric"] == "grade_normalized")
    assert grade_row["suppressed"] is False
    assert grade_row["test_used"] in ("welch_t_test", "mann_whitney_u")
    assert grade_row["ci_95_low"] <= grade_row["effect_size"] <= grade_row["ci_95_high"]
    assert 0.0 <= grade_row["p_value_fdr"] <= 1.0


def test_reliability_cronbach_alpha_meets_psychometric_standards() -> None:
    ds = _build_demo_dataset()
    rel = compute_reliability_analysis(ds, course_id="all")
    assert len(rel["subscales"]) == 11
    assert rel["mean_cronbach_alpha"] is not None
    assert rel["mean_cronbach_alpha"] >= 0.70


def test_ml_patterns_clustering_and_cv_models() -> None:
    ds = _build_demo_dataset()
    ml = compute_ml_patterns(ds, course_id="all")
    assert ml["random_state"] == 42
    assert len(ml["clustering"]["clusters"]) == 3
    assert -1.0 <= ml["clustering"]["silhouette_score"] <= 1.0
    assert len(ml["predictive_models"]["models"]) == 2
    assert len(ml["predictive_models"]["feature_importance"]) >= 6


def test_summary_and_ai_usage_contain_zero_pii() -> None:
    ds = _build_demo_dataset()
    summary = compute_course_summary(ds, course_id="ISWD543-IA")
    usage = compute_ai_usage_analysis(ds, course_id="all")
    payload_str = str(summary) + str(usage)
    assert "@epn.edu.ec" not in payload_str
    assert "student_hash" not in payload_str
