"""
Campaign Service Layer (Phase 8).
Manages campaign lifecycle, dynamic seeding from marketing strategies,
realistic digital marketing simulation obeying funnel constraints,
KPI calculations, and SOSTAC Control benchmarking & optimization insights.
"""
import random
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import func

from backend.models import Customer, MarketingStrategy, Campaign, CampaignPerformance

SUPPORTED_CHANNELS = [
    "Email Marketing",
    "WhatsApp Marketing",
    "Social Media Marketing",
    "Push Notifications"
]

BENCHMARKS = {
    "Email Marketing": {
        "reach_rate": 95.0,
        "open_rate": 35.0,
        "ctr": 12.0,
        "conversion_rate": 10.0
    },
    "WhatsApp Marketing": {
        "reach_rate": 98.0,
        "open_rate": 80.0,
        "ctr": 25.0,
        "conversion_rate": 16.0
    },
    "Push Notifications": {
        "reach_rate": 92.0,
        "open_rate": 45.0,
        "ctr": 18.0,
        "conversion_rate": 11.0
    },
    "Social Media Marketing": {
        "reach_rate": 90.0,
        "open_rate": 50.0,
        "ctr": 20.0,
        "conversion_rate": 9.0
    }
}

SEGMENT_AOV = {
    "Premium Customer": 1550.0,
    "Regular Customer": 550.0,
    "New Customer": 220.0,
    "Inactive Customer": 320.0
}


def map_strategy_channel(strategy_channel: str) -> str:
    """Maps free-text strategy channels into standard Phase 8 marketing channels."""
    lower = strategy_channel.lower()
    if "whatsapp" in lower:
        return "WhatsApp Marketing"
    elif "push" in lower:
        return "Push Notifications"
    elif "social" in lower or "ad" in lower:
        return "Social Media Marketing"
    else:
        return "Email Marketing"


def calculate_campaign_kpis(perf: Optional[CampaignPerformance]) -> Dict[str, float]:
    """
    Computes all standard digital marketing KPIs.
    Handles division by zero safely.
    """
    if not perf:
        return {
            "reach_rate": 0.0,
            "open_rate": 0.0,
            "ctr": 0.0,
            "conversion_rate": 0.0,
            "revenue": 0.0,
            "avg_revenue_per_conversion": 0.0
        }

    targeted = perf.targeted or 0
    reached = perf.reached or 0
    opened = perf.opened or 0
    clicked = perf.clicked or 0
    converted = perf.converted or 0
    revenue = perf.revenue or 0.0

    reach_rate = round((reached / targeted * 100.0), 2) if targeted > 0 else 0.0
    open_rate = round((opened / reached * 100.0), 2) if reached > 0 else 0.0
    ctr = round((clicked / reached * 100.0), 2) if reached > 0 else 0.0
    conversion_rate = round((converted / reached * 100.0), 2) if reached > 0 else 0.0
    avg_rev = round((revenue / converted), 2) if converted > 0 else 0.0

    return {
        "reach_rate": reach_rate,
        "open_rate": open_rate,
        "ctr": ctr,
        "conversion_rate": conversion_rate,
        "revenue": round(revenue, 2),
        "avg_revenue_per_conversion": avg_rev
    }


