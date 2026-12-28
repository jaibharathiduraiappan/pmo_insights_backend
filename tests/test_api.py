from fastapi.testclient import TestClient
from src.main import app

client = TestClient(app)

def test_health_check():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"status": "PMO Insights API is running"}

def test_attention_needed_endpoint():
    response = client.get("/insights/attention-needed")
    assert response.status_code == 200
    data = response.json()
    assert "count" in data
    assert "projects" in data
