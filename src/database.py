from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# Ungal local postgres username, password kudunga
DATABASE_URL = "postgresql+psycopg2://postgres:2815@localhost:5432/pmo_insights"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
