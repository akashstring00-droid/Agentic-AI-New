from sqlalchemy import Column, String, Integer, Float, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from .database import Base

class Scenario(Base):
    __tablename__ = "scenarios"

    id = Column(String, primary_key=True, index=True)
    name = Column(String, nullable=False)
    description = Column(String)
    category = Column(String)
    nodes = Column(Text)  # JSON-stringified array of nodes
    edges = Column(Text)  # JSON-stringified array of edges

class Workflow(Base):
    __tablename__ = "workflows"

    id = Column(String, primary_key=True, index=True)
    name = Column(String, nullable=False)
    description = Column(String)
    nodes = Column(Text)  # JSON-stringified array of nodes
    edges = Column(Text)  # JSON-stringified array of edges
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class SimulationRun(Base):
    __tablename__ = "simulation_runs"

    id = Column(String, primary_key=True, index=True)
    scenario_id = Column(String, nullable=True)
    workflow_id = Column(String, nullable=True)
    status = Column(String, default="pending")  # pending, running, paused, completed, failed
    success_rate = Column(Float, default=0.0)
    total_cost = Column(Float, default=0.0)
    execution_time = Column(Float, default=0.0)  # total execution duration in seconds
    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)

    logs = relationship("AgentLog", back_populates="simulation_run", cascade="all, delete-orphan")

class AgentLog(Base):
    __tablename__ = "agent_logs"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    simulation_run_id = Column(String, ForeignKey("simulation_runs.id"), nullable=False)
    agent_id = Column(String, nullable=False)
    agent_name = Column(String, nullable=False)
    status = Column(String, default="pending")  # pending, running, completed, failed
    input_data = Column(Text, nullable=True)
    output_data = Column(Text, nullable=True)
    processing_time = Column(Float, default=0.0)
    cost = Column(Float, default=0.0)
    timestamp = Column(DateTime, default=datetime.utcnow)

    simulation_run = relationship("SimulationRun", back_populates="logs")
