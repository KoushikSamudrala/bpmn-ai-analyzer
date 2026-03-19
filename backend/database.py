"""Database setup: SQLAlchemy + PostgreSQL."""
import os
from sqlalchemy import create_engine, Column, String, Float, Integer, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker
from datetime import datetime

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:password@localhost:5432/bpmn_analyzer")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class KPIRecordDB(Base):
    __tablename__ = "kpi_records"

    id = Column(Integer, primary_key=True, index=True)
    process_name = Column(String, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    num_tasks = Column(Integer)
    num_gateways = Column(Integer)
    num_actors = Column(Integer)
    estimated_cycle_time_min = Column(Float)
    sla_compliance_pct = Column(Float)
    bottleneck_task = Column(String, nullable=True)


def init_db():
    """Create all tables."""
    Base.metadata.create_all(bind=engine)


def get_db():
    """Dependency: yields a DB session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
