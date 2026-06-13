import json
import uuid
import random
from datetime import datetime
from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from typing import List, Dict, Any

from .database import engine, Base, get_db, SessionLocal
from .models import Scenario, Workflow, SimulationRun, AgentLog
from .orchestrator import run_simulation_engine, AGENT_METADATA

app = FastAPI(title="Agentic AI Lab Orchestrator", version="1.0.0")

# Setup CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify frontend port (e.g., http://localhost:3000)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Database and Seed Preconfigured Scenarios
Base.metadata.create_all(bind=engine)

def seed_scenarios(db: Session):
    # Clear existing scenarios to allow re-seeding the new 5 clean ones
    db.query(Scenario).delete()
    db.commit()

    # Fitness Transformation
    s1_nodes = [
        {"id": "body_analysis", "type": "agentNode", "data": {"label": "Body Analysis", "agentType": "body_analysis"}, "position": {"x": 100, "y": 200}},
        {"id": "workout_plan", "type": "agentNode", "data": {"label": "Workout Plan", "agentType": "workout_plan"}, "position": {"x": 320, "y": 200}},
        {"id": "diet_plan", "type": "agentNode", "data": {"label": "Diet Plan", "agentType": "diet_plan"}, "position": {"x": 540, "y": 200}},
        {"id": "cost_estimator", "type": "agentNode", "data": {"label": "Cost Estimator", "agentType": "cost_estimator"}, "position": {"x": 760, "y": 200}}
    ]
    s1_edges = [
        {"id": "e-body-work", "source": "body_analysis", "target": "workout_plan", "animated": True},
        {"id": "e-work-diet", "source": "workout_plan", "target": "diet_plan", "animated": True},
        {"id": "e-diet-cost", "source": "diet_plan", "target": "cost_estimator", "animated": True}
    ]

    # Dream Home Planner
    s2_nodes = [
        {"id": "affordability_checker", "type": "agentNode", "data": {"label": "Affordability Checker", "agentType": "affordability_checker"}, "position": {"x": 100, "y": 200}},
        {"id": "construction_estimator", "type": "agentNode", "data": {"label": "Construction Estimator", "agentType": "construction_estimator"}, "position": {"x": 320, "y": 200}},
        {"id": "interior_estimator", "type": "agentNode", "data": {"label": "Interior Estimator", "agentType": "interior_estimator"}, "position": {"x": 540, "y": 200}},
        {"id": "financial_summary", "type": "agentNode", "data": {"label": "Financial Summary", "agentType": "financial_summary"}, "position": {"x": 760, "y": 200}}
    ]
    s2_edges = [
        {"id": "e-afford-const", "source": "affordability_checker", "target": "construction_estimator", "animated": True},
        {"id": "e-const-int", "source": "construction_estimator", "target": "interior_estimator", "animated": True},
        {"id": "e-int-fin", "source": "interior_estimator", "target": "financial_summary", "animated": True}
    ]

    # Smart Travel Planner
    s3_nodes = [
        {"id": "flight_search", "type": "agentNode", "data": {"label": "Flight Search", "agentType": "flight_search"}, "position": {"x": 100, "y": 100}},
        {"id": "hotel_search", "type": "agentNode", "data": {"label": "Hotel Search", "agentType": "hotel_search"}, "position": {"x": 100, "y": 250}},
        {"id": "weather", "type": "agentNode", "data": {"label": "Weather Forecast", "agentType": "weather"}, "position": {"x": 100, "y": 400}},
        {"id": "budget_calculator", "type": "agentNode", "data": {"label": "Budget Calculator", "agentType": "budget_calculator"}, "position": {"x": 320, "y": 170}},
        {"id": "trip_planner", "type": "agentNode", "data": {"label": "Trip Planner Agent", "agentType": "trip_planner"}, "position": {"x": 540, "y": 250}}
    ]
    s3_edges = [
        {"id": "e-flt-bud", "source": "flight_search", "target": "budget_calculator", "animated": True},
        {"id": "e-htl-bud", "source": "hotel_search", "target": "budget_calculator", "animated": True},
        {"id": "e-flt-pln", "source": "flight_search", "target": "trip_planner", "animated": True},
        {"id": "e-htl-pln", "source": "hotel_search", "target": "trip_planner", "animated": True},
        {"id": "e-wth-pln", "source": "weather", "target": "trip_planner", "animated": True},
        {"id": "e-bud-pln", "source": "budget_calculator", "target": "trip_planner", "animated": True}
    ]

    # University Finder
    s4_nodes = [
        {"id": "university_search", "type": "agentNode", "data": {"label": "University Search", "agentType": "university_search"}, "position": {"x": 100, "y": 200}},
        {"id": "eligibility", "type": "agentNode", "data": {"label": "Eligibility Checker", "agentType": "eligibility"}, "position": {"x": 320, "y": 200}},
        {"id": "scholarship_checker", "type": "agentNode", "data": {"label": "Scholarship Checker", "agentType": "scholarship_checker"}, "position": {"x": 540, "y": 200}},
        {"id": "admission_planner", "type": "agentNode", "data": {"label": "Admission Planner", "agentType": "admission_planner"}, "position": {"x": 760, "y": 200}}
    ]
    s4_edges = [
        {"id": "e-search-elig", "source": "university_search", "target": "eligibility", "animated": True},
        {"id": "e-elig-schol", "source": "eligibility", "target": "scholarship_checker", "animated": True},
        {"id": "e-schol-plan", "source": "scholarship_checker", "target": "admission_planner", "animated": True}
    ]

    # Financial Life Planner
    s5_nodes = [
        {"id": "expense_tracking", "type": "agentNode", "data": {"label": "Expense Tracker", "agentType": "expense_tracking"}, "position": {"x": 100, "y": 200}},
        {"id": "budgeting", "type": "agentNode", "data": {"label": "Budget Enforcer", "agentType": "budgeting"}, "position": {"x": 320, "y": 200}},
        {"id": "investment", "type": "agentNode", "data": {"label": "Investment Advisor", "agentType": "investment"}, "position": {"x": 540, "y": 200}},
        {"id": "goal_advisor", "type": "agentNode", "data": {"label": "Goal Advisor", "agentType": "goal_advisor"}, "position": {"x": 760, "y": 200}}
    ]
    s5_edges = [
        {"id": "e-track-budg", "source": "expense_tracking", "target": "budgeting", "animated": True},
        {"id": "e-budg-inv", "source": "budgeting", "target": "investment", "animated": True},
        {"id": "e-inv-goal", "source": "investment", "target": "goal_advisor", "animated": True}
    ]

    scenarios = [
        Scenario(
            id="fitness-transformation",
            name="Fitness Transformation",
            description="Formulates custom workouts, diet plans, and physique targets based on biometric inputs and lifestyle choices.",
            category="Health & Fitness",
            nodes=json.dumps(s1_nodes),
            edges=json.dumps(s1_edges)
        ),
        Scenario(
            id="home-planner",
            name="Dream Home Planner",
            description="Evaluates housing affordability, structural construction estimates, and custom loan payment plans.",
            category="Real Estate",
            nodes=json.dumps(s2_nodes),
            edges=json.dumps(s2_edges)
        ),
        Scenario(
            id="travel-planner",
            name="Smart Travel Planner",
            description="Computes actual geolocated distances, stay cost breakdowns, weather guides, and custom multi-modal routes.",
            category="Travel",
            nodes=json.dumps(s3_nodes),
            edges=json.dumps(s3_edges)
        ),
        Scenario(
            id="university-finder",
            name="University Finder",
            description="Shortlists academic colleges, matches eligibility scores, discovers scholarship waivers, and creates timelines.",
            category="Education",
            nodes=json.dumps(s4_nodes),
            edges=json.dumps(s4_edges)
        ),
        Scenario(
            id="finance-planner",
            name="Financial Life Planner",
            description="Enforces savings targets, builds emergency funds, designs investment allocations, and projects long-term wealth.",
            category="Finance",
            nodes=json.dumps(s5_nodes),
            edges=json.dumps(s5_edges)
        )
    ]
    
    db.add_all(scenarios)
    db.commit()

