"""
Database initialization script.
Creates database schema and populates initial customer data from CSV safely.
"""
import os
import sys

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from backend.database import engine, Base
from backend.models import Customer
from data.load_data import load_customers_from_csv


def init_database():
    """
    Initializes the database schema and loads sample customer records.
    Safe to execute multiple times.
    """
    print("[1/2] Creating database tables if they do not exist...")
    Base.metadata.create_all(bind=engine)
    print("Database tables initialized successfully.")

    print("\n[2/2] Ingesting sample customers into SQLite database...")
    csv_path = os.path.join(PROJECT_ROOT, "data", "sample_customers.csv")
    load_customers_from_csv(csv_path)
    print("\nDatabase initialization completed successfully.")


if __name__ == "__main__":
    init_database()

