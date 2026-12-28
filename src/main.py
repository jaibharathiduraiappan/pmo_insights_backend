from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text
from src.database import get_db

app = FastAPI(title="PMO Insights API", description="API to identify IT projects needing PMO attention")

@app.get("/")
def health_check():
    return {"status": "PMO Insights API is running"}

@app.get("/insights/attention-needed")
def get_projects_needing_attention(db: Session = Depends(get_db)):
    query = text("""
        SELECT project_id, project_name, client_name, project_manager, status, 
               remarks, budgeted_cost, actual_cost, completion_percentage
        FROM projects
        WHERE remarks IN ('At risk', 'Delayed')
           OR (status = 'Completed' AND completion_percentage < 1.0)
    """)
    result = db.execute(query).mappings().all()
    return {"count": len(result), "projects": list(result)}

@app.get("/insights/high-burn-projects")
def get_high_burn_projects(db: Session = Depends(get_db)):
    # 75% mela budget selavu aagi, 50% kulla work mudinja projects
    query = text("""
        SELECT project_id, project_name, budgeted_cost, actual_cost, 
               budget_utilization, completion_percentage
        FROM projects
        WHERE budget_utilization > 0.75 AND completion_percentage < 0.50
          AND status NOT IN ('Completed', 'Cancelled')
    """)
    result = db.execute(query).mappings().all()
    return {"count": len(result), "projects": list(result)}

@app.get("/insights/critical-resources-on-leave")
def get_critical_resources_on_leave(db: Session = Depends(get_db)):
    query = text("""
        SELECT employee_id, employee_name, role, project_id, project_name, allocation_percentage
        FROM employees
        WHERE notes = 'Critical' AND availability_status = 'On Leave'
    """)
    result = db.execute(query).mappings().all()
    return {"count": len(result), "at_risk_allocations": list(result)}

@app.get("/insights/blocked-tasks")
def get_blocked_tasks(db: Session = Depends(get_db)):
    query = text("""
        SELECT task_id, project_id, task_name, assigned_to, priority, estimated_hours, actual_hours
        FROM tasks
        WHERE comments = 'Blocked' AND status != 'Completed'
    """)
    result = db.execute(query).mappings().all()
    return {"count": len(result), "blocked_tasks": list(result)}