def evaluate_sostac_control(campaign: Campaign, perf: Optional[CampaignPerformance]) -> Dict[str, Any]:
    """
    Evaluates the 'Control' stage of the SOSTAC framework.
    Compares simulated metrics against industry benchmarks and generates
    rule-based explainable optimization recommendations.
    """
    channel = campaign.marketing_channel if campaign.marketing_channel in BENCHMARKS else "Email Marketing"
    benchmarks = BENCHMARKS[channel]

    primary_kpi = "Conversion Rate"
    secondary_kpis = "Open Rate, CTR, Revenue"

    if not perf or perf.reached == 0:
        return {
            "primary_kpi": primary_kpi,
            "secondary_kpis": secondary_kpis,
            "actual_kpi_value": 0.0,
            "benchmark_value": benchmarks["conversion_rate"],
            "status": "Pending Simulation",
            "optimization_recommendation": "Campaign has not been executed yet. Run simulation to collect initial funnel metrics."
        }

    kpis = calculate_campaign_kpis(perf)
    actual_conv = kpis["conversion_rate"]
    benchmark_conv = benchmarks["conversion_rate"]

    ratio = actual_conv / benchmark_conv if benchmark_conv > 0 else 1.0

    if ratio >= 1.25:
        status = "Excellent"
    elif ratio >= 0.95:
        status = "Good"
    elif ratio >= 0.70:
        status = "Needs Improvement"
    else:
        status = "Poor"

    # Rule-based explainable optimization recommendation
    if kpis["open_rate"] < (benchmarks["open_rate"] * 0.85):
        recommendation = "Low open rate detected. Improve subject line clarity, optimize send time for customer time zones, and A/B test sender name."
    elif kpis["ctr"] < (benchmarks["ctr"] * 0.85):
        recommendation = "Click-through rate is below benchmark. Strengthen the primary call-to-action button, enhance visual assets, and improve offer relevance."
    elif actual_conv < (benchmark_conv * 0.85):
        if campaign.target_segment == "Inactive Customer":
            recommendation = "Reactivation rate is subdued. Target recently inactive customers (<60 days) first and test higher-value win-back incentives."
        else:
            recommendation = "Conversion rate needs improvement. Simplify checkout flow, reduce friction, and introduce time-limited urgency on the voucher deadline."
    elif status == "Excellent" or actual_conv >= 15.0:
        recommendation = "Campaign performance is outstanding and exceeds benchmark. Consider scaling this campaign to lookalike cohorts and increasing channel budget."
    else:
        recommendation = "Campaign is meeting performance benchmarks. Continue monitoring frequency and refine category personalization."

    return {
        "primary_kpi": primary_kpi,
        "secondary_kpis": secondary_kpis,
        "actual_kpi_value": actual_conv,
        "benchmark_value": benchmark_conv,
        "status": status,
        "optimization_recommendation": recommendation
    }


def simulate_campaign_funnel(campaign: Campaign, targeted_count: int) -> Dict[str, Any]:
    """
    Executes a realistic academic simulation of a digital marketing campaign funnel.
    Strictly guarantees logical funnel constraints:
        reached <= targeted
        opened <= reached
        clicked <= opened
        converted <= clicked
    """
    if targeted_count <= 0:
        return {
            "targeted": 0,
            "reached": 0,
            "opened": 0,
            "clicked": 0,
            "converted": 0,
            "revenue": 0.0
        }

    channel = campaign.marketing_channel
    segment = campaign.target_segment

    # 1. Reach simulation (Deliverability)
    if channel == "WhatsApp Marketing":
        reach_pct = random.uniform(0.96, 0.99)
    elif channel == "Push Notifications":
        reach_pct = random.uniform(0.90, 0.95)
    elif channel == "Social Media Marketing":
        reach_pct = random.uniform(0.88, 0.94)
    else: # Email
        reach_pct = random.uniform(0.92, 0.97)

    reached = min(targeted_count, max(1, int(round(targeted_count * reach_pct))))

    # 2. Open / View simulation
    if channel == "WhatsApp Marketing":
        open_pct = random.uniform(0.75, 0.92)
    elif channel == "Push Notifications":
        open_pct = random.uniform(0.40, 0.58)
    elif channel == "Social Media Marketing":
        open_pct = random.uniform(0.45, 0.62)
    else: # Email
        open_pct = random.uniform(0.32, 0.48)

    opened = min(reached, max(1, int(round(reached * open_pct))))

    # 3. Click simulation
    click_pct = random.uniform(0.20, 0.38)
    clicked = min(opened, max(1, int(round(opened * click_pct))))

    # 4. Conversion simulation
    if segment == "Premium Customer":
        conv_pct = random.uniform(0.20, 0.38)
    elif segment == "Regular Customer":
        conv_pct = random.uniform(0.15, 0.30)
    elif segment == "New Customer":
        conv_pct = random.uniform(0.12, 0.25)
    else: # Inactive
        conv_pct = random.uniform(0.08, 0.20)

    converted = min(clicked, max(1, int(round(clicked * conv_pct))))

    # 5. Revenue simulation based on segment order value
    base_aov = SEGMENT_AOV.get(segment, 500.0)
    # add realistic random variance (+- 15%)
    simulated_aov = base_aov * random.uniform(0.88, 1.15)
    revenue = round(converted * simulated_aov, 2)

    return {
        "targeted": targeted_count,
        "reached": reached,
        "opened": opened,
        "clicked": clicked,
        "converted": converted,
        "revenue": revenue
    }


