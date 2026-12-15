from fastapi.testclient import TestClient
from src.api.main import app

client = TestClient(app)


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert body["corpus"]["total_chunks"] >= 20


def test_ask_in_scope_and_hitl_verify():
    r = client.post("/api/v1/ask", json={"question": "Apa saja enam fardhu wudhu dalam kitab Safinatun Najah?"})
    assert r.status_code == 200
    data = r.json()
    assert data["is_fallback"] is False
    assert len(data["citations"]) >= 1
    assert data["citations"][0]["chunk_id"] == "kitab_safinah_fasal_wudhu_01"

    # Uji verifikasi Human-in-the-Loop
    v = client.post(
        "/api/v1/hitl/verify",
        json={
            "interaction_id": data["interaction_id"],
            "reviewer_name": "Nazwa Kholifah",
            "decision": "verified",
            "notes": "Sesuai teks Safinatun Najah Kitab Thaharah.",
        },
    )
    assert v.status_code == 200
    assert v.json()["verification_status"] == "verified"


def test_ask_out_of_scope_safe_fallback():
    r = client.post("/api/v1/ask", json={"question": "Bagaimana cara menginstal driver kartu grafis NVIDIA di Ubuntu?"})
    assert r.status_code == 200
    data = r.json()
    assert data["is_fallback"] is True
    assert len(data["citations"]) == 0


if __name__ == "__main__":
    test_health()
    test_ask_in_scope_and_hitl_verify()
    test_ask_out_of_scope_safe_fallback()
    print("ALL API INTEGRATION TESTS PASSED!")
