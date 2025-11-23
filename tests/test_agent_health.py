```python
import pytest
from fastapi.testclient import TestClient
from core.agent import app

# Initialize the TestClient with your FastAPI app instance
client = TestClient(app)

def test_health_check_endpoint():
    """
    Tests the /health endpoint to ensure it returns a 200 status code
    and the expected JSON response.
    """
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

def test_new_api_endpoint():
    """
    Tests the newly created /new_api_endpoint to ensure it functions correctly.
    """
    test_data = {"key": "value", "number": 123}
    response = client.post("/new_api_endpoint", json=test_data)
    assert response.status_code == 200
    assert response.json()["message"] == "New API endpoint received your data"
    assert response.json()["received_data"] == test_data

# To run these tests, you would typically use pytest in your terminal:
# pytest
```