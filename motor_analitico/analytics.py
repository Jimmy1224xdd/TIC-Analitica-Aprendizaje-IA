"""Motor estadístico, psicométrico y de Machine Learning del Componente A.

Características clave:
- Pruebas comparativas con selección automática paramétrica (t de Welch) vs.
  no paramétrica (Mann-Whitney U) según normalidad Shapiro-Wilk.
- Tamaño de efecto d de Cohen (o r rango-biserial) e intervalo de confianza
  al 95 % calculado por bootstrap reproducible (seed=42).
- Corrección de múltiples comparaciones Benjamini-Hochberg (FDR).
- Confiabilidad psicométrica mediante alfa de Cronbach por subescala.
- Segmentación PCA + K-Means (Silhouette) y modelos predictivos con validación
  cruzada K-Fold (Random Forest + Ridge) e importancia por permutación.
- Privacidad estricta: cero PII y supresión de subgrupos con n < min_cell_size.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

import numpy as np
import pandas as pd
from scipy import stats
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.ensemble import RandomForestRegressor
from sklearn.inspection import permutation_importance
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score, silhouette_score
from sklearn.model_selection import KFold
from sklearn.preprocessing import StandardScaler

from instrumentos import get_subscale_definitions
from pipeline_etl.processor import ETLDataset

COMPARATIVE_METRICS: list[tuple[str, str, str]] = [
    ("grade_normalized", "Rendimiento Académico (0–10)", "rendimiento"),
    ("mslq_self_efficacy", "MSLQ — Autoeficacia (1–7)", "motivacion_mslq"),
    ("mslq_metacognitive_sr", "MSLQ — Autorregulación Metacognitiva (1–7)", "motivacion_mslq"),
    ("mslq_intrinsic", "MSLQ — Orientación Intrínseca (1–7)", "motivacion_mslq"),
    ("mslq_task_value", "MSLQ — Valor de la Tarea (1–7)", "motivacion_mslq"),
    ("mslq_effort_regulation", "MSLQ — Regulación del Esfuerzo (1–7)", "motivacion_mslq"),
    ("imi_interest_enjoyment", "IMI — Interés / Disfrute (1–7)", "motivacion_imi"),
    ("imi_perceived_competence", "IMI — Competencia Percibida (1–7)", "motivacion_imi"),
    ("imi_perceived_choice", "IMI — Autonomía Percibida (1–7)", "motivacion_imi"),
    ("imi_pressure_tension", "IMI — Presión / Tensión (1–7)", "motivacion_imi"),
    ("ai_dependency", "Índice de Dependencia de IA (1–7)", "uso_ia"),
]

FREQUENCY_LABELS = {
    0: "Nunca",
    1: "Rara vez (1–2/mes)",
    2: "Ocasionalmente (1–2/sem)",
    3: "Frecuentemente (3–5/sem)",
    4: "Diariamente",
}

MODE_LABELS = {
    "ninguno": "No utiliza IA",
    "exploratorio": "Uso exploratorio",
    "asistido": "Uso asistido (guía/pistas)",
    "automatizado": "Uso automatizado (solución directa)",
}


def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _filter_course(df: pd.DataFrame, course_id: str) -> pd.DataFrame:
    if df.empty or course_id.lower() == "all":
        return df.copy()
    filtered = df[df["course_code"].astype(str).str.upper() == course_id.strip().upper()].copy()
    return filtered


def _cohens_d(a: np.ndarray, b: np.ndarray) -> float:
    na, nb = len(a), len(b)
    if na < 2 or nb < 2:
        return 0.0
    var_a = float(np.var(a, ddof=1))
    var_b = float(np.var(b, ddof=1))
    pooled_sd = np.sqrt(((na - 1) * var_a + (nb - 1) * var_b) / (na + nb - 2))
    if pooled_sd == 0.0:
        return 0.0
    return float((np.mean(a) - np.mean(b)) / pooled_sd)


def _bootstrap_cohens_d_ci(
    a: np.ndarray, b: np.ndarray, n_boot: int = 800, seed: int = 42
) -> tuple[float, float]:
    rng = np.random.default_rng(seed)
    na, nb = len(a), len(b)
    boot_vals = np.empty(n_boot, dtype=float)
    for i in range(n_boot):
        sa = rng.choice(a, size=na, replace=True)
        sb = rng.choice(b, size=nb, replace=True)
        boot_vals[i] = _cohens_d(sa, sb)
    low, high = np.percentile(boot_vals, [2.5, 97.5])
    return round(float(low), 3), round(float(high), 3)


def _interpret_cohens_d(d: float) -> str:
    ad = abs(d)
    if ad >= 0.80:
        return "grande"
    if ad >= 0.50:
        return "mediano"
    if ad >= 0.20:
        return "pequeño"
    return "trivial"


def _benjamini_hochberg(p_values: list[float]) -> list[float]:
    m = len(p_values)
    if m == 0:
        return []
    indexed = sorted(enumerate(p_values), key=lambda x: x[1])
    adjusted = [0.0] * m
    running_min = 1.0
    for rank_rev, (orig_idx, p_val) in enumerate(reversed(indexed)):
        rank = m - rank_rev
        val = min(running_min, p_val * m / rank)
        running_min = val
        adjusted[orig_idx] = min(1.0, val)
    return adjusted


def cronbach_alpha(item_df: pd.DataFrame) -> tuple[float | None, int]:
    """Calcula el alfa de Cronbach sobre casos completos de una subescala."""
    clean = item_df.dropna()
    n_cases = len(clean)
    k = clean.shape[1]
    if n_cases < 3 or k < 2:
        return None, n_cases
    item_vars = clean.var(axis=0, ddof=1)
    total_var = float(clean.sum(axis=1).var(ddof=1))
    if total_var <= 0.0:
        return None, n_cases
    alpha = (k / (k - 1.0)) * (1.0 - float(item_vars.sum()) / total_var)
    return round(float(alpha), 4), int(n_cases)


def _interpret_alpha(alpha: float | None) -> str:
    if alpha is None:
        return "Insuficiente"
    if alpha >= 0.90:
        return "Excelente"
    if alpha >= 0.80:
        return "Bueno"
    if alpha >= 0.70:
        return "Aceptable"
    if alpha >= 0.60:
        return "Cuestionable"
    return "Pobre"


def get_courses_catalog(dataset: ETLDataset) -> dict[str, Any]:
    """Lista los cursos piloto disponibles y el agregado global."""
    courses = list(dataset.courses_meta.values())
    return {
        "pipeline_version": dataset.pipeline_version,
        "dataset_hash": dataset.dataset_hash,
        "is_synthetic_demo": dataset.is_synthetic_demo,
        "total_students_n": int(len(dataset.merged_df)),
        "courses": courses,
    }


def compute_course_summary(dataset: ETLDataset, course_id: str = "all") -> dict[str, Any]:
    """Calcula KPIs ejecutivos para el Módulo 1 (Resumen General)."""
    df = _filter_course(dataset.merged_df, course_id)
    if course_id.lower() != "all" and df.empty:
        raise KeyError(f"Curso '{course_id}' no encontrado en el dataset activo.")

    n_total = int(len(df))
    matched_df = df[df["grade_normalized"].notna()] if not df.empty else df
    n_matched = int(len(matched_df))
    n_ai_users = int((df["ai_user_group"] == "con_ia").sum()) if not df.empty else 0
    n_flagged = int(df["is_flagged_quality"].sum()) if not df.empty else 0

    grade_mean = round(float(matched_df["grade_normalized"].mean()), 2) if n_matched > 0 else None
    grade_sd = round(float(matched_df["grade_normalized"].std(ddof=1)), 2) if n_matched > 1 else None
    approval_pct = (
        round(float(matched_df["approval_status"].astype(bool).mean() * 100.0), 1)
        if n_matched > 0
        else None
    )
    attendance_mean = (
        round(float(matched_df["attendance_rate"].dropna().mean()), 1)
        if n_matched > 0 and matched_df["attendance_rate"].notna().any()
        else None
    )
    mslq_mean = round(float(df["mslq_composite"].dropna().mean()), 2) if n_total > 0 else None
    imi_mean = round(float(df["imi_positive_composite"].dropna().mean()), 2) if n_total > 0 else None
    dep_mean = round(float(df["ai_dependency"].dropna().mean()), 2) if n_total > 0 else None

    course_name = (
        "Todos los cursos piloto EPN 2026-B"
        if course_id.lower() == "all"
        else dataset.courses_meta[course_id.upper()]["name"]
    )

    return {
        "course_id": "all" if course_id.lower() == "all" else course_id.upper(),
        "course_name": course_name,
        "term": "2026-B",
        "is_synthetic_demo": dataset.is_synthetic_demo,
        "generated_at": _now_iso(),
        "kpis": {
            "sample_size_n": n_total,
            "matched_academic_n": n_matched,
            "match_rate_pct": round((n_matched / max(n_total, 1)) * 100.0, 1),
            "ai_adoption_rate_pct": round((n_ai_users / max(n_total, 1)) * 100.0, 1),
            "grade_mean_0_10": grade_mean,
            "grade_sd": grade_sd,
            "approval_rate_pct": approval_pct,
            "attendance_mean_pct": attendance_mean,
            "mslq_motivation_mean_1_7": mslq_mean,
            "imi_intrinsic_mean_1_7": imi_mean,
            "ai_dependency_mean_1_7": dep_mean,
            "flagged_quality_n": n_flagged,
        },
        "quality_report": dataset.survey_quality.to_dict(),
        "academic_import_report": dataset.academic_summary.to_dict(),
    }


def compute_comparative_analysis(
    dataset: ETLDataset,
    course_id: str = "all",
    group_by: str = "ai_user_group",
    exclude_flagged: bool = False,
    min_cell_size: int = 5,
) -> dict[str, Any]:
    """Calcula comparaciones estadísticas con d de Cohen, IC 95 % y FDR (Módulos 2 y 3)."""
    df = _filter_course(dataset.merged_df, course_id)
    if course_id.lower() != "all" and df.empty:
        raise KeyError(f"Curso '{course_id}' no encontrado en el dataset activo.")

    if exclude_flagged and not df.empty:
        df = df[~df["is_flagged_quality"]].copy()

    if group_by not in ("ai_user_group", "ai_pedagogical_mode"):
        raise ValueError("group_by debe ser 'ai_user_group' o 'ai_pedagogical_mode'.")

    if group_by == "ai_user_group":
        grp_a_name, grp_b_name = "con_ia", "sin_ia"
        grp_a_label, grp_b_label = "Con uso de IA Generativa", "Sin uso de IA Generativa"
    else:
        grp_a_name, grp_b_name = "asistido", "automatizado"
        grp_a_label, grp_b_label = "Uso Asistido (Guía/Pistas)", "Uso Automatizado (Solución Directa)"

    comparisons: list[dict[str, Any]] = []
    raw_p_values: list[float] = []
    p_indices: list[int] = []

    for metric_col, label, domain in COMPARATIVE_METRICS:
        if metric_col not in df.columns:
            continue
        sub = df[[group_by, metric_col]].dropna()
        a_vals = sub.loc[sub[group_by] == grp_a_name, metric_col].to_numpy(dtype=float)
        b_vals = sub.loc[sub[group_by] == grp_b_name, metric_col].to_numpy(dtype=float)

        if len(a_vals) < min_cell_size or len(b_vals) < min_cell_size:
            comparisons.append(
                {
                    "metric": metric_col,
                    "label": label,
                    "domain": domain,
                    "suppressed": True,
                    "suppression_reason": f"Subgrupo menor a n={min_cell_size} (privacidad LOPDP).",
                }
            )
            continue

        # Prueba de normalidad Shapiro-Wilk (muestra máxima recomendada <= 5000)
        p_norm_a = float(stats.shapiro(a_vals)[1]) if 3 <= len(a_vals) <= 5000 else 0.0
        p_norm_b = float(stats.shapiro(b_vals)[1]) if 3 <= len(b_vals) <= 5000 else 0.0
        normal = (p_norm_a > 0.05) and (p_norm_b > 0.05)

        if normal:
            stat_val, p_val = stats.ttest_ind(a_vals, b_vals, equal_var=False)
            test_used = "welch_t_test"
        else:
            stat_val, p_val = stats.mannwhitneyu(a_vals, b_vals, alternative="two-sided")
            test_used = "mann_whitney_u"

        d_val = _cohens_d(a_vals, b_vals)
        ci_low, ci_high = _bootstrap_cohens_d_ci(a_vals, b_vals, n_boot=600, seed=42)

        entry = {
            "metric": metric_col,
            "label": label,
            "domain": domain,
            "suppressed": False,
            "group_a": {
                "name": grp_a_name,
                "label": grp_a_label,
                "n": int(len(a_vals)),
                "mean": round(float(np.mean(a_vals)), 3),
                "sd": round(float(np.std(a_vals, ddof=1)), 3),
                "median": round(float(np.median(a_vals)), 3),
            },
            "group_b": {
                "name": grp_b_name,
                "label": grp_b_label,
                "n": int(len(b_vals)),
                "mean": round(float(np.mean(b_vals)), 3),
                "sd": round(float(np.std(b_vals, ddof=1)), 3),
                "median": round(float(np.median(b_vals)), 3),
            },
            "normality_p_values": {
                grp_a_name: round(p_norm_a, 4),
                grp_b_name: round(p_norm_b, 4),
            },
            "test_used": test_used,
            "statistic": round(float(stat_val), 4),
            "p_value": round(float(p_val), 5),
            "p_value_fdr": None,
            "effect_size_type": "cohens_d",
            "effect_size": round(d_val, 3),
            "ci_95_low": ci_low,
            "ci_95_high": ci_high,
            "interpretation": _interpret_cohens_d(d_val),
            "statistically_significant": False,
        }
        p_indices.append(len(comparisons))
        raw_p_values.append(float(p_val))
        comparisons.append(entry)

    fdr_adjusted = _benjamini_hochberg(raw_p_values)
    for idx_in_list, adj_p in zip(p_indices, fdr_adjusted):
        comparisons[idx_in_list]["p_value_fdr"] = round(adj_p, 5)
        comparisons[idx_in_list]["statistically_significant"] = bool(adj_p < 0.05)

    # Desglose agregado por modalidad pedagógica (4 niveles) para gráficos comparativos
    mode_breakdown: list[dict[str, Any]] = []
    for mode_key in ("ninguno", "exploratorio", "asistido", "automatizado"):
        sub_m = df[df["ai_pedagogical_mode"] == mode_key]
        n_m = int(len(sub_m))
        if n_m < min_cell_size:
            mode_breakdown.append(
                {"mode": mode_key, "label": MODE_LABELS[mode_key], "n": n_m, "suppressed": True}
            )
            continue
        grades_m = sub_m["grade_normalized"].dropna()
        mode_breakdown.append(
            {
                "mode": mode_key,
                "label": MODE_LABELS[mode_key],
                "n": n_m,
                "suppressed": False,
                "grade_mean": round(float(grades_m.mean()), 2) if len(grades_m) > 0 else None,
                "mslq_self_efficacy_mean": round(float(sub_m["mslq_self_efficacy"].dropna().mean()), 2),
                "mslq_metacognitive_sr_mean": round(float(sub_m["mslq_metacognitive_sr"].dropna().mean()), 2),
                "imi_interest_mean": round(float(sub_m["imi_interest_enjoyment"].dropna().mean()), 2),
                "ai_dependency_mean": round(float(sub_m["ai_dependency"].dropna().mean()), 2),
            }
        )

    return {
        "run_id": f"{dataset.dataset_hash}-{course_id.lower()}-{group_by}",
        "pipeline_version": dataset.pipeline_version,
        "generated_at": _now_iso(),
        "course_id": "all" if course_id.lower() == "all" else course_id.upper(),
        "sample_size_n": int(len(df)),
        "exclude_flagged_quality": exclude_flagged,
        "grouping_variable": group_by,
        "comparisons": comparisons,
        "pedagogical_mode_breakdown": mode_breakdown,
    }


def _count_multi_select(series: pd.Series, total_n: int, min_cell_size: int) -> list[dict[str, Any]]:
    counts: dict[str, int] = {}
    for raw in series.dropna().astype(str):
        for token in [t.strip() for t in raw.split(";") if t.strip()]:
            counts[token] = counts.get(token, 0) + 1
    rows: list[dict[str, Any]] = []
    for item, cnt in sorted(counts.items(), key=lambda kv: (-kv[1], kv[0])):
        suppressed = cnt < min_cell_size
        rows.append(
            {
                "label": item,
                "count": None if suppressed else int(cnt),
                "percentage": None if suppressed else round((cnt / max(total_n, 1)) * 100.0, 1),
                "suppressed": suppressed,
            }
        )
    return rows


def compute_ai_usage_analysis(
    dataset: ETLDataset, course_id: str = "all", min_cell_size: int = 5
) -> dict[str, Any]:
    """Distribuciones de uso de IA generativa para el Módulo 4."""
    df = _filter_course(dataset.merged_df, course_id)
    if course_id.lower() != "all" and df.empty:
        raise KeyError(f"Curso '{course_id}' no encontrado en el dataset activo.")

    n = int(len(df))
    freq_dist = []
    for level, label in FREQUENCY_LABELS.items():
        cnt = int((df["ai_usage_level"] == level).sum())
        suppressed = 0 < cnt < min_cell_size
        freq_dist.append(
            {
                "level": level,
                "label": label,
                "count": None if suppressed else cnt,
                "percentage": None if suppressed else round((cnt / max(n, 1)) * 100.0, 1),
                "suppressed": suppressed,
            }
        )

    mode_dist = []
    for mode_key, label in MODE_LABELS.items():
        cnt = int((df["ai_pedagogical_mode"] == mode_key).sum())
        suppressed = 0 < cnt < min_cell_size
        mode_dist.append(
            {
                "mode": mode_key,
                "label": label,
                "count": None if suppressed else cnt,
                "percentage": None if suppressed else round((cnt / max(n, 1)) * 100.0, 1),
                "suppressed": suppressed,
            }
        )

    access_dist = []
    for tier, cnt in df["ai_access_tier"].value_counts().items():
        cnt_i = int(cnt)
        suppressed = cnt_i < min_cell_size
        access_dist.append(
            {
                "tier": str(tier),
                "count": None if suppressed else cnt_i,
                "percentage": None if suppressed else round((cnt_i / max(n, 1)) * 100.0, 1),
                "suppressed": suppressed,
            }
        )

    dep_series = df["ai_dependency"].dropna()
    dep_summary = {
        "mean": round(float(dep_series.mean()), 2) if len(dep_series) > 0 else None,
        "sd": round(float(dep_series.std(ddof=1)), 2) if len(dep_series) > 1 else None,
        "median": round(float(dep_series.median()), 2) if len(dep_series) > 0 else None,
        "high_dependency_pct": round(float((dep_series >= 5.0).mean() * 100.0), 1)
        if len(dep_series) > 0
        else None,
    }

    return {
        "course_id": "all" if course_id.lower() == "all" else course_id.upper(),
        "sample_size_n": n,
        "generated_at": _now_iso(),
        "frequency_distribution": freq_dist,
        "pedagogical_mode_distribution": mode_dist,
        "tools_usage": _count_multi_select(df["ai_tools_raw"], n, min_cell_size),
        "academic_tasks": _count_multi_select(df["ai_tasks_raw"], n, min_cell_size),
        "access_tier_distribution": access_dist,
        "dependency_summary": dep_summary,
    }


def compute_reliability_analysis(dataset: ETLDataset, course_id: str = "all") -> dict[str, Any]:
    """Calcula alfa de Cronbach por subescala psicométrica (Módulo 6 / Reportes)."""
    items_df = _filter_course(dataset.scored_items_df, course_id)
    if course_id.lower() != "all" and items_df.empty:
        raise KeyError(f"Curso '{course_id}' no encontrado en el dataset activo.")

    subscales = get_subscale_definitions()
    results: list[dict[str, Any]] = []
    for sub_key, sub_def in subscales.items():
        cols = [c for c in sub_def["items"] if c in items_df.columns]
        if not cols:
            continue
        alpha_val, valid_n = cronbach_alpha(items_df[cols])
        results.append(
            {
                "subscale": sub_key,
                "label": sub_def["label"],
                "instrument": sub_def["instrument"],
                "item_count": len(cols),
                "valid_n": valid_n,
                "cronbach_alpha": alpha_val,
                "interpretation": _interpret_alpha(alpha_val),
                "meets_threshold_0_70": bool(alpha_val is not None and alpha_val >= 0.70),
            }
        )

    valid_alphas = [r["cronbach_alpha"] for r in results if r["cronbach_alpha"] is not None]
    return {
        "course_id": "all" if course_id.lower() == "all" else course_id.upper(),
        "generated_at": _now_iso(),
        "mean_cronbach_alpha": round(float(np.mean(valid_alphas)), 4) if valid_alphas else None,
        "subscales": results,
    }


def compute_ml_patterns(
    dataset: ETLDataset, course_id: str = "all", min_cell_size: int = 5
) -> dict[str, Any]:
    """Ejecuta PCA + K-Means y validación cruzada supervisada (Módulo 5)."""
    df = _filter_course(dataset.merged_df, course_id)
    if course_id.lower() != "all" and df.empty:
        raise KeyError(f"Curso '{course_id}' no encontrado en el dataset activo.")

    feature_cols = [
        ("ai_usage_level", "Frecuencia de Uso de IA (0–4)"),
        ("ai_dependency", "Dependencia de IA (1–7)"),
        ("mslq_self_efficacy", "MSLQ Autoeficacia (1–7)"),
        ("mslq_metacognitive_sr", "MSLQ Autorregulación Metacognitiva (1–7)"),
        ("mslq_effort_regulation", "MSLQ Regulación del Esfuerzo (1–7)"),
        ("imi_interest_enjoyment", "IMI Interés / Disfrute (1–7)"),
        ("imi_perceived_competence", "IMI Competencia Percibida (1–7)"),
        ("imi_pressure_tension", "IMI Presión / Tensión (1–7)"),
    ]
    col_names = [c for c, _ in feature_cols if c in df.columns]
    label_map = dict(feature_cols)

    ml_df = df[col_names + ["grade_normalized"]].dropna().copy()
    n_ml = int(len(ml_df))
    if n_ml < 15:
        return {
            "course_id": "all" if course_id.lower() == "all" else course_id.upper(),
            "generated_at": _now_iso(),
            "sample_size_n": n_ml,
            "status": "insufficient_sample",
            "detail": "Se requieren al menos 15 registros completos cruzados para ejecutar modelos ML.",
        }

    X = ml_df[col_names].to_numpy(dtype=float)
    y = ml_df["grade_normalized"].to_numpy(dtype=float)

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    # 1. Aprendizaje No Supervisado: PCA (2D) + K-Means (k=3)
    pca = PCA(n_components=2, random_state=42)
    coords_2d = pca.fit_transform(X_scaled)

    k = 3
    kmeans = KMeans(n_clusters=k, n_init=10, random_state=42)
    labels = kmeans.fit_predict(X_scaled)
    sil_score = round(float(silhouette_score(X_scaled, labels)), 3)

    ml_df["cluster"] = labels
    ml_df["pc1"] = coords_2d[:, 0]
    ml_df["pc2"] = coords_2d[:, 1]

    # Etiquetar arquetipos pedagógicos automáticamente según centroides reales
    cluster_rows: list[dict[str, Any]] = []
    for cid in range(k):
        c_sub = ml_df[ml_df["cluster"] == cid]
        n_c = int(len(c_sub))
        if n_c < min_cell_size:
            cluster_rows.append({"cluster_id": cid, "size_n": n_c, "suppressed": True})
            continue
        dep_m = float(c_sub["ai_dependency"].mean())
        msr_m = float(c_sub["mslq_metacognitive_sr"].mean())
        ai_m = float(c_sub["ai_usage_level"].mean())
        if ai_m < 1.2:
            archetype = "Perfil Tradicional / Bajo Uso de IA"
        elif dep_m >= 4.4 and msr_m < 4.7:
            archetype = "Uso Intensivo con Riesgo de Dependencia"
        else:
            archetype = "Uso Estratégico y Alta Autorregulación"

        cluster_rows.append(
            {
                "cluster_id": cid,
                "archetype": archetype,
                "size_n": n_c,
                "share_pct": round((n_c / n_ml) * 100.0, 1),
                "suppressed": False,
                "centroid_pca": {
                    "pc1": round(float(c_sub["pc1"].mean()), 3),
                    "pc2": round(float(c_sub["pc2"].mean()), 3),
                },
                "profile_means": {
                    "grade_normalized": round(float(c_sub["grade_normalized"].mean()), 2),
                    "ai_usage_level": round(ai_m, 2),
                    "ai_dependency": round(dep_m, 2),
                    "mslq_self_efficacy": round(float(c_sub["mslq_self_efficacy"].mean()), 2),
                    "mslq_metacognitive_sr": round(msr_m, 2),
                    "imi_interest_enjoyment": round(float(c_sub["imi_interest_enjoyment"].mean()), 2),
                },
            }
        )

    # 2. Aprendizaje Supervisado: Validación cruzada 5-Fold (Random Forest y Ridge)
    kf = KFold(n_splits=5, shuffle=True, random_state=42)
    models_spec = [
        ("random_forest_regressor", "Random Forest Regressor", RandomForestRegressor(n_estimators=120, max_depth=6, random_state=42)),
        ("ridge_regression", "Ridge Regression (L2)", Ridge(alpha=1.0)),
    ]
    model_metrics: list[dict[str, Any]] = []
    best_model = None
    best_r2 = -999.0

    for model_key, model_label, estimator in models_spec:
        preds = np.zeros_like(y)
        for train_idx, test_idx in kf.split(X_scaled):
            estimator.fit(X_scaled[train_idx], y[train_idx])
            preds[test_idx] = estimator.predict(X_scaled[test_idx])
        r2 = float(r2_score(y, preds))
        mae = float(mean_absolute_error(y, preds))
        rmse = float(np.sqrt(mean_squared_error(y, preds)))
        model_metrics.append(
            {
                "model_id": model_key,
                "label": model_label,
                "cv_folds": 5,
                "r2": round(r2, 3),
                "mae": round(mae, 3),
                "rmse": round(rmse, 3),
            }
        )
        if r2 > best_r2:
            best_r2 = r2
            best_model = estimator

    # Importancia por permutación sobre el mejor modelo ajustado
    assert best_model is not None
    best_model.fit(X_scaled, y)
    perm = permutation_importance(best_model, X_scaled, y, n_repeats=15, random_state=42)
    importances = []
    for idx_f, col in enumerate(col_names):
        importances.append(
            {
                "feature": col,
                "label": label_map[col],
                "importance_mean": round(float(perm.importances_mean[idx_f]), 4),
                "importance_sd": round(float(perm.importances_std[idx_f]), 4),
            }
        )
    importances.sort(key=lambda item: item["importance_mean"], reverse=True)

    return {
        "course_id": "all" if course_id.lower() == "all" else course_id.upper(),
        "generated_at": _now_iso(),
        "sample_size_n": n_ml,
        "random_state": 42,
        "clustering": {
            "algorithm": "PCA(2D) + KMeans(k=3)",
            "silhouette_score": sil_score,
            "pca_explained_variance_pct": [
                round(float(v * 100.0), 1) for v in pca.explained_variance_ratio_
            ],
            "clusters": cluster_rows,
        },
        "predictive_models": {
            "target": "grade_normalized",
            "target_label": "Rendimiento Académico Normalizado (0–10)",
            "validation_strategy": "5-Fold Cross-Validation (shuffle=True, random_state=42)",
            "models": model_metrics,
            "feature_importance": importances,
        },
    }
