# PMO Insights Backend

A backend data pipeline and REST API built with **Pandas**, **PostgreSQL**, **FastAPI**, and **pytest** to help a Project Management Office (PMO) identify IT projects requiring immediate attention.

## Project Structure
```text
pmo_insights_backend/
├── data/
│   └── IT_Project_Management_Data.xlsx   # Raw input dataset
├── src/
│   ├── database.py                       # PostgreSQL connection & session setup
│   ├── pipeline.py                       # Pandas ETL cleaning & DB loader
│   ├── models.py                         # Pydantic response schemas
│   └── main.py                           # FastAPI endpoints & PMO insights
├── tests/
│   ├── test_pipeline.py                  # Data cleaning unit tests
│   └── test_api.py                       # FastAPI endpoint tests
├── requirements.txt
└── README.md
```

## Key Data Cleaning & PMO Calculations (`src/pipeline.py`)
* **Noise & Summary Removal:** Filters out summary/total rows and non-record rows across Projects, Tasks, Employees, and Change Requests.
* **Standardization:** Normalizes date columns to `YYYY-MM-DD` and strips trailing numeric suffixes from employee names.
* **Anomaly Handling:** Fixes negative and extreme outlier values in task costs.
* **Derived Metrics:** Calculates `cost_variance` (`budgeted_cost - actual_cost`), `budget_utilization`, and `hours_variance`.

## PMO Insights Endpoints (`src/main.py`)
* `GET /` – Health check endpoint.
* `GET /insights/attention-needed` – Lists projects marked `At risk` or `Delayed`, plus status/completion anomalies (e.g., marked `Completed` with `< 100%` progress).
* `GET /insights/high-burn-projects` – Flags active projects that have spent `> 75%` of their budget while completing `< 50%` of work.
* `GET /insights/critical-resources-on-leave` – Identifies `Critical` team members currently `On Leave` who are allocated to active projects.
* `GET /insights/blocked-tasks` – Surfaces incomplete tasks marked as `Blocked`.

## Setup & Execution
1. **Create & activate virtual environment:**
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```
2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
3. **Configure PostgreSQL:**
   Create a database named `pmo_insights` and update your credentials in `src/database.py`.
4. **Run the ETL Pipeline:**
   ```bash
   python -m src.pipeline
   ```
5. **Start the FastAPI Server:**
   ```bash
   uvicorn src.main:app --reload
   ```
   Open `http://localhost:8000/docs` to test endpoints interactively.
6. **Run Tests:**
   ```bash
   python -m pytest
   ```
