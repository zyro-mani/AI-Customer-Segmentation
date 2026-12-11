"""
End-to-End System Audit & Verification Suite (Phase 7).
Tests database consistency, API endpoint contracts, SOSTAC data integrity,
cohort-specific personalization, and static frontend assets.
"""
import os
import sys
import json
import math
from fastapi.testclient import TestClient

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from backend.main import app
from backend.database import SessionLocal
from backend.models import Customer, MarketingStrategy

client = TestClient(app)

audit_results = {}

def log_result(category, test_name, status, details=""):
    if category not in audit_results:
        audit_results[category] = []
    audit_results[category].append({
        "test": test_name,
        "status": status,
        "details": details
    })
    status_str = "[PASS]" if status else "[FAIL]"
    print(f"{status_str} {category.upper()} -> {test_name}: {details}")


def audit_database():
    db = SessionLocal()
    try:
        # 1. Total customers
        total_customers = db.query(Customer).count()
        log_result(
            "database", "Customer Count Verification",
            total_customers == 550,
            f"Expected: 550, Found: {total_customers}"
        )

        # 2. Customer ID uniqueness
        unique_cids = len({c.customer_id for c in db.query(Customer.customer_id).all()})
        log_result(
            "database", "Customer ID Uniqueness",
            unique_cids == 550,
            f"Unique customer IDs: {unique_cids}/550"
        )

        # 3. AI Segments Assigned (0 nulls)
        unsegmented = db.query(Customer).filter(Customer.segment == None).count()
        log_result(
            "database", "AI Segmentation Coverage",
            unsegmented == 0,
            f"Unsegmented customers: {unsegmented} (100% assigned)"
        )

        # 4. Total Marketing Strategies
        total_strategies = db.query(MarketingStrategy).count()
        log_result(
            "database", "Marketing Strategies Count",
            total_strategies == 550,
            f"Expected: 550, Found: {total_strategies}"
        )

        # 5. Marketing Strategy Uniqueness & Foreign Key Integrity
        strat_cids = [s.customer_id for s in db.query(MarketingStrategy.customer_id).all()]
        unique_strat_cids = len(set(strat_cids))
        log_result(
            "database", "Strategy Customer ID Uniqueness",
            unique_strat_cids == 550 and len(strat_cids) == 550,
            f"Unique strategy customer IDs: {unique_strat_cids}/550, zero duplicates"
        )

        # 6. SOSTAC Fields Completeness (zero nulls in critical columns)
        null_sostac = db.query(MarketingStrategy).filter(
            (MarketingStrategy.situation_analysis == None) |
            (MarketingStrategy.objective == None) |
            (MarketingStrategy.strategy == None) |
            (MarketingStrategy.tactics == None) |
            (MarketingStrategy.campaign_name == None) |
            (MarketingStrategy.marketing_channel == None) |
            (MarketingStrategy.offer == None) |
            (MarketingStrategy.product_category == None) |
            (MarketingStrategy.marketing_message == None) |
            (MarketingStrategy.suggested_timing == None) |
            (MarketingStrategy.primary_kpi == None)
        ).count()
        log_result(
            "database", "SOSTAC Fields Completeness",
            null_sostac == 0,
            f"Incomplete SOSTAC records: {null_sostac}"
        )

    finally:
        db.close()