def seed_campaigns_from_strategies(db: Session):
    """
    Inspects existing Phase 4 marketing strategy records and creates
    coherent campaign records with dynamically calculated customer counts.
    Ensures idempotency.
    """
    existing_count = db.query(Campaign).count()
    if existing_count > 0:
        return

    # Query distinct campaign blueprints from Phase 4 marketing strategies
    grouped = (
        db.query(
            MarketingStrategy.campaign_name,
            MarketingStrategy.segment,
            MarketingStrategy.marketing_channel,
            MarketingStrategy.offer,
            MarketingStrategy.product_category,
            MarketingStrategy.objective,
            MarketingStrategy.strategy,
            func.min(MarketingStrategy.marketing_message).label("marketing_message"),
            func.count(MarketingStrategy.id).label("target_count")
        )
        .group_by(
            MarketingStrategy.campaign_name,
            MarketingStrategy.segment,
            MarketingStrategy.marketing_channel,
            MarketingStrategy.offer,
            MarketingStrategy.product_category,
            MarketingStrategy.objective,
            MarketingStrategy.strategy
        )
        .order_by(MarketingStrategy.segment, MarketingStrategy.product_category)
        .all()
    )

    statuses = ["Active", "Completed", "Active", "Scheduled", "Draft", "Active", "Completed"]

    for idx, row in enumerate(grouped):
        channel = map_strategy_channel(row.marketing_channel)
        status = statuses[idx % len(statuses)]

        if status == "Completed":
            start_date = "2026-08-01"
            end_date = "2026-08-31"
        elif status == "Active":
            start_date = "2026-09-01"
            end_date = "2026-09-30"
        elif status == "Scheduled":
            start_date = "2026-10-01"
            end_date = "2026-10-31"
        else:
            start_date = "2026-11-01"
            end_date = "2026-11-30"

        campaign = Campaign(
            campaign_name=row.campaign_name,
            target_segment=row.segment,
            objective=row.objective,
            strategy=row.strategy,
            marketing_channel=channel,
            offer=row.offer,
            product_category=row.product_category,
            marketing_message=row.marketing_message,
            target_customer_count=row.target_count,
            status=status,
            start_date=start_date,
            end_date=end_date
        )
        db.add(campaign)
        db.flush()

        # If Active or Completed, pre-seed a realistic simulation record
        if status in ["Active", "Completed"]:
            funnel = simulate_campaign_funnel(campaign, row.target_count)
            perf = CampaignPerformance(
                campaign_id=campaign.id,
                targeted=funnel["targeted"],
                reached=funnel["reached"],
                opened=funnel["opened"],
                clicked=funnel["clicked"],
                converted=funnel["converted"],
                revenue=funnel["revenue"]
            )
            db.add(perf)

    db.commit()


