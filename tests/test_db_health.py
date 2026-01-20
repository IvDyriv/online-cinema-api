from fastapi.testclient import TestClient

from app.main import app
from app.db import session as db_session


class FakeSession:
    async def execute(self, *_args, **_kwargs):
        return 1


async def override_get_db():
    yield FakeSession()


def test_db_health_check():
    app.dependency_overrides[db_session.get_db] = override_get_db
    client = TestClient(app)
    r = client.get("/health/db")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}
    app.dependency_overrides.clear()
