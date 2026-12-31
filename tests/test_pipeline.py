import pandas as pd
from src.pipeline import clean_projects, clean_tasks, clean_employees, clean_changes

def test_clean_projects_removes_total_row_and_calculates_metrics():
    raw = pd.DataFrame({
        "Project ID": ("PRJ-001", None),
        "Project Name": ("CRM", None),
        "Start Date": ("2025-01-01", None),
        "End Date": ("2025-06-30", None),
        "Budgeted Cost": (1000, 5000),
        "Actual Cost": (500, 2000),
        "Completion Percentage": (0.5, None)
    })
    cleaned = clean_projects(raw)
    assert len(cleaned) == 1
    assert cleaned.iloc[0]["project_id"] == "PRJ-001"
    assert cleaned.iloc[0]["cost_variance"] == 500
    assert cleaned.iloc[0]["budget_utilization"] == 0.50

def test_clean_tasks_resets_outliers_and_calculates_variance():
    raw = pd.DataFrame({
        "Task ID": ("TSK-101", "TSK-102", None),
        "Start Date": ("2025-01-01", "2025-01-02", None),
        "Due Date": ("2025-01-10", "2025-01-12", None),
        "Task Cost": (-500, 331997000, 0),
        "Estimated Hours": (100, 80, 194.47),
        "Actual Hours": (80, 60, 194.47)
    })
    cleaned = clean_tasks(raw)
    assert len(cleaned) == 2
    assert cleaned.iloc[0]["task_cost"] == 0
    assert cleaned.iloc[1]["task_cost"] == 0
    assert cleaned.iloc[0]["hours_variance"] == 20
    assert cleaned.iloc[1]["hours_variance"] == 20

def test_clean_employees_strips_numbers():
    raw = pd.DataFrame({
        "Employee ID": ("EMP-03", None),
        "Employee Name": ("Alex 4", None),
        "Start Date": ("2025-03-09", None),
        "End Date": ("2025-07-06", None)
    })
    cleaned = clean_employees(raw)
    assert len(cleaned) == 1
    assert cleaned.iloc[0]["employee_name"] == "Alex"

def test_clean_changes_drops_unnamed_columns():
    raw = pd.DataFrame({
        "Change ID": ("CHG-01", None),
        "Request Date": ("2026-02-18", None),
        "Implementation Date": ("2025-03-01", None),
        "Unnamed: 11": (None, None),
        "Unnamed: 12": (None, None)
    })
    cleaned = clean_changes(raw)
    assert len(cleaned) == 1
    assert "unnamed:_11" not in cleaned.columns
    assert "unnamed:_12" not in cleaned.columns
    assert list(cleaned.columns) == ["change_id", "request_date", "implementation_date"]
