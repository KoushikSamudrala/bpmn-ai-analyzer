"""FastAPI Application — BPMN AI Analyzer."""
from fastapi import FastAPI, HTTPException, Depends, BackgroundTasks
from fastapi.responses import Response
from sqlalchemy.orm import Session
from loguru import logger
import os

from models import ProcessInputRequest, AnalysisResponse, KPIRecord
from nlp_engine import analyze_process_text
from bpmn_generator import generate_bpmn_xml
from kpi_service import compute_kpis
from database import get_db, init_db, KPIRecordDB

app = FastAPI(
    title="BPMN AI Analyzer",
    description="AI-powered ITSM process analyzer: NLP → BPMN 2.0 XML → KPI Dashboard",
    version="1.0.0",
    contact={"name": "Koushik Samudrala", "url": "https://github.com/KoushikSamudrala"},
)


@app.on_event("startup")
def on_startup():
    """Initialize database on startup."""
    try:
        init_db()
        logger.info("Database initialized.")
    except Exception as e:
        logger.warning(f"DB init skipped (likely no DB in dev): {e}")


@app.get("/health", tags=["System"])
def health_check():
    """Health check endpoint."""
    return {"status": "ok", "service": "bpmn-ai-analyzer", "version": "1.0.0"}


@app.post("/analyze", response_model=AnalysisResponse, tags=["Analysis"])
def analyze_process(
    request: ProcessInputRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):
    """
    **Main endpoint**: Submit a natural language process description.
    Returns structured BPMN elements, KPIs, and BPMN XML.
    """
    logger.info(f"Analyzing process: {request.process_name}")

    # Step 1: NLP extraction
    bpmn_structure = analyze_process_text(request.text, request.process_name)
    if not bpmn_structure.elements:
        raise HTTPException(status_code=422, detail="Could not extract BPMN elements from the provided text.")

    # Step 2: Generate BPMN XML
    xml_content = generate_bpmn_xml(bpmn_structure)
    bpmn_structure.raw_xml = xml_content

    # Step 3: Compute KPIs
    kpis = compute_kpis(bpmn_structure)

    # Step 4: Persist KPIs to DB in background
    background_tasks.add_task(_save_kpi_to_db, kpis, db)

    return AnalysisResponse(
        process_name=request.process_name,
        bpmn_structure=bpmn_structure,
        kpis=kpis,
        bpmn_xml_url=f"/export/bpmn?process_name={request.process_name}",
    )


@app.post("/export/bpmn", tags=["Export"])
def export_bpmn(request: ProcessInputRequest):
    """
    Returns raw BPMN 2.0 XML for the analyzed process.
    Download and open in Camunda Modeler or bpmn.io.
    """
    bpmn_structure = analyze_process_text(request.text, request.process_name)
    xml_content = generate_bpmn_xml(bpmn_structure)
    return Response(
        content=xml_content,
        media_type="application/xml",
        headers={"Content-Disposition": f'attachment; filename="{request.process_name}.bpmn"'},
    )


@app.get("/kpis", tags=["KPIs"])
def get_all_kpis(db: Session = Depends(get_db)):
    """Retrieve all stored KPI records from the database."""
    try:
        records = db.query(KPIRecordDB).order_by(KPIRecordDB.timestamp.desc()).limit(100).all()
        return [{"id": r.id, "process_name": r.process_name, "timestamp": r.timestamp,
                 "num_tasks": r.num_tasks, "sla_compliance_pct": r.sla_compliance_pct,
                 "estimated_cycle_time_min": r.estimated_cycle_time_min,
                 "bottleneck_task": r.bottleneck_task} for r in records]
    except Exception as e:
        logger.warning(f"DB query failed: {e}")
        return []


def _save_kpi_to_db(kpi: KPIRecord, db: Session):
    """Background task: persist KPI record to PostgreSQL."""
    try:
        record = KPIRecordDB(
            process_name=kpi.process_name,
            timestamp=kpi.timestamp,
            num_tasks=kpi.num_tasks,
            num_gateways=kpi.num_gateways,
            num_actors=kpi.num_actors,
            estimated_cycle_time_min=kpi.estimated_cycle_time_min,
            sla_compliance_pct=kpi.sla_compliance_pct,
            bottleneck_task=kpi.bottleneck_task,
        )
        db.add(record)
        db.commit()
        logger.info(f"KPI saved for: {kpi.process_name}")
    except Exception as e:
        logger.error(f"Failed to save KPI: {e}")
