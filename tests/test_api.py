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
    assert data["count"] == len(data["projects"])
    assert data["count"] > 0
    for idx, proj in enumerate(data["projects"], start=1):
        assert proj["status"] not in ("Completed", "Cancelled")
        assert proj["rank"] == idx
        assert "flag_reason" in proj and len(proj["flag_reason"]) > 0

def test_high_burn_projects_endpoint():
    response = client.get("/insights/high-burn-projects")
    assert response.status_code == 200
    data = response.json()
    assert data["count"] == len(data["projects"])
    for proj in data["projects"]:
        assert proj["budget_utilization"] > 0.75
        assert proj["completion_percentage"] < 0.50

def test_critical_resources_on_leave_endpoint():
    response = client.get("/insights/critical-resources-on-leave")
    assert response.status_code == 200
    data = response.json()
    assert data["count"] == len(data["at_risk_allocations"])
    excluded_projects = {"PRJ-009", "PRJ-028", "PRJ-047", "PRJ-066", "PRJ-087"}
    for res in data["at_risk_allocations"]:
        assert res["project_id"] not in excluded_projects

def test_blocked_tasks_endpoint():
    response = client.get("/insights/blocked-tasks")
    assert response.status_code == 200
    data = response.json()
    assert data["count"] == len(data["blocked_tasks"])
    excluded_projects = {"PRJ-015", "PRJ-033", "PRJ-109"}
    for task in data["blocked_tasks"]:
        assert task["project_id"] not in excluded_projects
