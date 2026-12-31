import pandas as pd
from src.database import engine

def clean_projects(df: pd.DataFrame) -> pd.DataFrame:
    df = df[df["Project ID"].notna() & df["Project ID"].astype(str).str.startswith("PRJ-")].copy()
    df["Start Date"] = pd.to_datetime(df["Start Date"]).dt.date
    df["End Date"] = pd.to_datetime(df["End Date"]).dt.date
    df["Budgeted Cost"] = pd.to_numeric(df["Budgeted Cost"], errors="coerce").fillna(0)
    df["Actual Cost"] = pd.to_numeric(df["Actual Cost"], errors="coerce").fillna(0)
    df["Completion Percentage"] = pd.to_numeric(df["Completion Percentage"], errors="coerce").fillna(0)
    df["Cost Variance"] = df["Budgeted Cost"] - df["Actual Cost"]
    df["Budget Utilization"] = (df["Actual Cost"] / df["Budgeted Cost"]).round(2)
    df.columns = [c.lower().replace(" ", "_") for c in df.columns]
    return df

def clean_tasks(df: pd.DataFrame) -> pd.DataFrame:
    df = df[df["Task ID"].notna() & df["Task ID"].astype(str).str.startswith("TSK-")].copy()
    df["Start Date"] = pd.to_datetime(df["Start Date"]).dt.date
    df["Due Date"] = pd.to_datetime(df["Due Date"]).dt.date
    df["Task Cost"] = pd.to_numeric(df["Task Cost"], errors="coerce").fillna(0)
    df.loc[df["Task Cost"] < 0, "Task Cost"] = 0
    df.loc[df["Task Cost"] > 10000000, "Task Cost"] = 0
    df["Hours Variance"] = df["Estimated Hours"] - df["Actual Hours"]
    df.columns = [c.lower().replace(" ", "_") for c in df.columns]
    return df

def clean_employees(df: pd.DataFrame) -> pd.DataFrame:
    df = df[df["Employee ID"].notna() & df["Employee ID"].astype(str).str.startswith("EMP-")].copy()
    df["Employee Name"] = df["Employee Name"].astype(str).str.replace(r"\s+\d+$", "", regex=True).str.strip()
    df["Start Date"] = pd.to_datetime(df["Start Date"]).dt.date
    df["End Date"] = pd.to_datetime(df["End Date"]).dt.date
    df.columns = [c.lower().replace(" ", "_") for c in df.columns]
    return df

def clean_changes(df: pd.DataFrame) -> pd.DataFrame:
    df = df.loc[:, ~df.columns.astype(str).str.contains('^Unnamed', case=False, na=False)].copy()
    df = df[df["Change ID"].notna() & df["Change ID"].astype(str).str.startswith("CHG-")].copy()
    df["Request Date"] = pd.to_datetime(df["Request Date"]).dt.date
    df["Implementation Date"] = pd.to_datetime(df["Implementation Date"], errors="coerce").dt.date
    df.columns = [c.lower().replace(" ", "_") for c in df.columns]
    return df

def run_pipeline(projects_df, tasks_df, employees_df, changes_df):
    p_clean = clean_projects(projects_df)
    t_clean = clean_tasks(tasks_df)
    e_clean = clean_employees(employees_df)
    c_clean = clean_changes(changes_df)

    p_clean.to_sql("projects", engine, if_exists="replace", index=False)
    t_clean.to_sql("tasks", engine, if_exists="replace", index=False)
    e_clean.to_sql("employees", engine, if_exists="replace", index=False)
    c_clean.to_sql("change_requests", engine, if_exists="replace", index=False)
    print("Data cleaned and loaded into PostgreSQL successfully!")

def load_from_excel(file_path: str):
    excel_file = pd.ExcelFile(file_path)
    projects_df = tasks_df = employees_df = changes_df = None

    for sheet in excel_file.sheet_names:
        raw = pd.read_excel(file_path, sheet_name=sheet, header=None)
        for idx, row in raw.iterrows():
            vals = [str(v).strip() for v in row.values if pd.notna(v)]
            if "Project ID" in vals and "Budgeted Cost" in vals:
                projects_df = pd.read_excel(file_path, sheet_name=sheet, header=idx)
                break
            elif "Task ID" in vals:
                tasks_df = pd.read_excel(file_path, sheet_name=sheet, header=idx)
                break
            elif "Employee ID" in vals:
                employees_df = pd.read_excel(file_path, sheet_name=sheet, header=idx)
                break
            elif "Change ID" in vals:
                changes_df = pd.read_excel(file_path, sheet_name=sheet, header=idx)
                break

    run_pipeline(projects_df, tasks_df, employees_df, changes_df)

if __name__ == "__main__":
    load_from_excel("data/IT_Project_Management_Data (1).xlsx")
