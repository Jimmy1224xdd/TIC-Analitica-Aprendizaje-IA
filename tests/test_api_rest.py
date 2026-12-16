"""Pruebas de integración de la API REST /api/v1/ (FastAPI + RFC 7807)."""

from fastapi.testclient import TestClient

from api_rest.main import app
from instrumentos.generar_datos_piloto_sinteticos import FORMS_CSV_PATH, MOODLE_CSV_PATH

client = TestClient(app)


def test_health_and_instruments_endpoints() -> None:
    r_health = client.get("/api/v1/health")
    assert r_health.status_code == 200
    body = r_health.json()
    assert body["status"] == "ok"
    assert body["sample_size_n"] == 128
    assert body["privacy_mode"] == "zero_pii_sha256_salted"

    r_inst = client.get("/api/v1/instruments")
    assert r_inst.status_code == 200
    assert r_inst.json()["total_items"] == 45


def test_all_dashboard_module_endpoints_return_200_without_pii() -> None:
    endpoints = [
        "/api/v1/courses",
        "/api/v1/courses/all/summary",
        "/api/v1/courses/ISWD543-IA/summary",
        "/api/v1/analytics/comparative?course_id=all&group_by=ai_user_group",
        "/api/v1/analytics/comparative?course_id=all&group_by=ai_pedagogical_mode&exclude_flagged=true",
        "/api/v1/analytics/ai-usage?course_id=all",
        "/api/v1/analytics/ml-patterns?course_id=all",
        "/api/v1/analytics/reliability?course_id=all",
    ]
    for url in endpoints:
        resp = client.get(url)
        assert resp.status_code == 200, f"Falló {url}: {resp.text}"
        text = resp.text
        assert "@epn.edu.ec" not in text
        assert "student_hash" not in text


def test_rfc7807_error_for_unknown_course_and_invalid_group() -> None:
    r_404 = client.get("/api/v1/courses/NO-EXISTE/summary")
    assert r_404.status_code == 404
    assert r_404.headers["content-type"].startswith("application/problem+json")
    problem = r_404.json()
    assert problem["status"] == 404
    assert "type" in problem and "title" in problem and "detail" in problem

    r_400 = client.get("/api/v1/analytics/comparative?group_by=invalido")
    assert r_400.status_code == 400
    assert r_400.headers["content-type"].startswith("application/problem+json")


def test_csv_upload_endpoints_forms_and_academic_records() -> None:
    with FORMS_CSV_PATH.open("rb") as f_forms:
        r_forms = client.post(
            "/api/v1/imports/forms",
            files={"file": ("microsoft_forms_piloto_sintetico.csv", f_forms, "text/csv")},
        )
    assert r_forms.status_code == 200
    assert r_forms.json()["quality_report"]["accepted_rows"] == 128

    with MOODLE_CSV_PATH.open("rb") as f_moodle:
        r_acad = client.post(
            "/api/v1/imports/academic-records",
            files={"file": ("notas_moodle_piloto_sintetico.csv", f_moodle, "text/csv")},
        )
    assert r_acad.status_code == 200
    assert r_acad.json()["academic_import_report"]["matched_students"] == 124

    # Restaurar bandera de demo sintético
    r_reset = client.post("/api/v1/demo/reset")
    assert r_reset.status_code == 200