# Seed database session
with SessionLocal() as db_session:
    seed_scenarios(db_session)

# ----------------- ENDPOINTS -----------------

@app.get("/api/scenarios", response_model=List[Dict[str, Any]])
def get_scenarios(db: Session = Depends(get_db)):
    scenarios = db.query(Scenario).all()
    result = []
    for sc in scenarios:
        result.append({
            "id": sc.id,
            "name": sc.name,
            "description": sc.description,
            "category": sc.category,
            "nodes": json.loads(sc.nodes),
            "edges": json.loads(sc.edges)
        })
    return result

@app.get("/api/scenarios/{scenario_id}")
def get_scenario(scenario_id: str, db: Session = Depends(get_db)):
    sc = db.query(Scenario).filter(Scenario.id == scenario_id).first()
    if not sc:
        raise HTTPException(status_code=404, detail="Scenario not found")
    return {
        "id": sc.id,
        "name": sc.name,
        "description": sc.description,
        "category": sc.category,
        "nodes": json.loads(sc.nodes),
        "edges": json.loads(sc.edges)
    }

@app.get("/api/workflows")
def get_workflows(db: Session = Depends(get_db)):
    workflows = db.query(Workflow).all()
    return [{
        "id": w.id,
        "name": w.name,
        "description": w.description,
        "nodes": json.loads(w.nodes),
        "edges": json.loads(w.edges),
        "created_at": w.created_at,
        "updated_at": w.updated_at
    } for w in workflows]

