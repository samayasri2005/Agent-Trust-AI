from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_analyze_returns_scores() -> None:
    payload = {
        "name": "Support Swarm",
        "agents": [
            {
                "id": "support",
                "name": "Support Agent",
                "role": "Handles customer requests",
                "accepts_user_input": True,
                "tools": ["crm"],
                "data_access": ["customer pii"],
            }
        ],
        "tools": [
            {
                "id": "crm",
                "name": "CRM",
                "sensitivity": "high",
                "handles_pii": True,
                "permissions": ["read:customers"],
            }
        ],
        "communication_paths": [],
    }

    response = client.post("/api/analyze", json=payload)

    assert response.status_code == 200
    body = response.json()
    assert body["agent_risk_scores"][0]["agent_id"] == "support"
    assert body["findings"]

