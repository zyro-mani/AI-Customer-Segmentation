"""
Phase 8 Automated Verification & Audit Suite.
Validates Campaign Management, Funnel Simulation constraints,
SOSTAC Control Benchmarks, REST APIs, and Database Data Integrity.
"""
import os
import sys

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from fastapi.testclient import TestClient
from backend.main import app
from backend.database import SessionLocal
from backend.models import Customer, MarketingStrategy, Campaign, CampaignPerformance
from backend.services import campaign_service

client = TestClient(app)

results = []

def log(test_name, status, details=""):
    results.append({"test": test_name, "status": status, "details": details})
    mark = "[PASS]" if status else "[FAIL]"
    print(f"{mark} {test_name}: {details}")


def test_phase8():
    print("=" * 65)
    print("PHASE 8: DIGITAL MARKETING CAMPAIGN & CONTROL AUDIT")
    print("=" * 65)

    db = SessionLocal()
    try:
        # 1. Database Integrity Verification (Zero regression)
        cust_count = db.query(Customer).count()
        log("Customers Count Intact", cust_count == 550, f"Expected 550, found {cust_count}")

        strat_count = db.query(MarketingStrategy).count()
        log("Marketing Strategies Count Intact", strat_count == 550, f"Expected 550, found {strat_count}")

        unsegmented = db.query(Customer).filter(Customer.segment == None).count()
        log("Segments Unchanged", unsegmented == 0, f"Unsegmented customers: {unsegmented}")

        # 2. Campaign Seeding & Count
        campaigns = campaign_service.get_campaigns(db)
        log("Campaigns Seeded from Strategies", len(campaigns) >= 28, f"Total campaigns: {len(campaigns)}")

        total_targeted = sum(c["target_customer_count"] for c in campaigns)
        log("Target Customer Audience Coverage", total_targeted >= 550, f"Total targeted audience: {total_targeted}")

        # 3. REST API: GET /api/campaigns
        r_list = client.get("/api/campaigns")
        log("GET /api/campaigns", r_list.status_code == 200 and len(r_list.json()) >= 28, f"Returned {len(r_list.json())} campaigns")

        # 4. REST API: Filtering by Segment & Status & Search
        r_filt_seg = client.get("/api/campaigns?segment=Premium Customer")
        r_filt_stat = client.get("/api/campaigns?status=Active")
        r_search = client.get("/api/campaigns?search=VIP")
        log("Campaign Filtering (Segment, Status, Search)",
            r_filt_seg.status_code == 200 and r_filt_stat.status_code == 200 and r_search.status_code == 200,
            f"Segment matches: {len(r_filt_seg.json())}, Active matches: {len(r_filt_stat.json())}, Search: {len(r_search.json())}")

        # 5. REST API: GET /api/campaigns/stats/overview
        r_stats = client.get("/api/campaigns/stats/overview")
        s_data = r_stats.json()
        valid_stats = (
            r_stats.status_code == 200 and
            s_data.get("total_campaigns") >= 28 and
            s_data.get("total_targeted_customers") >= 550 and
            s_data.get("total_simulated_revenue") > 0
        )
        log("GET /api/campaigns/stats/overview", valid_stats,
            f"Campaigns: {s_data.get('total_campaigns')}, Revenue: ${s_data.get('total_simulated_revenue'):,.2f}, Avg Conv: {s_data.get('average_conversion_rate')}%")

        # 6. REST API: POST /api/campaigns (Campaign Creation)
        new_camp_payload = {
            "campaign_name": "Autumn VIP Concierge Exclusive",
            "target_segment": "Premium Customer",
            "objective": "Accelerate Q4 basket size and lifetime value",
            "strategy": "White-glove personalized luxury drop alerts",
            "marketing_channel": "WhatsApp Marketing",
            "offer": "25% VIP Voucher on Luxury Collections",
            "product_category": "Fashion",
            "marketing_message": "Hello Vijay, your exclusive Autumn VIP collection is now unlocked with 25% savings.",
            "start_date": "2026-10-01",
            "end_date": "2026-10-31",
            "status": "Draft"
        }
        r_create = client.post("/api/campaigns", json=new_camp_payload)
        created_camp = r_create.json()
        log("POST /api/campaigns (Creation)", r_create.status_code == 201 and created_camp.get("target_customer_count") > 0,
            f"Created ID {created_camp.get('id')}, Audience: {created_camp.get('target_customer_count')} buyers")

        test_camp_id = created_camp.get("id")

        # 7. REST API: POST /api/campaigns/{id}/simulate (Funnel Simulation)
        r_sim = client.post(f"/api/campaigns/{test_camp_id}/simulate")
        sim_data = r_sim.json()
        perf = sim_data.get("latest_performance") or {}
        targeted = perf.get("targeted", 0)
        reached = perf.get("reached", 0)
        opened = perf.get("opened", 0)
        clicked = perf.get("clicked", 0)
        converted = perf.get("converted", 0)
        rev = perf.get("revenue", 0.0)

        # 8. Mathematical Bounds & Funnel Constraints Verification:
        # reached <= targeted, opened <= reached, clicked <= opened, converted <= clicked
        funnel_valid = (
            r_sim.status_code == 200 and
            targeted > 0 and
            reached <= targeted and
            opened <= reached and
            clicked <= opened and
            converted <= clicked and
            rev >= 0.0
        )
        log("Funnel Simulation Constraints (reached<=targeted, opened<=reached, clicked<=opened, converted<=clicked)",
            funnel_valid,
            f"Targeted: {targeted} -> Reached: {reached} -> Opened: {opened} -> Clicked: {clicked} -> Converted: {converted} -> Rev: ${rev:,.2f}")

        # 9. KPI Calculation Verification
        kpi_reach = perf.get("reach_rate")
        kpi_open = perf.get("open_rate")
        kpi_ctr = perf.get("ctr")
        kpi_conv = perf.get("conversion_rate")
        expected_reach = round((reached / targeted * 100), 2)
        expected_open = round((opened / reached * 100), 2)
        expected_conv = round((converted / reached * 100), 2)
        kpis_valid = (kpi_reach == expected_reach and kpi_open == expected_open and kpi_conv == expected_conv)
        log("KPI Mathematical Accuracy", kpis_valid,
            f"Reach: {kpi_reach}%, Open: {kpi_open}%, CTR: {kpi_ctr}%, Conv: {kpi_conv}%")

        # 10. SOSTAC Control & Optimization Recommendation
        ctrl = sim_data.get("control") or {}
        ctrl_valid = (
            ctrl.get("primary_kpi") == "Conversion Rate" and
            ctrl.get("status") in ["Excellent", "Good", "Needs Improvement", "Poor"] and
            len(ctrl.get("optimization_recommendation", "")) > 10
        )
        log("SOSTAC Control Status & Optimization Recommendation", ctrl_valid,
            f"Status: '{ctrl.get('status')}', Benchmark: {ctrl.get('benchmark_value')}%, Actual: {ctrl.get('actual_kpi_value')}%, Rec: '{ctrl.get('optimization_recommendation')[:45]}...'")

        # 11. REST API: GET /api/campaigns/{id}/control
        r_ctrl = client.get(f"/api/campaigns/{test_camp_id}/control")
        log("GET /api/campaigns/{id}/control", r_ctrl.status_code == 200 and r_ctrl.json().get("status") in ["Excellent", "Good", "Needs Improvement", "Poor"],
            f"Control endpoint verified: {r_ctrl.json().get('status')}")

        # 12. REST API: GET /api/campaigns/{id}/performance
        r_perf = client.get(f"/api/campaigns/{test_camp_id}/performance")
        log("GET /api/campaigns/{id}/performance", r_perf.status_code == 200 and r_perf.json().get("converted") == converted,
            f"Performance endpoint returned converted: {r_perf.json().get('converted')}")

        # 13. REST API: POST /api/campaigns/{id}/pause
        r_pause = client.post(f"/api/campaigns/{test_camp_id}/pause")
        log("POST /api/campaigns/{id}/pause", r_pause.status_code == 200 and r_pause.json().get("status") == "Paused",
            f"Status updated to: {r_pause.json().get('status')}")

        # 14. REST API: POST /api/campaigns/{id}/complete
        r_comp = client.post(f"/api/campaigns/{test_camp_id}/complete")
        log("POST /api/campaigns/{id}/complete", r_comp.status_code == 200 and r_comp.json().get("status") == "Completed",
            f"Status updated to: {r_comp.json().get('status')}")

        # 15. REST API: 404 Error Handling
        r_404 = client.get("/api/campaigns/999999")
        log("404 Error Handling (Invalid Campaign ID)", r_404.status_code == 404, "Correctly returned 404 Not Found")

        # 16. Final Data Integrity Check
        final_cust_count = db.query(Customer).count()
        final_strat_count = db.query(MarketingStrategy).count()
        integrity_valid = (final_cust_count == 550 and final_strat_count == 550)
        log("Final Database Integrity", integrity_valid,
            f"Customers: {final_cust_count}/550, Strategies: {final_strat_count}/550")

    finally:
        db.close()

    total = len(results)
    passed = sum(1 for r in results if r["status"])
    print("\n" + "=" * 65)
    print(f"AUDIT SUMMARY: {passed}/{total} tests PASSED ({(passed/total)*100:.1f}%)")
    print("=" * 65)

    return passed == total


if __name__ == "__main__":
    success = test_phase8()
    if not success:
        sys.exit(1)

