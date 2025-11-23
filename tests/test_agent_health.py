```python
from fastapi.testclient import TestClient

from core.agent import Agent


def test_health_check() -> None:
    """
    Test the health check endpoint.
    """
    client = TestClient(Agent().app)
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
```