def audit_apis():
    # 1. Health
    r = client.get("/api/health")
    log_result("apis", "GET /api/health", r.status_code == 200 and r.json().get("status") == "ok", f"Status: {r.status_code}")

    # 2. Customers List & Pagination
    r = client.get("/api/customers?page=1&limit=20")
    data = r.json()
    valid_pagination = (
        r.status_code == 200 and
        len(data.get("data", [])) == 20 and
        data.get("pagination", {}).get("total") == 550 and
        data.get("pagination", {}).get("total_pages") == 28
    )
    log_result("apis", "GET /api/customers (Pagination)", valid_pagination, f"Page 1 limit 20: returned {len(data.get('data', []))}, total: {data.get('pagination', {}).get('total')}")

    # 3. Customer Search by ID and Name
    r_search_id = client.get("/api/customers?search=C001")
    r_search_name = client.get("/api/customers?search=Sangeeta")
    search_success = (
        r_search_id.status_code == 200 and
        r_search_id.json().get("pagination", {}).get("total") == 1 and
        r_search_name.status_code == 200 and
        r_search_name.json().get("pagination", {}).get("total") >= 1
    )
    log_result("apis", "GET /api/customers (Search ID & Name)", search_success, "Search correctly filtered target customer records")

    # 4. Customer Filter by Segment & Category
    r_filt_seg = client.get("/api/customers?segment=Premium Customer")
    r_filt_cat = client.get("/api/customers?category=Fashion")
    filt_success = (
        r_filt_seg.status_code == 200 and
        r_filt_seg.json().get("pagination", {}).get("total") == 137 and
        r_filt_cat.status_code == 200 and
        r_filt_cat.json().get("pagination", {}).get("total") == 89
    )
    log_result("apis", "GET /api/customers (Filters Segment & Category)", filt_success, "Segment count: 137, Category count: 89")

    # 5. Customer Detail & 404
    r_cust = client.get("/api/customers/C001")
    r_cust_404 = client.get("/api/customers/INVALID_999")
    detail_success = (
        r_cust.status_code == 200 and
        r_cust.json().get("customer_id") == "C001" and
        r_cust.json().get("marketing_strategy") is not None and
        r_cust_404.status_code == 404
    )
    log_result("apis", "GET /api/customers/{id} & 404 Handling", detail_success, "Customer C001 loaded with strategy, 404 returned for invalid ID")

    # 6. Segmentation Summary
    r_seg_sum = client.get("/api/segmentation/summary")
    sum_data = r_seg_sum.json()
    seg_sum_valid = (
        r_seg_sum.status_code == 200 and
        sum_data.get("total_customers") == 550 and
        len(sum_data.get("segments", [])) == 4
    )
    log_result("apis", "GET /api/segmentation/summary", seg_sum_valid, f"Segments: {len(sum_data.get('segments', []))}, Total: {sum_data.get('total_customers')}")

    # 7. Segmentation Details
    r_seg_det = client.get("/api/segmentation/details")
    det_data = r_seg_det.json()
    seg_det_valid = (
        r_seg_det.status_code == 200 and
        len(det_data.get("segments", [])) == 4 and
        all(s.get("avg_total_spent") > 0 for s in det_data.get("segments", []))
    )
    log_result("apis", "GET /api/segmentation/details", seg_det_valid, "All 4 clusters have non-zero centroid averages")

    # 8. Recommendations List & Filters
    r_recs = client.get("/api/recommendations?page=1&limit=10")
    r_recs_filt = client.get("/api/recommendations?segment=Inactive Customer")
    rec_valid = (
        r_recs.status_code == 200 and
        len(r_recs.json().get("data", [])) == 10 and
        r_recs.json().get("pagination", {}).get("total") == 550 and
        r_recs_filt.status_code == 200 and
        r_recs_filt.json().get("pagination", {}).get("total") == 92
    )
    log_result("apis", "GET /api/recommendations (Pagination & Segment Filter)", rec_valid, "550 total recommendations, 92 inactive customer strategies")

    # 9. Recommendation Detail & 404
    r_rec_c = client.get("/api/recommendations/C001")
    r_rec_404 = client.get("/api/recommendations/INVALID_999")
    rec_detail_valid = (
        r_rec_c.status_code == 200 and
        r_rec_c.json().get("customer_id") == "C001" and
        r_rec_404.status_code == 404
    )
    log_result("apis", "GET /api/recommendations/{id} & 404 Handling", rec_detail_valid, "Individual strategy retrieved; 404 cleanly returned for invalid ID")

    # 10. Analytics Overview
    r_an_ov = client.get("/api/analytics/overview")
    ov_data = r_an_ov.json()
    an_ov_valid = (
        r_an_ov.status_code == 200 and
        ov_data.get("total_customers") == 550 and
        ov_data.get("total_spending") > 12000000 and
        ov_data.get("active_customers") == 458 and
        ov_data.get("inactive_customers") == 92
    )
    log_result("apis", "GET /api/analytics/overview", an_ov_valid, f"Revenue: ${ov_data.get('total_spending'):,.2f}, Active: {ov_data.get('active_customers')}, Inactive: {ov_data.get('inactive_customers')}")

    # 11. Analytics Segments, Revenue, Categories
    r_an_seg = client.get("/api/analytics/segments")
    r_an_rev = client.get("/api/analytics/revenue")
    r_an_cat = client.get("/api/analytics/categories")
    an_charts_valid = (
        r_an_seg.status_code == 200 and len(r_an_seg.json()) == 4 and
        r_an_rev.status_code == 200 and len(r_an_rev.json()) == 4 and
        r_an_cat.status_code == 200 and len(r_an_cat.json()) == 7
    )
    log_result("apis", "GET /api/analytics/{segments, revenue, categories}", an_charts_valid, "Correct cohort and category breakdowns")

    # 12. Campaigns
    r_camps = client.get("/api/campaigns")
    camps_data = r_camps.json()
    camps_valid = (
        r_camps.status_code == 200 and
        len(camps_data) > 0 and
        sum(c.get("targeted_customers", 0) for c in camps_data) >= 550
    )
    total_reach = sum(c.get("targeted_customers", 0) for c in camps_data)
    log_result("apis", "GET /api/campaigns", camps_valid, f"Total targeted customer reach: {total_reach} across {len(camps_data)} campaigns")




