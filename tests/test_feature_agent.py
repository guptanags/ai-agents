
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
    It sends a JSON payload and verifies the response message and the echoed data.
    """
    test_data = {"key": "value", "number": 123, "list_data": [1, 2, 3]}
    response = client.post("/new_api_endpoint", json=test_data)
    
    # Verify the status code
    assert response.status_code == 200
    
    # Verify the response JSON structure and content
    response_json = response.json()
    assert "message" in response_json
    assert response_json["message"] == "New API endpoint received your data"
    
    assert "received_data" in response_json
    assert response_json["received_data"] == test_data

def test_new_api_endpoint_empty_payload():
    """
    Tests the /new_api_endpoint with an empty JSON payload.
    This verifies how the endpoint handles missing or empty data.
    """
    test_data = {}
    response = client.post("/new_api_endpoint", json=test_data)
    
    assert response.status_code == 200
    response_json = response.json()
    assert "message" in response_json
    assert response_json["message"] == "New API endpoint received your data"
    assert "received_data" in response_json
    assert response_json["received_data"] == test_data

def test_new_api_endpoint_invalid_payload_type():
    """
    Tests the /new_api_endpoint with a non-JSON payload.
    FastAPI should handle this by returning a 422 Unprocessable Entity error.
    """
    response = client.post("/new_api_endpoint", data="this is not json")
    
    # Expecting a validation error from FastAPI for incorrect content type or format
    assert response.status_code == 422
    response_json = response.json()
    assert "detail" in response_json
    assert "not a valid JSON" in response_json["detail"][0]["msg"].lower()


