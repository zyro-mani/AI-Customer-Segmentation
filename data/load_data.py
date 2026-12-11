"""
Data loading and validation module.
Reads customer CSV, validates records, and safely loads them into SQLite database.
"""
import os
import sys
import pandas as pd
from typing import Tuple, List, Dict, Any

# Ensure project root is in Python path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from backend.database import SessionLocal, engine, Base
from backend.models import Customer


def validate_row(row: pd.Series, row_idx: int) -> Tuple[bool, str, Dict[str, Any]]:
    """
    Validates a single customer record.
    Returns (is_valid, error_message, sanitized_data_dict)
    """
    errors = []

    # customer_id validation
    cid = str(row.get("customer_id", "")).strip()
    if not cid or cid == "nan":
        errors.append("customer_id is required")

    # name validation
    name = str(row.get("name", "")).strip()
    if not name or name == "nan":
        errors.append("name is required")

    # age validation
    try:
        age_val = float(row.get("age"))
        if pd.isna(age_val) or age_val <= 0 or age_val > 120:
            errors.append(f"invalid age: {row.get('age')}")
        else:
            age = int(age_val)
    except (ValueError, TypeError):
        errors.append(f"age must be numeric: {row.get('age')}")
        age = None

    # gender validation
    gender = str(row.get("gender", "Other")).strip()
    if not gender or gender == "nan":
        gender = "Other"

    # income validation
    try:
        income_val = float(row.get("income"))
        if pd.isna(income_val) or income_val < 0:
            errors.append(f"invalid income: {row.get('income')}")
        else:
            income = round(income_val, 2)
    except (ValueError, TypeError):
        errors.append(f"income must be numeric: {row.get('income')}")
        income = None

    # total_spent validation
    try:
        spent_val = float(row.get("total_spent"))
        if pd.isna(spent_val) or spent_val < 0:
            errors.append(f"invalid total_spent: {row.get('total_spent')}")
        else:
            total_spent = round(spent_val, 2)
    except (ValueError, TypeError):
        errors.append(f"total_spent must be numeric: {row.get('total_spent')}")
        total_spent = None

    # purchase_frequency validation
    try:
        freq_val = float(row.get("purchase_frequency"))
        if pd.isna(freq_val) or freq_val < 0:
            errors.append(f"invalid purchase_frequency: {row.get('purchase_frequency')}")
        else:
            purchase_frequency = int(freq_val)
    except (ValueError, TypeError):
        errors.append(f"purchase_frequency must be numeric: {row.get('purchase_frequency')}")
        purchase_frequency = None

    # last_purchase_days validation
    try:
        days_val = float(row.get("last_purchase_days"))
        if pd.isna(days_val) or days_val < 0:
            errors.append(f"invalid last_purchase_days: {row.get('last_purchase_days')}")
        else:
            last_purchase_days = int(days_val)
    except (ValueError, TypeError):
        errors.append(f"last_purchase_days must be numeric: {row.get('last_purchase_days')}")
        last_purchase_days = None

    # favorite_category validation
    category = str(row.get("favorite_category", "")).strip()
    if not category or category == "nan":
        errors.append("favorite_category is required")

    if errors:
        return False, f"Row {row_idx} ({cid or 'UNKNOWN'}): " + "; ".join(errors), {}

    return True, "", {
        "customer_id": cid,
        "name": name,
        "age": age,
        "gender": gender,
        "income": income,
        "total_spent": total_spent,
        "purchase_frequency": purchase_frequency,
        "last_purchase_days": last_purchase_days,
        "favorite_category": category,
        "segment": None  # Initially NULL as specified
    }


def load_customers_from_csv(csv_path: str = None) -> Dict[str, Any]:
    """
    Reads CSV, validates records, and inserts valid records into SQLite database.
    Safe to run repeatedly (avoids duplicate customer IDs).
    """
    if csv_path is None:
        csv_path = os.path.join(PROJECT_ROOT, "data", "sample_customers.csv")

    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"CSV file not found at: {csv_path}")

    # Ensure tables exist
    Base.metadata.create_all(bind=engine)

    df = pd.read_csv(csv_path)
    total_records = len(df)
    valid_records = []
    invalid_records = []

    seen_ids = set()

    for idx, row in df.iterrows():
        is_valid, err_msg, sanitized = validate_row(row, idx + 1)
        if not is_valid:
            invalid_records.append(err_msg)
        else:
            if sanitized["customer_id"] in seen_ids:
                invalid_records.append(f"Row {idx + 1}: Duplicate customer_id '{sanitized['customer_id']}' in CSV file.")
            else:
                seen_ids.add(sanitized["customer_id"])
                valid_records.append(sanitized)

    db = SessionLocal()
    inserted_count = 0
    skipped_existing_count = 0

    try:
        # Query existing customer_ids to prevent duplicates
        existing_cids = {c[0] for c in db.query(Customer.customer_id).all()}

        new_customers = []
        for rec in valid_records:
            if rec["customer_id"] in existing_cids:
                skipped_existing_count += 1
            else:
                new_customers.append(Customer(**rec))

        if new_customers:
            db.bulk_save_objects(new_customers)
            db.commit()
            inserted_count = len(new_customers)

    except Exception as e:
        db.rollback()
        raise e
    finally:
        db.close()

    summary = {
        "total_records": total_records,
        "valid_records": len(valid_records),
        "invalid_records": len(invalid_records),
        "inserted_count": inserted_count,
        "skipped_existing_count": skipped_existing_count,
        "errors": invalid_records
    }

    print("\nCustomer dataset loaded successfully.")
    print("=" * 45)
    print(f"Total records in CSV:        {total_records}")
    print(f"Valid records:               {len(valid_records)}")
    print(f"Invalid records:             {len(invalid_records)}")
    print(f"New database records added:  {inserted_count}")
    print(f"Existing records skipped:    {skipped_existing_count}")
    print("=" * 45)

    if invalid_records:
        print(f"\n[Validation Warnings] ({len(invalid_records)} issues found):")
        for err in invalid_records[:10]:
            print(f" - {err}")
        if len(invalid_records) > 10:
            print(f" ... and {len(invalid_records) - 10} more warnings.")

    return summary


if __name__ == "__main__":
    load_customers_from_csv()

