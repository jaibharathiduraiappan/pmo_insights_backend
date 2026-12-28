import pandas as pd
from src.pipeline import clean_projects, clean_employees

def test_clean_projects_removes_total_row():
    raw = pd.DataFrame({
        "Project ID": ["PRJ-001", None],
        "Project Name": ["CRM", None],
        "Start Date": ["2025-01-01", None],
        "End Date": ["2025-06-30", None],
        "Budgeted Cost":[1000, 5000],
        "Actual Cost":[500, 2000],
        "Completion Percentage": [0.5, None]
    })
    cleaned = clean_projects(raw)
    assert len(cleaned) == 1
    assert cleaned.iloc[0]["cost_variance"] == 500

def test_clean_employees_strips_numbers():
    raw = pd.DataFrame({
        "Employee ID": ["EMP-03"],
        "Employee Name": ["Alex 4"],
        "Start Date": ["2025-03-09"],
        "End Date": ["2025-07-06"]
    })
    cleaned = clean_employees(raw)
    assert cleaned.iloc[0]["employee_name"] == "Alex"
