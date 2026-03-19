from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime


class ProcessInputRequest(BaseModel):
    """Input: raw natural language process description."""
    text: str = Field(
        ...,
        min_length=20,
        example="When a user submits a ticket, the support team reviews it. If critical, it escalates to L2. Otherwise it is resolved directly."
    )
    process_name: Optional[str] = Field(default="ITSM Process", example="Incident Management")
    language: Optional[str] = Field(default="en", example="en")


class BPMNElement(BaseModel):
    """A single BPMN element extracted from text."""
    id: str
    type: str  # StartEvent, EndEvent, UserTask, ExclusiveGateway, SequenceFlow
    name: str
    source: Optional[str] = None   # for SequenceFlow
    target: Optional[str] = None   # for SequenceFlow
    condition: Optional[str] = None  # for gateway branches


class BPMNStructure(BaseModel):
    """Structured BPMN model extracted from text."""
    process_name: str
    elements: List[BPMNElement]
    raw_xml: Optional[str] = None


class KPIRecord(BaseModel):
    """A KPI record to be stored and exported to Power BI."""
    process_name: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    num_tasks: int
    num_gateways: int
    num_actors: int
    estimated_cycle_time_min: float
    sla_compliance_pct: float
    bottleneck_task: Optional[str] = None


class AnalysisResponse(BaseModel):
    """Full API response for /analyze endpoint."""
    process_name: str
    bpmn_structure: BPMNStructure
    kpis: KPIRecord
    bpmn_xml_url: str
    message: str = "Analysis complete"
