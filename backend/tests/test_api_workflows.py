"""End-to-end API integration tests covering authentication, persistence, assessments, alerts, optimization, import/export, and PDF."""

from __future__ import annotations

from datetime import datetime, timezone


def _auth_headers(client, email: str, password: str = "StrongPass123!") -> dict[str, str]:
    resp = client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": password, "full_name": "Test User", "language": "en"},
    )
    assert resp.status_code == 201, resp.text
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_system_health_and_catalogs(client):
    h = client.get("/api/v1/health")
    assert h.status_code == 200 and h.json()["status"] == "healthy"

    v = client.get("/api/v1/version")
    assert v.status_code == 200 and v.json()["name"] == "PhysioTrack"

    st = client.get("/api/v1/system/status")
    assert st.status_code == 200 and st.json()["registered_indicators"] >= 20

    refs = client.get("/api/v1/references")
    assert refs.status_code == 200 and len(refs.json()) >= 15

    inds = client.get("/api/v1/indicators")
    assert inds.status_code == 200 and any(i["id"] == "bri" for i in inds.json())


def test_full_clinical_workflow_end_to_end(client):
    headers = _auth_headers(client, "clinical_e2e@example.com")

    # 1. Update personal profile & check immutable history
    p = client.put(
        "/api/v1/profile",
        headers=headers,
        json={
            "date_of_birth": "1980-05-15",
            "biological_sex": "male",
            "gender_identity": "man",
            "height_cm": 180.0,
            "smoking_status": "never",
            "european_risk_region": "low",
            "diabetes_status": "no",
            "prior_cvd_status": "no",
        },
    )
    assert p.status_code == 200 and p.json()["biological_sex"] == "male"
    hist = client.get("/api/v1/profile/history", headers=headers)
    assert hist.status_code == 200 and len(hist.json()) >= 1

    # 2. Record two dated measurements (historical retention check)
    for dt_str, w_val, wc_val in [
        ("2026-01-10T08:00:00Z", 92.0, 102.0),
        ("2026-03-10T08:00:00Z", 88.5, 98.0),
    ]:
        r_w = client.post(
            "/api/v1/measurements",
            headers=headers,
            json={"measurement_type": "weight", "value": w_val, "unit": "kg", "measured_at": dt_str, "source_category": "PERSONAL"},
        )
        assert r_w.status_code == 201
        r_wc = client.post(
            "/api/v1/measurements",
            headers=headers,
            json={"measurement_type": "waist_circumference", "value": wc_val, "unit": "cm", "measured_at": dt_str, "source_category": "PERSONAL"},
        )
        assert r_wc.status_code == 201

    # Blood pressure
    for mtype, val in [("systolic_bp", 136.0), ("diastolic_bp", 86.0), ("resting_heart_rate", 64.0)]:
        r = client.post(
            "/api/v1/measurements",
            headers=headers,
            json={"measurement_type": mtype, "value": val, "unit": "mmHg" if "bp" in mtype else "bpm", "measured_at": "2026-03-10T08:05:00Z"},
        )
        assert r.status_code == 201

    all_w = client.get("/api/v1/measurements?measurement_type=weight", headers=headers)
    assert len(all_w.json()) == 2  # Never overwrote Jan 10 record!

    # 3. Record body composition (RENPHO MorphoScan Base)
    bc = client.post(
        "/api/v1/body-composition",
        headers=headers,
        json={
            "measured_at": "2026-03-10T08:00:00Z",
            "method_type": "renpho_morphoscan_base",
            "origin_kind": "device_estimate",
            "source_category": "DEVICE",
            "total_body_mass_kg": 88.5,
            "body_fat_percentage": 24.0,
            "skeletal_muscle_mass_kg": 37.5,
            "visceral_adipose_estimate": 10.0,
            "visceral_adipose_unit": "proprietary_index",
        },
    )
    assert bc.status_code == 201
    assert bc.json()["fat_mass_kg"] == 21.24

    # 4. Record laboratory results preserving raw units
    labs_to_add = [
        ("glycemic_metabolic", "fasting_glucose", 5.9, "mmol/L", "yes"),
        ("glycemic_metabolic", "hba1c", 5.8, "%", "not_provided"),
        ("glycemic_metabolic", "fasting_insulin", 11.0, "µU/mL", "yes"),
        ("lipid_profile", "total_cholesterol", 5.6, "mmol/L", "yes"),
        ("lipid_profile", "hdl_cholesterol", 1.15, "mmol/L", "yes"),
        ("lipid_profile", "ldl_cholesterol", 3.5, "mmol/L", "yes"),
        ("lipid_profile", "triglycerides", 2.1, "mmol/L", "yes"),
    ]
    for cat, code, val, unit, fast in labs_to_add:
        r = client.post(
            "/api/v1/labs",
            headers=headers,
            json={
                "category": cat,
                "marker_code": code,
                "value": val,
                "unit": unit,
                "collected_at": "2026-03-10T07:30:00Z",
                "fasting_status": fast,
            },
        )
        assert r.status_code == 201

    # 5. Run full scientific assessment
    ass = client.post("/api/v1/assessment/run", headers=headers)
    assert ass.status_code == 200
    body = ass.json()
    assert body["indicator_snapshot"]["bmi"]["calculable"] is True
    assert body["indicator_snapshot"]["whtr"]["calculable"] is True
    assert body["indicator_snapshot"]["bri"]["calculable"] is True
    assert body["indicator_snapshot"]["homa_ir"]["calculable"] is True
    assert body["indicator_snapshot"]["score2"]["calculable"] is True
    # Combined alerts should trigger (central adiposity + TG + BP + dysglycemia)
    assert len(body["combined_findings"]) >= 2

    # 6. Check active alerts, acknowledge & resolve
    active = client.get("/api/v1/alerts/active", headers=headers)
    assert active.status_code == 200 and len(active.json()) >= 1
    first_alert_id = active.json()[0]["id"]
    ack = client.post(f"/api/v1/alerts/{first_alert_id}/acknowledge", headers=headers, json={"note": "Noted for GP visit"})
    assert ack.status_code == 200 and ack.json()["acknowledged_at"] is not None

    # 7. Run Target Optimization
    opt = client.post("/api/v1/optimization/run", headers=headers)
    assert opt.status_code == 200
    assert opt.json()["status"] == "feasible"
    assert opt.json()["weight_range"]["target_min_kg"] > 0
    assert len(opt.json()["pareto_frontier"]) >= 1

    # 8. Exports: JSON, CSV, and Bilingual PDF (EN & FR)
    ej = client.get("/api/v1/export/json", headers=headers)
    assert ej.status_code == 200 and len(ej.json()["measurements"]) >= 4

    ec = client.get("/api/v1/export/csv", headers=headers)
    assert ec.status_code == 200 and "fasting_glucose" in ec.text

    pdf_en = client.get("/api/v1/export/pdf?lang=en", headers=headers)
    assert pdf_en.status_code == 200 and pdf_en.content.startswith(b"%PDF")

    pdf_fr = client.get("/api/v1/export/pdf?lang=fr", headers=headers)
    assert pdf_fr.status_code == 200 and pdf_fr.content.startswith(b"%PDF")

    # 9. RENPHO MorphoScan CSV preview & commit
    renpho_csv = (
        "Time of Measurement,Weight(kg),Body Fat(%),Fat-Free Body Weight(kg),Visceral Fat,Body Water(%),Bone Mass(kg)\n"
        "2026-03-15 08:00:00,87.8,23.5,67.2,10,55.2,3.4\n"
    )
    prev = client.post("/api/v1/import/preview", headers=headers, json={"format_type": "renpho_csv", "content": renpho_csv})
    assert prev.status_code == 200 and prev.json()["counts"]["body_composition"] == 1
    comm = client.post(
        "/api/v1/import/commit",
        headers=headers,
        json={
            "format_type": "renpho_csv",
            "filename": "renpho.csv",
            "measurements": prev.json()["measurements"],
            "body_composition": prev.json()["body_composition"],
            "labs": prev.json()["labs"],
            "warnings": prev.json()["warnings"],
        },
    )
    assert comm.status_code == 200 and comm.json()["records_imported"] == 2

    # 10. Progress summary
    prog = client.get("/api/v1/progress/weight?granularity=monthly", headers=headers)
    assert prog.status_code == 200 and prog.json()["weight"]["count"] >= 2
