"""KPI Service: Computes ITSM KPIs from extracted BPMN structure."""
from datetime import datetime
from loguru import logger
from models import BPMNStructure, KPIRecord


# ITSM average task duration assumptions (minutes)
TASK_DURATION_MAP = {
    "UserTask": 15.0,
    "ExclusiveGateway": 2.0,
    "StartEvent": 0.0,
    "EndEvent": 0.0,
    "SequenceFlow": 0.0,
}

SLA_THRESHOLD_MIN = 60.0  # 1 hour SLA target


def compute_kpis(structure: BPMNStructure) -> KPIRecord:
    """Compute ITSM KPIs from a parsed BPMN structure."""
    tasks = [el for el in structure.elements if el.type == "UserTask"]
    gateways = [el for el in structure.elements if el.type == "ExclusiveGateway"]
    actors = _estimate_actors(tasks)

    # Estimated cycle time: sum of all task durations
    cycle_time = sum(TASK_DURATION_MAP.get(el.type, 10.0) for el in structure.elements)

    # SLA compliance: inversely proportional to cycle time vs threshold
    sla_compliance = max(0.0, min(100.0, (SLA_THRESHOLD_MIN / max(cycle_time, 1)) * 100))

    # Bottleneck: task with most incoming sequence flows
    bottleneck = _find_bottleneck(structure)

    kpi = KPIRecord(
        process_name=structure.process_name,
        timestamp=datetime.utcnow(),
        num_tasks=len(tasks),
        num_gateways=len(gateways),
        num_actors=actors,
        estimated_cycle_time_min=round(cycle_time, 2),
        sla_compliance_pct=round(sla_compliance, 2),
        bottleneck_task=bottleneck,
    )
    logger.info(f"KPIs computed: {kpi.model_dump()}")
    return kpi


def _estimate_actors(tasks) -> int:
    """Rough actor count based on task name keywords."""
    actor_keywords = {"user", "team", "agent", "manager", "engineer", "support", "admin", "l2", "l1"}
    actors = set()
    for task in tasks:
        words = task.name.lower().split()
        for word in words:
            if word in actor_keywords:
                actors.add(word)
    return max(1, len(actors))


def _find_bottleneck(structure: BPMNStructure) -> str | None:
    """Find the task with the most incoming flows (potential bottleneck)."""
    incoming_count = {}
    for el in structure.elements:
        if el.type == "SequenceFlow" and el.target:
            incoming_count[el.target] = incoming_count.get(el.target, 0) + 1

    if not incoming_count:
        return None

    bottleneck_id = max(incoming_count, key=incoming_count.get)
    for el in structure.elements:
        if el.id == bottleneck_id:
            return el.name
    return None
