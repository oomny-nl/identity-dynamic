from fastapi.testclient import TestClient

from demo import Session, create_api, run
from relations import Relations


def test_scenario():
    run()


def test_client_cannot_assert_access():
    api = create_api(Session(), Relations())
    result = TestClient(api).post("/cases/C-17/write_note", json={"assigned": True})
    assert result.status_code == 403
    assert not api.state.notes
