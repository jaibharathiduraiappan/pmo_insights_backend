import pandas as pd
from src.database import engine

def clean_projects(df: pd.DataFrame) -> pd.DataFrame:
    # Summary rows & invalid IDs remove panrathu
    df = df[df["Project ID"].notna() & df["Project ID"].str.startswith("PRJ-")].copy()
    
    # Dates clean panrathu
    df["Start Date"] = pd.to_datetime(df["Start Date"]).dt.date
    df["End Date"] = pd.to_datetime(df["End Date"]).dt.date
    
    # Numeric columns clean panrathu
    df["Budgeted Cost"] = pd.to_numeric(df["Budgeted Cost"], errors="coerce").fillna(0)
    df["Actual Cost"] = pd.to_numeric(df["Actual Cost"], errors="coerce").fillna(0)
    df["Completion Percentage"] = pd.to_numeric(df["Completion Percentage"], errors="coerce").fillna(0)
    
    # PMO Calculations (New derived columns)
    df["Cost Variance"] = df["Budgeted Cost"] - df["Actual Cost"]
    df["Budget Utilization"] = (df["Actual Cost"] / df["Budgeted Cost"]).round(2)
    
    # Column names-ai database friendly snake_case-kku maathurathu
    df.columns = [c.lower().replace(" ", "_") for c in df.columns]
    return df

def clean_tasks(df: pd.DataFrame) -> pd.DataFrame:
    df = df[df["Task ID"].notna() & df["Task ID"].str.startswith("TSK-")].copy()
    df["Start Date"] = pd.to_datetime(df["Start Date"]).dt.date
    df["Due Date"] = pd.to_datetime(df["Due Date"]).dt.date
    
    # Negative or outlier cost fix panrathu
    df["Task Cost"] = pd.to_numeric(df["Task Cost"], errors="coerce").fillna(0)
    df.loc[df["Task Cost"] < 0, "Task Cost"] = 0
    df.loc[df["Task Cost"] > 10000000, "Task Cost"] = 0  # Outlier TSK-230 fix
    
    df["Hours Variance"] = df["Estimated Hours"] - df["Actual Hours"]
    df.columns = [c.lower().replace(" ", "_") for c in df.columns]
    return df

def clean_employees(df: pd.DataFrame) -> pd.DataFrame:
    df = df[df["Employee ID"].notna() & df["Employee ID"].str.startswith("EMP-")].copy()
    # "Alex 4" -> "Alex" nu trailing numbers clean panrathu
    df["Employee Name"] = df["Employee Name"].str.replace(r"\s+\d+$", "", regex=True).str.strip()
    df["Start Date"] = pd.to_datetime(df["Start Date"]).dt.date
    df["End Date"] = pd.to_datetime(df["End Date"]).dt.date
    df.columns = [c.lower().replace(" ", "_") for c in df.columns]
    return df

def clean_changes(df: pd.DataFrame) -> pd.DataFrame:
    df = df[df["Change ID"].notna() & df["Change ID"].str.startswith("CHG-")].copy()
    df["Request Date"] = pd.to_datetime(df["Request Date"]).dt.date
    df["Implementation Date"] = pd.to_datetime(df["Implementation Date"], errors="coerce").dt.date
    df.columns = [c.lower().replace(" ", "_") for c in df.columns]
    return df

def run_pipeline(projects_df, tasks_df, employees_df, changes_df):
    p_clean = clean_projects(projects_df)
    t_clean = clean_tasks(tasks_df)
    e_clean = clean_employees(employees_df)
    c_clean = clean_changes(changes_df)

    # PostgreSQL-la save panrathu
    p_clean.to_sql("projects", engine, if_exists="replace", index=False)
    t_clean.to_sql("tasks", engine, if_exists="replace", index=False)
    e_clean.to_sql("employees", engine, if_exists="replace", index=False)
    c_clean.to_sql("change_requests", engine, if_exists="replace", index=False)
    print("Data cleaned and loaded into PostgreSQL successfully!")
