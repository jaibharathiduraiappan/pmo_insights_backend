# PMO Insights Backend

Backend service that cleans IT Project Management Excel data using **Pandas**, stores it in **PostgreSQL**, exposes PMO decision-support endpoints via **FastAPI**, and validates logic with **pytest**.

## Setup & Run
1. Install dependencies: `pip install -r requirements.txt`
2. Update PostgreSQL credentials in `src/database.py` and create database `pmo_insights`.
3. Run ETL pipeline: `python -m src.pipeline`
4. Start API server: `uvicorn src.main:app --reload` (Docs at `/docs`)
5. Run tests: `python -m pytest`
