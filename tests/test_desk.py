from fastapi.testclient import TestClient

from desk import create_desk


def test_desk_reads_back_real_writes():
    client = TestClient(create_desk())
    assert client.get("/").status_code == 200
    assert client.post("/step/open").status_code == 422
    client.headers["x-lab"] = "lindevoort"
    assert client.post("/step/unknown").status_code == 422
    assert client.post("/step/write").status_code == 409
    assert client.post("/step/open").json()["opened"]
    assert client.post("/step/delegate").json()["actor"] == "agent-4"
    assert client.post("/step/risk").json()["device"] == "review"
    blocked = client.post("/step/write", json={"allowed": True})
    assert blocked.status_code == 403
    assert blocked.json()["notes"] == 0
    assert client.post("/step/review").json()["device"] == "compliant"
    assert client.post("/step/write").json()["notes"] == 1
    assert not client.post("/step/leave").json()["active"]
    assert client.post("/step/review").status_code == 200
    assert client.post("/step/write").status_code == 403
    assert client.get("/state").json()["notes"] == 1
    assert client.post("/step/reset").json()["notes"] == 0
