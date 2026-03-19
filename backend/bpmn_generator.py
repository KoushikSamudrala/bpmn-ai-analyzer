"""BPMN Generator: Converts BPMNStructure to valid BPMN 2.0 XML using pm4py."""
import os
import tempfile
from loguru import logger

try:
    import pm4py
    from pm4py.objects.bpmn.obj import BPMN
    from pm4py.objects.bpmn.exporter import exporter as bpmn_exporter
    PM4PY_AVAILABLE = True
except ImportError:
    PM4PY_AVAILABLE = False
    logger.warning("pm4py not available. BPMN XML export disabled.")

from models import BPMNStructure


def generate_bpmn_xml(structure: BPMNStructure) -> str:
    """
    Convert a BPMNStructure to BPMN 2.0 XML string.
    Falls back to manual XML template if pm4py unavailable.
    """
    if PM4PY_AVAILABLE:
        return _generate_with_pm4py(structure)
    return _generate_manual_xml(structure)


def _generate_with_pm4py(structure: BPMNStructure) -> str:
    """Use pm4py to build and export BPMN 2.0 XML."""
    bpmn_graph = BPMN()
    node_map = {}

    for el in structure.elements:
        if el.type == "StartEvent":
            node = BPMN.StartEvent(id=el.id, name=el.name)
        elif el.type == "EndEvent":
            node = BPMN.EndEvent(id=el.id, name=el.name)
        elif el.type == "UserTask":
            node = BPMN.Task(id=el.id, name=el.name)
        elif el.type == "ExclusiveGateway":
            node = BPMN.ExclusiveGateway(id=el.id, name=el.name)
        elif el.type == "SequenceFlow":
            continue  # Handled separately
        else:
            node = BPMN.Task(id=el.id, name=el.name)
        
        bpmn_graph.add_node(node)
        node_map[el.id] = node

    for el in structure.elements:
        if el.type == "SequenceFlow" and el.source and el.target:
            src = node_map.get(el.source)
            tgt = node_map.get(el.target)
            if src and tgt:
                flow = BPMN.SequenceFlow(source=src, target=tgt, id=el.id, name=el.condition or "")
                bpmn_graph.add_flow(flow)

    with tempfile.NamedTemporaryFile(suffix=".bpmn", delete=False, mode="w") as f:
        tmp_path = f.name

    bpmn_exporter.apply(bpmn_graph, tmp_path)
    with open(tmp_path, "r") as f:
        xml_content = f.read()
    os.unlink(tmp_path)
    return xml_content


def _generate_manual_xml(structure: BPMNStructure) -> str:
    """Fallback: generate minimal BPMN 2.0 XML manually."""
    elements_xml = ""
    flows_xml = ""

    for el in structure.elements:
        if el.type == "StartEvent":
            elements_xml += f'      <startEvent id="{el.id}" name="{el.name}" />\n'
        elif el.type == "EndEvent":
            elements_xml += f'      <endEvent id="{el.id}" name="{el.name}" />\n'
        elif el.type == "UserTask":
            elements_xml += f'      <userTask id="{el.id}" name="{el.name}" />\n'
        elif el.type == "ExclusiveGateway":
            elements_xml += f'      <exclusiveGateway id="{el.id}" name="{el.name}" />\n'
        elif el.type == "SequenceFlow":
            cond = f' name="{el.condition}"' if el.condition else ""
            flows_xml += f'      <sequenceFlow id="{el.id}"{cond} sourceRef="{el.source}" targetRef="{el.target}" />\n'

    return f"""<?xml version="1.0" encoding="UTF-8"?>
<definitions xmlns="http://www.omg.org/spec/BPMN/20100524/MODEL"
             xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
             targetNamespace="http://bpmn-ai-analyzer.io">
  <process id="process_1" name="{structure.process_name}" isExecutable="false">
{elements_xml}{flows_xml}  </process>
</definitions>
"""
