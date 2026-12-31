from datetime import date
from typing import Optional
from pydantic import BaseModel

class ProjectInsight(BaseModel):
    rank: int
    project_id: str
    project_name: str
    client_name: Optional[str] = None
    project_manager: Optional[str] = None
    status: str
    remarks: Optional[str] = None
    budgeted_cost: float
    actual_cost: float
    budget_utilization: float
    completion_percentage: float
    flag_reason: str

class HighBurnProject(BaseModel):
    project_id: str
    project_name: str
    budgeted_cost: float
    actual_cost: float
    budget_utilization: float
    completion_percentage: float

class ResourceAtRisk(BaseModel):
    employee_id: str
    employee_name: str
    role: str
    project_id: str
    project_name: str
    allocation_percentage: float

class BlockedTask(BaseModel):
    task_id: str
    project_id: str
    task_name: str
    assigned_to: str
    priority: str
    estimated_hours: float
    actual_hours: float
