"""Integration tests for FastAPI endpoints."""
import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))


@patch("main.init_db")
@patch("main.get_db")
def test_health_endpoint(mock_db, mock_init):
    from main import app
    client = TestClient(app)
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


@patch("main.init_db")
@patch("nlp_engine.genai")
def test_analyze_endpoint_mock(mock_genai, mock_init):
    mock_response = MagicMock()
    mock_response.text = '''{
      "elements": [
        {"id": "start_1", "type": "StartEvent", "name": "Start", "source": null, "target": null, "condition": null},
        {"id": "task_1", "type": "UserTask", "name": "Submit Ticket", "source": null, "target": null, "condition": null},
        {"id": "flow_1", "type": "SequenceFlow", "name": "", "source": "start_1", "target": "task_1", "condition": null},
        {"id": "end_1", "type": "EndEvent", "name": "End", "source": null, "target": null, "condition": null}
      ]
    }'''
    mock_genai.GenerativeModel.return_value.generate_content.return_value = mock_response

    from main import app
    client = TestClient(app)
    payload = {
        "text": "User submits a ticket. Support team reviews it and resolves the issue.",
        "process_name": "Incident Management"
    }
    response = client.post("/analyze", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "bpmn_structure" in data
    assert "kpis" in data
