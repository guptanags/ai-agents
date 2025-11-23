
import pytest
from fastapi.testclient import TestClient

from core.agent import Agent


@pytest.fixture
def client() -> TestClient:
    """
    Provides a TestClient instance for the Agent application.
    """
    agent = Agent()
    return TestClient(agent.app)


def test_health_check(client: TestClient) -> None:
    """
    Tests the /health endpoint to ensure it returns the expected status.
    """
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