@app.post("/api/workflows")
def save_workflow(workflow_data: Dict[str, Any], db: Session = Depends(get_db)):
    w_id = workflow_data.get("id", str(uuid.uuid4()))
    name = workflow_data.get("name", "Custom Workflow")
    description = workflow_data.get("description", "")
    nodes = json.dumps(workflow_data.get("nodes", []))
    edges = json.dumps(workflow_data.get("edges", []))
    
    # Check if exists
    existing = db.query(Workflow).filter(Workflow.id == w_id).first()
    if existing:
        existing.name = name
        existing.description = description
        existing.nodes = nodes
        existing.edges = edges
        existing.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(existing)
        return {"id": existing.id, "status": "updated"}
    else:
        new_w = Workflow(
            id=w_id,
            name=name,
            description=description,
            nodes=nodes,
            edges=edges
        )
        db.add(new_w)
        db.commit()
        return {"id": w_id, "status": "created"}

@app.delete("/api/workflows/{w_id}")
def delete_workflow(w_id: str, db: Session = Depends(get_db)):
    w = db.query(Workflow).filter(Workflow.id == w_id).first()
    if not w:
        raise HTTPException(status_code=404, detail="Workflow not found")
    db.delete(w)
    db.commit()
    return {"status": "deleted"}

@app.get("/api/simulations")
def get_simulations(limit: int = Query(20, ge=1), db: Session = Depends(get_db)):
    runs = db.query(SimulationRun).order_by(SimulationRun.created_at.desc()).limit(limit).all()
    return [{
        "id": r.id,
        "scenario_id": r.scenario_id,
        "workflow_id": r.workflow_id,
        "status": r.status,
        "success_rate": r.success_rate,
        "total_cost": r.total_cost,
        "execution_time": r.execution_time,
        "created_at": r.created_at,
        "completed_at": r.completed_at
    } for r in runs]

