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
        SELECT 
            project_id, project_name, client_name, project_manager, status, 
            remarks, budgeted_cost, actual_cost, budget_utilization, completion_percentage,
            CASE 
                WHEN remarks = 'At risk' AND budget_utilization > 0.75 THEN 1
                WHEN remarks = 'At risk' THEN 2
                WHEN remarks = 'Delayed' AND budget_utilization > 0.75 THEN 3
                WHEN remarks = 'Delayed' THEN 4
                ELSE 5
            END AS priority_rank,
            TRIM(BOTH ', ' FROM CONCAT(
                CASE WHEN remarks IN ('At risk', 'Delayed') THEN CONCAT('Status remark: ', remarks, ', ') ELSE '' END,
                CASE WHEN budget_utilization > 0.75 AND completion_percentage < 0.50 THEN 'High budget burn with low completion' ELSE '' END
            )) AS flag_reason
        FROM projects
        WHERE status NOT IN ('Completed', 'Cancelled')
          AND (
              remarks IN ('At risk', 'Delayed')
              OR (budget_utilization > 0.75 AND completion_percentage < 0.50)
          )
        ORDER BY priority_rank ASC, budget_utilization DESC, completion_percentage ASC
    """)
    rows = db.execute(query).mappings().all()
    
    projects = []
    for idx, row in enumerate(rows, start=1):
        proj = dict(row)
        proj["rank"] = idx
        proj.pop("priority_rank", None)
        projects.append(proj)

    return {"count": len(projects), "projects": projects}

@app.get("/insights/high-burn-projects")
def get_high_burn_projects(db: Session = Depends(get_db)):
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
        SELECT e.employee_id, e.employee_name, e.role, e.project_id, e.project_name, e.allocation_percentage
        FROM employees e
        JOIN projects p ON e.project_id = p.project_id
        WHERE e.notes = 'Critical' 
          AND e.availability_status = 'On Leave'
          AND p.status NOT IN ('Completed', 'Cancelled')
    """)
    result = db.execute(query).mappings().all()
    return {"count": len(result), "at_risk_allocations": list(result)}

@app.get("/insights/blocked-tasks")
def get_blocked_tasks(db: Session = Depends(get_db)):
    query = text("""
        SELECT t.task_id, t.project_id, t.task_name, t.assigned_to, t.priority, t.estimated_hours, t.actual_hours
        FROM tasks t
        JOIN projects p ON t.project_id = p.project_id
        WHERE t.comments = 'Blocked' 
          AND t.status != 'Completed'
          AND p.status NOT IN ('Completed', 'Cancelled')
    """)
    result = db.execute(query).mappings().all()
    return {"count": len(result), "blocked_tasks": list(result)}
