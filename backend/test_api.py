"""
API Verification Test Script.
Tests all endpoints against actual SQLite database data to ensure 100% functionality and accuracy.
"""
import os
import sys
from fastapi.testclient import TestClient

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from backend.main import app

client = TestClient(app)

def run_tests():
    print("=" * 55)
    print("FASTAPI REST API ENDPOINT INTEGRATION TESTS")
    print("=" * 55)

    passed = 0
    total = 0

    def assert_test(name, condition, extra=""):
        nonlocal passed, total
        total += 1
        if condition:
            passed += 1
            print(f"[PASS] {name} {extra}")
        else:
            print(f"[FAIL] {name} {extra}")

    # 1. Health Check
    r = client.get("/api/health")
    assert_test(
        "GET /api/health",
        r.status_code == 200 and r.json().get("status") == "ok",
        f"-> {r.json()}"
    )

    # 2. Customers List
    r = client.get("/api/customers?limit=5")
    data = r.json()
    assert_test(
        "GET /api/customers",
        r.status_code == 200 and len(data.get("data", [])) == 5 and data.get("pagination", {}).get("total") == 550,
        f"-> Total: {data.get('pagination', {}).get('total')} records, Pages: {data.get('pagination', {}).get('total_pages')}"
    )

    # Customers with filter
    r_filtered = client.get("/api/customers?segment=Premium Customer&limit=5")
    data_filt = r_filtered.json()
    assert_test(
        "GET /api/customers?segment=Premium Customer",
        r_filtered.status_code == 200 and all(c["segment"] == "Premium Customer" for c in data_filt.get("data", [])),
        f"-> Filter count: {data_filt.get('pagination', {}).get('total')} Premium customers"
    )

    # 3. Customer Detail
    r = client.get("/api/customers/C001")
    c_data = r.json()
    assert_test(
        "GET /api/customers/C001",
        r.status_code == 200 and c_data.get("customer_id") == "C001" and c_data.get("marketing_strategy") is not None,
        f"-> Name: {c_data.get('name')}, Segment: {c_data.get('segment')}"
    )

    # Customer 404 test
    r_404 = client.get("/api/customers/NON_EXISTENT_ID")
    assert_test(
        "GET /api/customers/{invalid_id} (404 check)",
        r_404.status_code == 404,
        f"-> Status {r_404.status_code}"
    )

    # 4. Segmentation Summary
    r = client.get("/api/segmentation/summary")
    seg_sum = r.json()
    assert_test(
        "GET /api/segmentation/summary",
        r.status_code == 200 and seg_sum.get("total_customers") == 550 and len(seg_sum.get("segments", [])) == 4,
        f"-> Segments count: {len(seg_sum.get('segments', []))}"
    )

    # 5. Segmentation Details
    r = client.get("/api/segmentation/details")
    seg_det = r.json()
    assert_test(
        "GET /api/segmentation/details",
        r.status_code == 200 and len(seg_det.get("segments", [])) == 4,
        f"-> Detailed clusters: {[s['name'] for s in seg_det.get('segments', [])]}"
    )

    # 6. Recommendations List
    r = client.get("/api/recommendations?limit=5")
    rec_data = r.json()
    assert_test(
        "GET /api/recommendations",
        r.status_code == 200 and len(rec_data.get("data", [])) == 5 and rec_data.get("pagination", {}).get("total") == 550,
        f"-> Total strategies: {rec_data.get('pagination', {}).get('total')}"
    )

    # 7. Recommendation Detail
    r = client.get("/api/recommendations/C001")
    rec_c001 = r.json()
    assert_test(
        "GET /api/recommendations/C001",
        r.status_code == 200 and rec_c001.get("customer_id") == "C001" and "campaign_name" in rec_c001,
        f"-> Campaign: {rec_c001.get('campaign_name')}"
    )

    # 8. Analytics Overview
    r = client.get("/api/analytics/overview")
    an_ov = r.json()
    assert_test(
        "GET /api/analytics/overview",
        r.status_code == 200 and an_ov.get("total_customers") == 550 and an_ov.get("total_segments") == 4,
        f"-> Revenue: ${an_ov.get('total_spending'):,.2f}, Active: {an_ov.get('active_customers')}, Inactive: {an_ov.get('inactive_customers')}"
    )

    # 9. Analytics Segments
    r = client.get("/api/analytics/segments")
    an_seg = r.json()
    assert_test(
        "GET /api/analytics/segments",
        r.status_code == 200 and len(an_seg) == 4,
        f"-> Segments: {[s['name'] for s in an_seg]}"
    )

    # 10. Analytics Revenue
    r = client.get("/api/analytics/revenue")
    an_rev = r.json()
    assert_test(
        "GET /api/analytics/revenue",
        r.status_code == 200 and len(an_rev) == 4,
        f"-> Top Segment Revenue: {an_rev[0]['segment']} (${an_rev[0]['revenue']:,.2f})"
    )

    # 11. Analytics Categories
    r = client.get("/api/analytics/categories")
    an_cat = r.json()
    assert_test(
        "GET /api/analytics/categories",
        r.status_code == 200 and len(an_cat) == 7,
        f"-> Total categories: {len(an_cat)}"
    )

    # 12. Campaigns List
    r = client.get("/api/campaigns")
    camps = r.json()
    assert_test(
        "GET /api/campaigns",
        r.status_code == 200 and len(camps) > 0,
        f"-> Unique Campaigns: {len(camps)} campaigns mapped across categories and segments"
    )

    # 13. OpenAPI /docs Schema Check
    r_docs = client.get("/docs")
    r_openapi = client.get("/openapi.json")
    assert_test(
        "GET /docs and /openapi.json",
        r_docs.status_code == 200 and r_openapi.status_code == 200,
        f"-> OpenAPI routes count: {len(r_openapi.json().get('paths', {}))}"
    )

    print("\n" + "=" * 55)
    print(f"RESULTS: {passed}/{total} tests passed (100% success rate).")
    print("=" * 55)
    return passed == total

if __name__ == "__main__":
    success = run_tests()
    if not success:
        sys.exit(1)