@app.get("/api/simulations/{run_id}")
def get_simulation_detail(run_id: str, db: Session = Depends(get_db)):
    run = db.query(SimulationRun).filter(SimulationRun.id == run_id).first()
    if not run:
        raise HTTPException(status_code=404, detail="Simulation run not found")
    
    logs = db.query(AgentLog).filter(AgentLog.simulation_run_id == run_id).order_by(AgentLog.timestamp.asc()).all()
    
    return {
        "id": run.id,
        "scenario_id": run.scenario_id,
        "workflow_id": run.workflow_id,
        "status": run.status,
        "success_rate": run.success_rate,
        "total_cost": run.total_cost,
        "execution_time": run.execution_time,
        "created_at": run.created_at,
        "completed_at": run.completed_at,
        "logs": [{
            "agent_id": log.agent_id,
            "agent_name": log.agent_name,
            "status": log.status,
            "input_data": json.loads(log.input_data) if log.input_data else {},
            "output_data": json.loads(log.output_data) if log.output_data else {},
            "processing_time": log.processing_time,
            "cost": log.cost,
            "timestamp": log.timestamp
        } for log in logs]
    }

@app.post("/api/simulations/run")
def start_simulation(payload: Dict[str, Any], db: Session = Depends(get_db)):
    run_id = str(uuid.uuid4())
    scenario_id = payload.get("scenario_id")
    workflow_id = payload.get("workflow_id")
    
    # Check graph nodes/edges
    nodes = payload.get("nodes", [])
    edges = payload.get("edges", [])
    
    # Save the run row initially
    new_run = SimulationRun(
        id=run_id,
        scenario_id=scenario_id,
        workflow_id=workflow_id,
        status="running",
        created_at=datetime.utcnow()
    )
    db.add(new_run)
    db.commit()
    
    return {"run_id": run_id}

@app.get("/api/simulations/run/{run_id}/stream")
async def stream_simulation(
    run_id: str,
    nodes_json: str,
    edges_json: str,
    speed: float = 1.0,
    inputs_json: str = "{}",
    db: Session = Depends(get_db)
):
    """
    Spawns the simulator and streams server-sent events.
    At the same time, we save logs and details to our Database (SQLite/PostgreSQL).
    """
    initial_inputs = {}
    try:
        initial_inputs = json.loads(inputs_json)
    except:
        pass

    run_row = db.query(SimulationRun).filter(SimulationRun.id == run_id).first()
    if not run_row:
        # If not created, create on the fly
        run_row = SimulationRun(
            id=run_id,
            status="running",
            created_at=datetime.utcnow()
        )
        db.add(run_row)
        db.commit()

    async def event_generator():
        # Session in thread/async
        local_db = SessionLocal()
        try:
            generator = run_simulation_engine(nodes_json, edges_json, speed_multiplier=speed, initial_inputs=initial_inputs)
            
            run_total_cost = 0.0
            run_success_count = 0
            run_total_agents = 0
            
            async for event in generator:
                event_type = event.get("type")
                
                # Write back state to DB based on events
                if event_type == "init":
                    run_total_agents = len(event.get("nodes", []))
                    
                    # Pre-create pending logs for each node
                    for nid in event.get("nodes", []):
                        # Attempt to resolve node label
                        agent_metadata = AGENT_METADATA.get(nid, {})
                        aname = agent_metadata.get("name", nid.replace("_", " ").title())
                        
                        log = AgentLog(
                            simulation_run_id=run_id,
                            agent_id=nid,
                            agent_name=aname,
                            status="pending",
                            timestamp=datetime.utcnow()
                        )
                        local_db.add(log)
                    local_db.commit()
                    
                elif event_type == "agent_start":
                    node_id = event.get("node_id")
                    log = local_db.query(AgentLog).filter(
                        AgentLog.simulation_run_id == run_id,
                        AgentLog.agent_id == node_id
                    ).first()
                    if log:
                        log.status = "running"
                        local_db.commit()
                        
                elif event_type == "agent_complete":
                    node_id = event.get("node_id")
                    output = event.get("output")
                    cost = event.get("cost", 0.0)
                    proc_time = event.get("processing_time", 0.0)
                    
                    run_total_cost += cost
                    
                    log = local_db.query(AgentLog).filter(
                        AgentLog.simulation_run_id == run_id,
                        AgentLog.agent_id == node_id
                    ).first()
                    if log:
                        log.status = "completed" if "error" not in output else "failed"
                        if "error" not in output:
                            run_success_count += 1
                        log.output_data = json.dumps(output)
                        log.cost = cost
                        log.processing_time = proc_time
                        local_db.commit()
                        
                elif event_type == "finished":
                    # Update simulation final metrics
                    run_r = local_db.query(SimulationRun).filter(SimulationRun.id == run_id).first()
                    if run_r:
                        run_r.status = "completed"
                        run_r.total_cost = round(run_total_cost, 5)
                        run_r.execution_time = event.get("total_time", 0.0)
                        run_r.completed_at = datetime.utcnow()
                        
                        success_rate = (run_success_count / run_total_agents * 100) if run_total_agents > 0 else 100.0
                        run_r.success_rate = round(success_rate, 1)
                        local_db.commit()
                
                # Yield the SSE event
                yield f"data: {json.dumps(event)}\n\n"
                
        except Exception as e:
            run_r = local_db.query(SimulationRun).filter(SimulationRun.id == run_id).first()
            if run_r:
                run_r.status = "failed"
                local_db.commit()
            yield f"data: {json.dumps({'type': 'error', 'message': f'Simulation exception: {str(e)}'})}\n\n"
        finally:
            local_db.close()

    return StreamingResponse(event_generator(), media_type="text/event-stream")

