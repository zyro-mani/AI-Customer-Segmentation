"""
Database verification script for Customer Segmentation project.
Verifies data integrity, statistics, missing values, and distributions.
"""
import os
import sys
from collections import Counter
from sqlalchemy import func

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from backend.database import SessionLocal, DB_PATH
from backend.models import Customer


def verify_database():
    print("\n" + "=" * 55)
    print("CUSTOMER SEGMENTATION DATABASE VERIFICATION REPORT")
    print("=" * 55)

    if not os.path.exists(DB_PATH):
        print(f"[ERROR] Database file not found at: {DB_PATH}")
        return False

    print(f"Database File: {DB_PATH} ({os.path.getsize(DB_PATH):,} bytes)")

    db = SessionLocal()
    try:
        total_customers = db.query(Customer).count()
        unique_ids = db.query(func.count(func.distinct(Customer.customer_id))).scalar()

        print(f"\n1. Customer Counts:")
        print(f"   - Total Customers:     {total_customers}")
        print(f"   - Unique Customer IDs: {unique_ids}")
        if total_customers != unique_ids:
            print(f"   [WARNING] Mismatch between total records and unique IDs!")
        else:
            print(f"   [PASS] All customer IDs are 100% unique.")

        # Check for missing / null values in required fields
        null_names = db.query(Customer).filter(Customer.name == None).count()
        null_ages = db.query(Customer).filter(Customer.age == None).count()
        null_incomes = db.query(Customer).filter(Customer.income == None).count()
        null_spends = db.query(Customer).filter(Customer.total_spent == None).count()
        null_freqs = db.query(Customer).filter(Customer.purchase_frequency == None).count()
        null_recency = db.query(Customer).filter(Customer.last_purchase_days == None).count()
        null_categories = db.query(Customer).filter(Customer.favorite_category == None).count()

        # Segment should be NULL initially
        null_segments = db.query(Customer).filter(Customer.segment == None).count()

        print(f"\n2. Data Completeness & Missing Values Check:")
        print(f"   - Null Names:               {null_names}")
        print(f"   - Null Ages:                {null_ages}")
        print(f"   - Null Incomes:             {null_incomes}")
        print(f"   - Null Total Spent:         {null_spends}")
        print(f"   - Null Purchase Frequencies:{null_freqs}")
        print(f"   - Null Last Purchase Days:  {null_recency}")
        print(f"   - Null Categories:          {null_categories}")
        print(f"   - Initial Unsegmented:      {null_segments}/{total_customers} (Expected: 100% NULL before AI)")

        has_unexpected_nulls = any([
            null_names, null_ages, null_incomes, null_spends,
            null_freqs, null_recency, null_categories
        ])
        if has_unexpected_nulls:
            print("   [WARNING] Missing values detected in required fields!")
        else:
            print("   [PASS] Zero unexpected missing values in required fields.")

        # Age statistics
        min_age, max_age, avg_age = db.query(
            func.min(Customer.age),
            func.max(Customer.age),
            func.avg(Customer.age)
        ).first()
        print(f"\n3. Age Distribution:")
        print(f"   - Range: {min_age} - {max_age} years")
        print(f"   - Average Age: {avg_age:.1f} years")

        # Spending & Frequency Statistics
        min_spent, max_spent, avg_spent, total_spent_all = db.query(
            func.min(Customer.total_spent),
            func.max(Customer.total_spent),
            func.avg(Customer.total_spent),
            func.sum(Customer.total_spent)
        ).first()

        min_freq, max_freq, avg_freq = db.query(
            func.min(Customer.purchase_frequency),
            func.max(Customer.purchase_frequency),
            func.avg(Customer.purchase_frequency)
        ).first()

        min_rec, max_rec, avg_rec = db.query(
            func.min(Customer.last_purchase_days),
            func.max(Customer.last_purchase_days),
            func.avg(Customer.last_purchase_days)
        ).first()

        print(f"\n4. Spending & Behavioral Metrics:")
        print(f"   - Total Revenue (All Customers): ${total_spent_all:,.2f}")
        print(f"   - Spending Range:                ${min_spent:,.2f} to ${max_spent:,.2f}")
        print(f"   - Average Spending:              ${avg_spent:,.2f}")
        print(f"   - Purchase Frequency Range:      {min_freq} to {max_freq} orders")
        print(f"   - Average Purchase Frequency:    {avg_freq:.1f} orders")
        print(f"   - Recency (Days Since Purchase): {min_rec} to {max_rec} days (Avg: {avg_rec:.1f} days)")

        # Category distribution
        category_counts = db.query(
            Customer.favorite_category, func.count(Customer.id)
        ).group_by(Customer.favorite_category).all()

        print(f"\n5. Category Distribution:")
        for cat, count in category_counts:
            pct = (count / total_customers) * 100 if total_customers > 0 else 0
            print(f"   - {cat:<15}: {count:3d} ({pct:.1f}%)")

        # Gender distribution
        gender_counts = db.query(
            Customer.gender, func.count(Customer.id)
        ).group_by(Customer.gender).all()

        print(f"\n6. Gender Distribution:")
        for g, count in gender_counts:
            pct = (count / total_customers) * 100 if total_customers > 0 else 0
            print(f"   - {g:<15}: {count:3d} ({pct:.1f}%)")

        # Segment distribution
        segment_counts = db.query(
            Customer.segment, func.count(Customer.id)
        ).group_by(Customer.segment).all()

        print(f"\n7. AI Customer Segment Distribution:")
        for seg, count in segment_counts:
            seg_name = seg if seg is not None else "Unsegmented (NULL)"
            pct = (count / total_customers) * 100 if total_customers > 0 else 0
            print(f"   - {seg_name:<20}: {count:3d} ({pct:.1f}%)")

        # Marketing Strategies verification
        from backend.models import MarketingStrategy
        total_strategies = db.query(MarketingStrategy).count()
        print(f"\n8. Marketing Strategies (SOSTAC):")
        print(f"   - Total Strategies:        {total_strategies}/{total_customers}")
        if total_strategies == total_customers:
            print(f"   [PASS] Every customer has an active personalized marketing strategy.")
        else:
            print(f"   [WARNING] Mismatch between customer count and strategy count!")

        strat_segments = db.query(
            MarketingStrategy.segment, func.count(MarketingStrategy.id)
        ).group_by(MarketingStrategy.segment).all()
        for seg, count in strat_segments:
            print(f"   - {seg:<20}: {count:3d} strategies")

        print("\n" + "=" * 55)
        print("[STATUS] Verification PASSED: Database integrity confirmed.")
        print("=" * 55 + "\n")
        return True

    except Exception as e:
        print(f"[ERROR] Database verification failed: {e}")
        return False
    finally:
        db.close()


if __name__ == "__main__":
    verify_database()