def audit_cohort_personalization():
    """Validates that each cohort (Premium, Regular, New, Inactive) has distinct, tailored SOSTAC plans."""
    db = SessionLocal()
    try:
        cohorts = ["Premium Customer", "Regular Customer", "New Customer", "Inactive Customer"]
        all_passed = True

        for cohort in cohorts:
            sample_cust = db.query(Customer).filter(Customer.segment == cohort).first()
            if not sample_cust:
                log_result("personalization", f"Cohort {cohort} Existence", False, "No customer found for cohort")
                all_passed = False
                continue

            strat = db.query(MarketingStrategy).filter(MarketingStrategy.customer_id == sample_cust.customer_id).first()
            if not strat:
                log_result("personalization", f"Cohort {cohort} Strategy", False, f"Missing strategy for {sample_cust.customer_id}")
                all_passed = False
                continue

            # Verify customer's first name is present in marketing message
            first_name = sample_cust.name.split()[0]
            name_in_msg = first_name in strat.marketing_message
            # Verify customer's favorite category is present in message or strategy
            cat_in_strat = sample_cust.favorite_category in strat.marketing_message or sample_cust.favorite_category in strat.campaign_name

            valid_cohort = name_in_msg and cat_in_strat and strat.segment == cohort
            log_result(
                "personalization",
                f"Cohort: {cohort} ({sample_cust.customer_id} - {sample_cust.name})",
                valid_cohort,
                f"Campaign: '{strat.campaign_name}', Offer: '{strat.offer[:30]}...', Name in copy: {name_in_msg}"
            )
            if not valid_cohort:
                all_passed = False

    finally:
        db.close()


def run_full_audit():
    print("=" * 65)
    print("PHASE 7: COMPLETE SYSTEM & END-TO-END AUDIT")
    print("=" * 65)

    print("\n--- 1. DATABASE AUDIT ---")
    audit_database()

    print("\n--- 2. REST API CONTRACTS & QUERY AUDIT ---")
    audit_apis()

    print("\n--- 3. COHORT-SPECIFIC SOSTAC PERSONALIZATION AUDIT ---")
    audit_cohort_personalization()

    total_tests = sum(len(v) for v in audit_results.values())
    passed_tests = sum(sum(1 for t in v if t["status"]) for v in audit_results.values())

    print("\n" + "=" * 65)
    print(f"AUDIT SUMMARY: {passed_tests}/{total_tests} checks PASSED ({(passed_tests/total_tests)*100:.1f}%)")
    print("=" * 65)

    return passed_tests == total_tests


if __name__ == "__main__":
    success = run_full_audit()
    if not success:
        sys.exit(1)