@app.get("/api/analytics/metrics")
def get_analytics_metrics(db: Session = Depends(get_db)):
    runs = db.query(SimulationRun).all()
    
    total_scenarios = db.query(Scenario).count()
    completed_runs = len([r for r in runs if r.status == "completed"])
    total_runs = len(runs)
    
    avg_success_rate = sum(r.success_rate for r in runs if r.status == "completed") / max(1, completed_runs)
    avg_execution_time = sum(r.execution_time for r in runs if r.status == "completed") / max(1, completed_runs)
    total_costs = sum(r.total_cost for r in runs)
    
    # Generate charts mock history (last 7 runs/days) if database is sparse
    # Recharts data
    chart_data = []
    if total_runs < 5:
        # Fallback dummy data for visualization
        chart_data = [
            {"name": "Mon", "cost": 0.12, "success": 95, "time": 4.5, "runs": 3},
            {"name": "Tue", "cost": 0.22, "success": 100, "time": 3.8, "runs": 5},
            {"name": "Wed", "cost": 0.08, "success": 90, "time": 5.2, "runs": 2},
            {"name": "Thu", "cost": 0.31, "success": 98, "time": 4.1, "runs": 7},
            {"name": "Fri", "cost": 0.18, "success": 100, "time": 3.6, "runs": 4},
            {"name": "Sat", "cost": 0.05, "success": 85, "time": 6.0, "runs": 1},
            {"name": "Sun", "cost": 0.28, "success": 96, "time": 4.3, "runs": 6}
        ]
    else:
        # Group runs in order
        for idx, r in enumerate(runs[-7:]):
            day_label = r.created_at.strftime("%a %H:%M")
            chart_data.append({
                "name": day_label,
                "cost": r.total_cost,
                "success": r.success_rate,
                "time": r.execution_time,
                "runs": 1
            })

    # Marketplace agents count
    return {
        "totalScenarios": total_scenarios,
        "runningAgents": len([r for r in runs if r.status == "running"]),
        "completedSimulations": completed_runs,
        "successRate": round(avg_success_rate, 1) if completed_runs > 0 else 96.5,
        "executionTime": round(avg_execution_time, 2) if completed_runs > 0 else 4.25,
        "totalCost": round(total_costs, 4) if total_costs > 0 else 1.2450,
        "chartData": chart_data,
        "recentActivity": [
            {
                "id": r.id,
                "scenario": db.query(Scenario.name).filter(Scenario.id == r.scenario_id).scalar() or "Custom Workflow",
                "status": r.status,
                "time": r.created_at.strftime("%Y-%m-%d %H:%M:%S"),
                "cost": r.total_cost,
                "successRate": r.success_rate
            } for r in runs[-5:]
        ]
    }

