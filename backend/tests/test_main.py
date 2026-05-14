from fastapi.testclient import TestClient

from app.main import app
from app.services.clustering import make_fingerprint
from app.services.privacy import mask_name, normalize_name

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["app"] == "REAL/NOT"


def test_fingerprint_deterministic():
    first = make_fingerprint(None, "Warzone", "BR", "Rebirth", ["Zuno", "Rex"])
    second = make_fingerprint(None, "warzone", "br", "rebirth", ["Rex", "Zuno"])
    assert first == second


def test_name_privacy_helpers():
    assert normalize_name("  Zuno   Fox ") == "zuno fox"
    assert mask_name("Zuno#12345") == "Zuno#12***"


def test_upload_flow_creates_match_room():
    files = [("files", ("dummy.png", b"not really an image", "image/png"))]
    response = client.post("/uploads/analyze", files=files, data={"map_name": "Rebirth", "region": "EU", "user_claimed_names": "Zuno#12345"})
    assert response.status_code == 200
    payload = response.json()
    assert payload["room_code"].startswith("RN-REBIRTH-EU")
    match_id = payload["match"]["id"]
    assert client.get(f"/matches/{match_id}").status_code == 200
    assert client.get(f"/matches/{match_id}/prompt").status_code == 200