def get_campaigns(
    db: Session,
    segment: Optional[str] = None,
    status: Optional[str] = None,
    search: Optional[str] = None
) -> List[Dict[str, Any]]:
    """Retrieves campaigns with optional filters, attached latest performance, and KPIs."""
    seed_campaigns_from_strategies(db)

    query = db.query(Campaign)

    if segment:
        query = query.filter(Campaign.target_segment == segment)
    if status:
        query = query.filter(Campaign.status == status)
    if search:
        term = f"%{search}%"
        query = query.filter(
            (Campaign.campaign_name.ilike(term)) |
            (Campaign.product_category.ilike(term)) |
            (Campaign.offer.ilike(term))
        )

    campaigns = query.order_by(Campaign.id.asc()).all()

    result = []
    for c in campaigns:
        latest_perf = db.query(CampaignPerformance).filter(
            CampaignPerformance.campaign_id == c.id
        ).order_by(CampaignPerformance.id.desc()).first()

        kpis = calculate_campaign_kpis(latest_perf)
        control = evaluate_sostac_control(c, latest_perf)

        perf_data = None
        if latest_perf:
            perf_data = {
                "id": latest_perf.id,
                "campaign_id": latest_perf.campaign_id,
                "targeted": latest_perf.targeted,
                "reached": latest_perf.reached,
                "opened": latest_perf.opened,
                "clicked": latest_perf.clicked,
                "converted": latest_perf.converted,
                "revenue": latest_perf.revenue,
                "reach_rate": kpis["reach_rate"],
                "open_rate": kpis["open_rate"],
                "ctr": kpis["ctr"],
                "conversion_rate": kpis["conversion_rate"],
                "avg_revenue_per_conversion": kpis["avg_revenue_per_conversion"],
                "created_at": latest_perf.created_at.isoformat() if latest_perf.created_at else None
            }

        result.append({
            "id": c.id,
            "campaign_name": c.campaign_name,
            "target_segment": c.target_segment,
            "objective": c.objective,
            "strategy": c.strategy,
            "marketing_channel": c.marketing_channel,
            "offer": c.offer,
            "product_category": c.product_category,
            "marketing_message": c.marketing_message,
            "target_customer_count": c.target_customer_count,
            "status": c.status,
            "start_date": c.start_date,
            "end_date": c.end_date,
            "created_at": c.created_at.isoformat() if c.created_at else None,
            "latest_performance": perf_data,
            "control": control
        })

    return result


def get_campaign_by_id(db: Session, campaign_id: int) -> Optional[Dict[str, Any]]:
    """Fetches a single campaign by ID with its full performance history and control status."""
    seed_campaigns_from_strategies(db)

    campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
    if not campaign:
        return None

    latest_perf = db.query(CampaignPerformance).filter(
        CampaignPerformance.campaign_id == campaign.id
    ).order_by(CampaignPerformance.id.desc()).first()

    kpis = calculate_campaign_kpis(latest_perf)
    control = evaluate_sostac_control(campaign, latest_perf)

    perf_data = None
    if latest_perf:
        perf_data = {
            "id": latest_perf.id,
            "campaign_id": latest_perf.campaign_id,
            "targeted": latest_perf.targeted,
            "reached": latest_perf.reached,
            "opened": latest_perf.opened,
            "clicked": latest_perf.clicked,
            "converted": latest_perf.converted,
            "revenue": latest_perf.revenue,
            "reach_rate": kpis["reach_rate"],
            "open_rate": kpis["open_rate"],
            "ctr": kpis["ctr"],
            "conversion_rate": kpis["conversion_rate"],
            "avg_revenue_per_conversion": kpis["avg_revenue_per_conversion"],
            "created_at": latest_perf.created_at.isoformat() if latest_perf.created_at else None
        }

    return {
        "id": campaign.id,
        "campaign_name": campaign.campaign_name,
        "target_segment": campaign.target_segment,
        "objective": campaign.objective,
        "strategy": campaign.strategy,
        "marketing_channel": campaign.marketing_channel,
        "offer": campaign.offer,
        "product_category": campaign.product_category,
        "marketing_message": campaign.marketing_message,
        "target_customer_count": campaign.target_customer_count,
        "status": campaign.status,
        "start_date": campaign.start_date,
        "end_date": campaign.end_date,
        "created_at": campaign.created_at.isoformat() if campaign.created_at else None,
        "latest_performance": perf_data,
        "control": control
    }


def create_campaign(db: Session, data: Dict[str, Any]) -> Dict[str, Any]:
    """Creates a new campaign with dynamic customer count calculation."""
    seed_campaigns_from_strategies(db)

    segment = data.get("target_segment", "").strip()
    category = data.get("product_category", "").strip()

    # Calculate target customer count from database
    q = db.query(Customer).filter(Customer.segment == segment)
    if category and category.lower() != "all" and category.lower() != "general":
        q = q.filter(Customer.favorite_category == category)
    target_count = q.count()

    # Fallback to segment total if category match is 0
    if target_count == 0:
        target_count = db.query(Customer).filter(Customer.segment == segment).count()

    campaign = Campaign(
        campaign_name=data["campaign_name"].strip(),
        target_segment=segment,
        objective=data["objective"].strip(),
        strategy=data["strategy"].strip(),
        marketing_channel=data["marketing_channel"].strip(),
        offer=data["offer"].strip(),
        product_category=category or "All",
        marketing_message=data["marketing_message"].strip(),
        target_customer_count=target_count,
        status=data.get("status", "Draft"),
        start_date=data.get("start_date"),
        end_date=data.get("end_date")
    )
    db.add(campaign)
    db.commit()
    db.refresh(campaign)

    return get_campaign_by_id(db, campaign.id)


