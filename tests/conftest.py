import pytest

from app.health import app as health_app


@pytest.fixture
def client():
    health_app.config["TESTING"] = True
    with health_app.test_client() as client:
        yield client
