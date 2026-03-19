"""Unit tests for BPMN Generator."""
import sys
import os
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from models import BPMNElement, BPMNStructure
from bpmn_generator import _generate_manual_xml


def test_manual_xml_generation():
    elements = [
        BPMNElement(id="start_1", type="StartEvent", name="Start"),
        BPMNElement(id="task_1", type="UserTask", name="Review Ticket"),
        BPMNElement(id="flow_1", type="SequenceFlow", name="", source="start_1", target="task_1"),
        BPMNElement(id="end_1", type="EndEvent", name="End"),
    ]
    structure = BPMNStructure(process_name="Test", elements=elements)
    xml = _generate_manual_xml(structure)

    assert "<?xml version" in xml
    assert "startEvent" in xml
    assert "userTask" in xml
    assert "sequenceFlow" in xml
    assert "endEvent" in xml
    assert "sourceRef=\"start_1\"" in xml


def test_xml_contains_process_name():
    elements = [BPMNElement(id="start_1", type="StartEvent", name="Start")]
    structure = BPMNStructure(process_name="My ITSM Process", elements=elements)
    xml = _generate_manual_xml(structure)
    assert "My ITSM Process" in xml
