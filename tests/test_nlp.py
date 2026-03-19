"""Unit tests for the NLP Engine."""
import pytest
from unittest.mock import patch, MagicMock
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from models import BPMNElement, BPMNStructure


SAMPLE_TEXT = """When a user submits a ticket, the support team reviews it.
If critical, it escalates to L2. Otherwise it is resolved directly."""


def test_bpmn_element_model():
    el = BPMNElement(id="start_1", type="StartEvent", name="Start")
    assert el.id == "start_1"
    assert el.type == "StartEvent"


def test_bpmn_structure_model():
    elements = [
        BPMNElement(id="start_1", type="StartEvent", name="Start"),
        BPMNElement(id="task_1", type="UserTask", name="Submit Ticket"),
        BPMNElement(id="end_1", type="EndEvent", name="End"),
    ]
    structure = BPMNStructure(process_name="Test Process", elements=elements)
    assert len(structure.elements) == 3
    assert structure.process_name == "Test Process"


@patch("nlp_engine.genai")
def test_extract_with_gemini_mock(mock_genai):
    """Test Gemini extraction with mocked API response."""
    mock_response = MagicMock()
    mock_response.text = '''{
      "elements": [
        {"id": "start_1", "type": "StartEvent", "name": "Start", "source": null, "target": null, "condition": null},
        {"id": "task_1", "type": "UserTask", "name": "Submit Ticket", "source": null, "target": null, "condition": null},
        {"id": "end_1", "type": "EndEvent", "name": "End", "source": null, "target": null, "condition": null}
      ]
    }'''
    mock_genai.GenerativeModel.return_value.generate_content.return_value = mock_response

    from nlp_engine import extract_with_gemini
    elements = extract_with_gemini(SAMPLE_TEXT)
    assert len(elements) == 3
    assert elements[0].type == "StartEvent"
    assert elements[1].type == "UserTask"