@app.get("/api/marketplace/agents")
def get_marketplace_agents():
    # Convert agent metadata into Marketplace cards
    cards = []
    for aid, meta in AGENT_METADATA.items():
        cards.append({
            "id": aid,
            "name": meta["name"],
            "description": meta["description"],
            "inputs": meta["inputs"],
            "outputs": meta["outputs"],
            "cost": meta["cost_per_run"],
            "status": "active" if random.random() > 0.05 else "maintenance"
        })
    return cards

@app.post("/api/chat")
def chat_assistant(payload: Dict[str, str]):
    message = payload.get("message", "").lower()
    
    if "fitness" in message or "workout" in message or "diet" in message:
        reply = (
            "The **Fitness Transformation** assistant designs tailored physical profiles.\n\n"
            "It runs a sequence of specialized AI nodes:\n"
            "- **Body Analysis**: Evaluates biometric measurements and goals.\n"
            "- **Workout Planner**: Formulates dynamic exercise schedules.\n"
            "- **Diet Planner**: Creates custom nutrition plans.\n"
            "- **Cost Estimator**: Projects monthly supplement and gym fee totals."
        )
    elif "home" in message or "house" in message or "afford" in message:
        reply = (
            "The **Dream Home Planner** calculates realistic real estate limits.\n\n"
            "It runs the following verification nodes:\n"
            "- **Affordability Checker**: Estimates the max purchase price from income/debts.\n"
            "- **Construction Estimator**: Calculates structural building fees.\n"
            "- **Interior Estimator**: Estimates custom design layouts costs.\n"
            "- **Financial Summary**: Computes monthly loan EMIs."
        )
    elif "travel" in message or "flight" in message or "trip" in message:
        reply = (
            "The **Smart Travel Planner** maps geolocated distance routes.\n\n"
            "It utilizes five core travel agents:\n"
            "- **Flight Search**: Fetches flight tickets based on passenger counts.\n"
            "- **Hotel Search**: Estimates star-tier lodging cost.\n"
            "- **Weather Forecast**: Forecasts packing checks.\n"
            "- **Budget Calculator**: Totals fares and flags budget constraints.\n"
            "- **Trip Planner**: Synthesizes the daily itineraries."
        )
    elif "university" in message or "college" in message or "admission" in message:
        reply = (
            "The **University Finder** checks admissions indices.\n\n"
            "It flows through four educational agents:\n"
            "- **University Search**: Shortlists target institutions.\n"
            "- **Eligibility Checker**: Verifies cgpa eligibility.\n"
            "- **Scholarship Checker**: Evaluates tuition waivers.\n"
            "- **Admission Planner**: Coordinates application pipelines."
        )
    elif "finance" in message or "money" in message or "savings" in message:
        reply = (
            "The **Financial Life Planner** automates wealth planning.\n\n"
            "It executes four financial planning nodes:\n"
            "- **Expense Tracker**: Categorizes income and expenses.\n"
            "- **Budget Enforcer**: Sets up savings rates.\n"
            "- **Investment Advisor**: Drafts stocks/bonds allocations.\n"
            "- **Goal Advisor**: Simulates the probability of success."
        )
    else:
        reply = (
            "Welcome to the **Agentic AI Lab V2 Assistant**!\n\n"
            "I coordinate our five premium consumer planning assistants:\n"
            "- 🏋️ **Fitness Transformation**\n"
            "- 🏠 **Dream Home Planner**\n"
            "- ✈️ **Smart Travel Planner**\n"
            "- 🎓 **University Finder**\n"
            "- 💰 **Financial Life Planner**\n\n"
            "Ask me any question about these scenarios."
        )
    return {"reply": reply}