def simulate_campaign(db: Session, campaign_id: int) -> Optional[Dict[str, Any]]:
    """
    Simulates the campaign execution funnel for a specific campaign.
    Generates realistic performance values adhering to funnel rules and updates status.
    """
    seed_campaigns_from_strategies(db)

    campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
    if not campaign:
        return None

    # Recalculate audience count from DB if needed
    if campaign.target_customer_count <= 0:
        q = db.query(Customer).filter(Customer.segment == campaign.target_segment)
        if campaign.product_category and campaign.product_category != "All":
            q = q.filter(Customer.favorite_category == campaign.product_category)
        campaign.target_customer_count = q.count() or 10

    # Run funnel simulation
    funnel = simulate_campaign_funnel(campaign, campaign.target_customer_count)

    perf = CampaignPerformance(
        campaign_id=campaign.id,
        targeted=funnel["targeted"],
        reached=funnel["reached"],
        opened=funnel["opened"],
        clicked=funnel["clicked"],
        converted=funnel["converted"],
        revenue=funnel["revenue"]
    )
    db.add(perf)

    # Update status to Active if currently Draft or Scheduled
    if campaign.status in ["Draft", "Scheduled"]:
        campaign.status = "Active"

    db.commit()
    return get_campaign_by_id(db, campaign.id)


def pause_campaign(db: Session, campaign_id: int) -> Optional[Dict[str, Any]]:
    """Updates campaign status to Paused."""
    campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
    if not campaign:
        return None
    campaign.status = "Paused"
    db.commit()
    return get_campaign_by_id(db, campaign.id)


def complete_campaign(db: Session, campaign_id: int) -> Optional[Dict[str, Any]]:
    """Updates campaign status to Completed."""
    campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
    if not campaign:
        return None
    campaign.status = "Completed"
    db.commit()
    return get_campaign_by_id(db, campaign.id)


def get_campaign_overview_stats(db: Session) -> Dict[str, Any]:
    """Computes overall aggregate metrics across all campaigns for executive dashboard."""
    seed_campaigns_from_strategies(db)

    campaigns = db.query(Campaign).all()
    total_campaigns = len(campaigns)

    active_count = sum(1 for c in campaigns if c.status == "Active")
    completed_count = sum(1 for c in campaigns if c.status == "Completed")
    scheduled_count = sum(1 for c in campaigns if c.status == "Scheduled")
    draft_count = sum(1 for c in campaigns if c.status == "Draft")
    paused_count = sum(1 for c in campaigns if c.status == "Paused")

    total_targeted = sum(c.target_customer_count for c in campaigns)

    # Aggregate performance
    all_performances = db.query(CampaignPerformance).all()
    total_revenue = sum(p.revenue for p in all_performances)
    total_reached = sum(p.reached for p in all_performances)
    total_converted = sum(p.converted for p in all_performances)

    avg_conversion_rate = round((total_converted / total_reached * 100.0), 2) if total_reached > 0 else 0.0

    # Determine best campaign by revenue
    best_campaign = "N/A"
    if all_performances:
        top_perf = max(all_performances, key=lambda p: p.revenue)
        top_camp = db.query(Campaign).filter(Campaign.id == top_perf.campaign_id).first()
        if top_camp:
            best_campaign = f"{top_camp.campaign_name} (${top_perf.revenue:,.2f})"

    return {
        "total_campaigns": total_campaigns,
        "active_campaigns": active_count,
        "completed_campaigns": completed_count,
        "scheduled_campaigns": scheduled_count,
        "draft_campaigns": draft_count,
        "paused_campaigns": paused_count,
        "total_targeted_customers": total_targeted,
        "total_simulated_revenue": round(total_revenue, 2),
        "average_conversion_rate": avg_conversion_rate,
        "best_campaign": best_campaign
    }

