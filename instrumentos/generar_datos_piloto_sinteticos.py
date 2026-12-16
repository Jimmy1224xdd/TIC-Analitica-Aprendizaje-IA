"""Generador determinista de datos sintéticos piloto (EPN 2026-B).

IMPORTANTE:
- Todos los correos y calificaciones generados aquí son 100 % FICTICIOS para
  pruebas unitarias, validación del pipeline ETL y demostraciones del prototipo.
- Incluye casos deliberados de control de calidad (rechazo de consentimiento,
  correo no institucional, duplicados, straight-lining y respuestas apresuradas)
  para demostrar la doble barrera ética y de calidad del Componente A.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pandas as pd

OUTPUT_DIR = Path(__file__).resolve().parent / "datos_sinteticos"
FORMS_CSV_PATH = OUTPUT_DIR / "microsoft_forms_piloto_sintetico.csv"
MOODLE_CSV_PATH = OUTPUT_DIR / "notas_moodle_piloto_sintetico.csv"

COURSES = [
    ("ISWD543-IA", "Inteligencia Artificial y Ciencia de Datos (Piloto 2026-B)"),
    ("ISWD613-WEB", "Aplicaciones Web y Arquitectura de Software (Piloto 2026-B)"),
]

SEMESTERS = ["5.º–6.º", "7.º–8.º", "9.º–10.º"]
TOOLS_POOL = [
    "ChatGPT (OpenAI)",
    "GitHub Copilot",
    "Google Gemini",
    "Claude (Anthropic)",
    "DeepSeek",
    "Perplexity",
]
TASKS_POOL = [
    "Explicar conceptos difíciles",
    "Depurar errores o entender código",
    "Redactar, resumir o mejorar textos",
    "Preparar exámenes o cuestionarios de práctica",
    "Generar soluciones completas de tareas/proyectos",
]

LIKERT_SUBSCALES = {
    "DEP": ["DEP_01", "DEP_02", "DEP_03", "DEP_04"],
    "MSLQ_INT": ["MSLQ_INT_01", "MSLQ_INT_02", "MSLQ_INT_03"],
    "MSLQ_EXT": ["MSLQ_EXT_01", "MSLQ_EXT_02", "MSLQ_EXT_03"],
    "MSLQ_TV": ["MSLQ_TV_01", "MSLQ_TV_02", "MSLQ_TV_03", "MSLQ_TV_04"],
    "MSLQ_SE": ["MSLQ_SE_01", "MSLQ_SE_02", "MSLQ_SE_03", "MSLQ_SE_04"],
    "MSLQ_MSR": ["MSLQ_MSR_01", "MSLQ_MSR_02", "MSLQ_MSR_03", "MSLQ_MSR_04"],
    "MSLQ_ER": ["MSLQ_ER_01", "MSLQ_ER_02", "MSLQ_ER_03"],
    "IMI_INT": ["IMI_INT_01", "IMI_INT_02", "IMI_INT_03", "IMI_INT_04"],
    "IMI_CMP": ["IMI_CMP_01", "IMI_CMP_02", "IMI_CMP_03"],
    "IMI_AUT": ["IMI_AUT_01", "IMI_AUT_02", "IMI_AUT_03"],
    "IMI_PRS": ["IMI_PRS_01", "IMI_PRS_02", "IMI_PRS_03"],
}

REVERSE_ITEMS = {
    "DEP_02",
    "MSLQ_MSR_04",
    "MSLQ_ER_03",
    "IMI_INT_03",
    "IMI_AUT_03",
    "IMI_PRS_03",
}


def _likert_items(
    rng: np.random.Generator, codes: list[str], latent_mean: float, noise_sd: float = 0.65
) -> dict[str, int]:
    """Genera ítems Likert 1-7 coherentes internamente, invirtiendo los ítems (R)."""
    values: dict[str, int] = {}
    for code in codes:
        val = int(np.clip(np.round(rng.normal(latent_mean, noise_sd)), 1, 7))
        if code in REVERSE_ITEMS:
            val = 8 - val
        values[code] = val
    return values


def generate_synthetic_pilot(
    n_valid_students: int = 128, seed: int = 2026
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Genera los datasets sintéticos de Microsoft Forms y Moodle."""
    rng = np.random.default_rng(seed)
    base_time = datetime(2026, 11, 18, 14, 0, 0, tzinfo=timezone.utc)

    forms_rows: list[dict[str, object]] = []
    moodle_rows: list[dict[str, object]] = []

    # Perfiles latentes pedagógicos realistas (con base en Deng et al., 2025)
    # 0: sin_ia (28%), 1: exploratorio (18%), 2: asistido (34%), 3: automatizado (20%)
    modes = ["ninguno", "exploratorio", "asistido", "automatizado"]
    mode_probs = [0.28, 0.18, 0.34, 0.20]

    for idx in range(1, n_valid_students + 1):
        course_code, course_name = COURSES[0 if idx <= n_valid_students // 2 else 1]
        email = f"estudiante.demo{idx:03d}@epn.edu.ec"
        semester = str(rng.choice(SEMESTERS, p=[0.30, 0.45, 0.25]))
        mode = str(rng.choice(modes, p=mode_probs))

        if mode == "ninguno":
            ia_freq = 0
            tools = "Ninguna"
            access_tier = "No utilizo IA generativa"
            tasks = "No utilizo IA generativa"
            dep_mu = 1.6 + rng.normal(0, 0.3)
            se_mu = 4.65 + rng.normal(0, 0.55)
            msr_mu = 4.85 + rng.normal(0, 0.55)
            er_mu = 4.90 + rng.normal(0, 0.55)
            int_mu = 4.60 + rng.normal(0, 0.60)
            ext_mu = 5.10 + rng.normal(0, 0.60)
            tv_mu = 5.05 + rng.normal(0, 0.55)
            imi_int_mu = 4.55 + rng.normal(0, 0.60)
            imi_cmp_mu = 4.60 + rng.normal(0, 0.55)
            imi_aut_mu = 4.80 + rng.normal(0, 0.55)
            imi_prs_mu = 4.35 + rng.normal(0, 0.65)
            grade_base = 7.42
        elif mode == "exploratorio":
            ia_freq = int(rng.choice([1, 2], p=[0.45, 0.55]))
            tools = ";".join(rng.choice(TOOLS_POOL[:4], size=int(rng.integers(1, 3)), replace=False))
            access_tier = str(rng.choice(["Solo versiones gratuitas", "Suscripción paga o licencia educativa"], p=[0.78, 0.22]))
            tasks = ";".join(rng.choice(TASKS_POOL[:4], size=int(rng.integers(1, 3)), replace=False))
            dep_mu = 2.6 + rng.normal(0, 0.45)
            se_mu = 5.15 + rng.normal(0, 0.50)
            msr_mu = 5.15 + rng.normal(0, 0.50)
            er_mu = 5.10 + rng.normal(0, 0.50)
            int_mu = 5.10 + rng.normal(0, 0.55)
            ext_mu = 5.00 + rng.normal(0, 0.60)
            tv_mu = 5.35 + rng.normal(0, 0.50)
            imi_int_mu = 5.05 + rng.normal(0, 0.55)
            imi_cmp_mu = 5.05 + rng.normal(0, 0.50)
            imi_aut_mu = 5.20 + rng.normal(0, 0.50)
            imi_prs_mu = 3.85 + rng.normal(0, 0.65)
            grade_base = 7.95
        elif mode == "asistido":
            ia_freq = int(rng.choice([2, 3, 4], p=[0.25, 0.50, 0.25]))
            tools = ";".join(rng.choice(TOOLS_POOL, size=int(rng.integers(2, 4)), replace=False))
            access_tier = str(rng.choice(["Solo versiones gratuitas", "Suscripción paga o licencia educativa"], p=[0.52, 0.48]))
            tasks = ";".join(rng.choice(TASKS_POOL[:4], size=int(rng.integers(2, 4)), replace=False))
            dep_mu = 3.1 + rng.normal(0, 0.50)
            se_mu = 5.75 + rng.normal(0, 0.45)
            msr_mu = 5.55 + rng.normal(0, 0.50)
            er_mu = 5.45 + rng.normal(0, 0.50)
            int_mu = 5.55 + rng.normal(0, 0.50)
            ext_mu = 5.20 + rng.normal(0, 0.55)
            tv_mu = 5.80 + rng.normal(0, 0.45)
            imi_int_mu = 5.60 + rng.normal(0, 0.50)
            imi_cmp_mu = 5.65 + rng.normal(0, 0.45)
            imi_aut_mu = 5.50 + rng.normal(0, 0.50)
            imi_prs_mu = 3.40 + rng.normal(0, 0.60)
            grade_base = 8.48
        else:  # automatizado
            ia_freq = int(rng.choice([3, 4], p=[0.40, 0.60]))
            tools = ";".join(rng.choice(TOOLS_POOL, size=int(rng.integers(2, 4)), replace=False))
            access_tier = str(rng.choice(["Solo versiones gratuitas", "Suscripción paga o licencia educativa"], p=[0.58, 0.42]))
            selected_tasks = list(rng.choice(TASKS_POOL[:4], size=int(rng.integers(1, 3)), replace=False))
            selected_tasks.append("Generar soluciones completas de tareas/proyectos")
            tasks = ";".join(selected_tasks)
            dep_mu = 5.55 + rng.normal(0, 0.50)
            se_mu = 4.95 + rng.normal(0, 0.55)
            msr_mu = 3.85 + rng.normal(0, 0.55)
            er_mu = 4.05 + rng.normal(0, 0.55)
            int_mu = 4.45 + rng.normal(0, 0.55)
            ext_mu = 5.85 + rng.normal(0, 0.50)
            tv_mu = 4.75 + rng.normal(0, 0.55)
            imi_int_mu = 4.65 + rng.normal(0, 0.55)
            imi_cmp_mu = 4.85 + rng.normal(0, 0.55)
            imi_aut_mu = 4.25 + rng.normal(0, 0.55)
            imi_prs_mu = 4.65 + rng.normal(0, 0.65)
            grade_base = 7.62

        # Crear 2 registros con respuesta apresurada (SPEEDING_RESPONSE) y 2 con straight-lining
        duration_sec = int(rng.integers(240, 620))
        if idx in (15, 88):
            duration_sec = int(rng.integers(38, 72))

        start_dt = base_time + timedelta(minutes=idx * 5)
        end_dt = start_dt + timedelta(seconds=duration_sec)

        row: dict[str, object] = {
            "ID": idx,
            "Hora de inicio": start_dt.isoformat(),
            "Hora de finalización": end_dt.isoformat(),
            "Correo electrónico": email,
            "CONSENT_01": "Sí, acepto participar voluntariamente",
            "CTX_01": course_code,
            "CTX_01_NAME": course_name,
            "CTX_02": semester,
            "IA_01": ia_freq,
            "IA_02": tools,
            "IA_03": access_tier,
            "IA_04": tasks,
            "IA_05": mode,
        }

        if idx in (32, 104):
            # Caso intencional de straight-lining en MSLQ e IMI
            for items in LIKERT_SUBSCALES.values():
                for code in items:
                    row[code] = 4
        else:
            row.update(_likert_items(rng, LIKERT_SUBSCALES["DEP"], dep_mu))
            row.update(_likert_items(rng, LIKERT_SUBSCALES["MSLQ_INT"], int_mu))
            row.update(_likert_items(rng, LIKERT_SUBSCALES["MSLQ_EXT"], ext_mu))
            row.update(_likert_items(rng, LIKERT_SUBSCALES["MSLQ_TV"], tv_mu))
            row.update(_likert_items(rng, LIKERT_SUBSCALES["MSLQ_SE"], se_mu))
            row.update(_likert_items(rng, LIKERT_SUBSCALES["MSLQ_MSR"], msr_mu))
            row.update(_likert_items(rng, LIKERT_SUBSCALES["MSLQ_ER"], er_mu))
            row.update(_likert_items(rng, LIKERT_SUBSCALES["IMI_INT"], imi_int_mu))
            row.update(_likert_items(rng, LIKERT_SUBSCALES["IMI_CMP"], imi_cmp_mu))
            row.update(_likert_items(rng, LIKERT_SUBSCALES["IMI_AUT"], imi_aut_mu))
            row.update(_likert_items(rng, LIKERT_SUBSCALES["IMI_PRS"], imi_prs_mu))

        forms_rows.append(row)

        # Calificación académica coherente con autoeficacia, autorregulación y dependencia
        grade_raw = (
            grade_base
            + 0.24 * (se_mu - 5.0)
            + 0.22 * (msr_mu - 4.8)
            - 0.16 * (dep_mu - 3.2)
            + rng.normal(0, 0.58)
        )
        grade_10 = float(np.round(np.clip(grade_raw, 4.2, 10.0), 2))
        attendance = float(np.round(np.clip(rng.normal(89.0 + (grade_10 - 7.5) * 2.2, 6.0), 62.0, 100.0), 1))

        # 4 estudiantes no tienen aún nota final cargada (para demostrar métrica de cruce real)
        if idx not in (21, 55, 93, 120):
            moodle_rows.append(
                {
                    "Correo electrónico": email,
                    "course_code": course_code,
                    "course_name": course_name,
                    "term": "2026-B",
                    "assessment_name": "Promedio Bimestral Consolidado",
                    "raw_score": grade_10,
                    "max_score": 10.0,
                    "attendance_rate": attendance,
                }
            )

    # Casos de control ético y de calidad deliberados
    extra_id = n_valid_students + 1
    # 3 rechazos de consentimiento (NO_CONSENT)
    for k in range(3):
        c_code, c_name = COURSES[k % 2]
        t0 = base_time + timedelta(minutes=(extra_id + k) * 5)
        forms_rows.append(
            {
                "ID": extra_id + k,
                "Hora de inicio": t0.isoformat(),
                "Hora de finalización": (t0 + timedelta(seconds=25)).isoformat(),
                "Correo electrónico": f"estudiante.rechazo{k+1}@epn.edu.ec",
                "CONSENT_01": "No acepto participar",
                "CTX_01": c_code,
                "CTX_01_NAME": c_name,
            }
        )
    extra_id += 3

    # 2 correos externos no institucionales (INVALID_INSTITUTIONAL_ID)
    for k in range(2):
        c_code, c_name = COURSES[k % 2]
        t0 = base_time + timedelta(minutes=(extra_id + k) * 5)
        invalid_row = dict(forms_rows[k])
        invalid_row["ID"] = extra_id + k
        invalid_row["Correo electrónico"] = f"usuario.externo{k+1}@gmail.com"
        invalid_row["Hora de inicio"] = t0.isoformat()
        invalid_row["Hora de finalización"] = (t0 + timedelta(seconds=310)).isoformat()
        forms_rows.append(invalid_row)
    extra_id += 2

    # 3 respuestas duplicadas (DUPLICATE_SUBMISSION) que simulan reenvío posterior
    for k in range(3):
        dup = dict(forms_rows[k])
        dup["ID"] = extra_id + k
        prev_end = datetime.fromisoformat(str(dup["Hora de finalización"]))
        dup["Hora de inicio"] = (prev_end + timedelta(hours=2)).isoformat()
        dup["Hora de finalización"] = (prev_end + timedelta(hours=2, minutes=6)).isoformat()
        forms_rows.append(dup)

    forms_df = pd.DataFrame(forms_rows)
    moodle_df = pd.DataFrame(moodle_rows)
    return forms_df, moodle_df


def write_synthetic_pilot_files(n_valid_students: int = 128, seed: int = 2026) -> tuple[Path, Path]:
    """Genera y guarda los CSV sintéticos en instrumentos/datos_sinteticos/."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    forms_df, moodle_df = generate_synthetic_pilot(n_valid_students=n_valid_students, seed=seed)
    forms_df.to_csv(FORMS_CSV_PATH, index=False, encoding="utf-8-sig")
    moodle_df.to_csv(MOODLE_CSV_PATH, index=False, encoding="utf-8-sig")
    return FORMS_CSV_PATH, MOODLE_CSV_PATH


if __name__ == "__main__":
    f_path, m_path = write_synthetic_pilot_files()
    print(f"Generado Forms sintético: {f_path}")
    print(f"Generado Moodle sintético: {m_path}")
