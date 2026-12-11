"""
Personalized Digital Marketing Strategy Engine using the SOSTAC Framework.
(S - Situation Analysis, O - Objectives, S - Strategy, T - Tactics, A - Action, C - Control)

Generates tailored, data-driven marketing campaigns, personalized offers,
custom messaging, and KPI tracking metrics based on K-Means AI customer segments
and behavioral attributes.
"""
import os
import sys
from datetime import datetime, timezone
from typing import Dict, Any, List
import pandas as pd

# Ensure project root is in sys.path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from backend.database import SessionLocal, engine, Base
from backend.models import Customer, MarketingStrategy


def generate_situation_analysis(c: Dict[str, Any]) -> str:
    """
    S — Situation Analysis: Interprets customer behavioral standing,
    spending volume, order frequency, recency, and category engagement.
    """
    name = c["name"]
    segment = c.get("segment", "Unsegmented")
    spent = c.get("total_spent", 0.0)
    freq = c.get("purchase_frequency", 0)
    recency = c.get("last_purchase_days", 0)
    cat = c.get("favorite_category", "general")

    if segment == "Premium Customer":
        return (
            f"{name} is an elite high-value customer with ${spent:,.2f} in lifetime spending across "
            f"{freq} orders. Shows exceptional brand affinity in {cat} with highly recent activity "
            f"({recency} days ago), representing high lifetime value."
        )
    elif segment == "Regular Customer":
        return (
            f"{name} is a dependable active buyer who has completed {freq} orders totaling ${spent:,.2f}. "
            f"Demonstrates consistent recurring interest in {cat} and moderate recency ({recency} days ago), "
            f"forming part of the core predictable revenue base."
        )
    elif segment == "New Customer":
        return (
            f"{name} is a newly acquired customer with {freq} initial order(s) totaling ${spent:,.2f} in {cat}. "
            f"Active within the last {recency} days; currently in the critical onboarding lifecycle phase "
            f"with high potential for repeat conversion."
        )
    elif segment == "Inactive Customer":
        return (
            f"{name} has been lapsed for {recency} days without recent orders ({freq} past purchases, "
            f"${spent:,.2f} total spent in {cat}). Exhibits significant churn risk and urgently requires "
            f"targeted win-back intervention."
        )
    else:
        return (
            f"{name} exhibits ${spent:,.2f} in spending across {freq} orders in {cat} ({recency} days since last purchase)."
        )


def generate_objective(c: Dict[str, Any]) -> str:
    """
    O — Objectives: Defines measurable business marketing goals tailored to the segment.
    """
    segment = c.get("segment", "")
    cat = c.get("favorite_category", "products")

    if segment == "Premium Customer":
        return f"Maximize customer lifetime value (LTV) through VIP retention, priority engagement, and cross-category basket expansion in {cat}."
    elif segment == "Regular Customer":
        return f"Accelerate purchase frequency, increase average order value (AOV), and incentivize loyalty tier progression in {cat}."
    elif segment == "New Customer":
        return f"Nurture first-time onboarding into a confirmed second purchase, establishing sustained repeat shopping habits in {cat}."
    elif segment == "Inactive Customer":
        return f"Reactivate lapsed customer interest, mitigate churn, and prompt an immediate win-back transaction in {cat}."
    else:
        return f"Enhance customer engagement and conversion in {cat}."


def generate_strategy(c: Dict[str, Any]) -> str:
    """
    S — Strategy: High-level strategic positioning for the cohort.
    """
    segment = c.get("segment", "")
    if segment == "Premium Customer":
        return "VIP Exclusive Retention & Advocacy Strategy"
    elif segment == "Regular Customer":
        return "Loyalty Acceleration, Cross-Selling & Basket-Building Strategy"
    elif segment == "New Customer":
        return "Customer Lifecycle Onboarding & Second-Purchase Conversion Strategy"
    elif segment == "Inactive Customer":
        return "Lapsed Customer Re-engagement & Win-Back Recovery Strategy"
    else:
        return "Standard Digital Growth Strategy"


def generate_tactics(c: Dict[str, Any]) -> str:
    """
    T — Tactics: Actionable marketing methods and communication channels.
    """
    segment = c.get("segment", "")
    cat = c.get("favorite_category", "products")

    if segment == "Premium Customer":
        return f"VIP concierge preview access, early product drop alerts in {cat}, private double reward points, and personalized premium thank-you communication."
    elif segment == "Regular Customer":
        return f"Personalized {cat} bundle discounts, milestone loyalty points boosters, category cross-sell recommendations, and seasonal replenishment prompts."
    elif segment == "New Customer":
        return f"Second-order welcome bonus voucher, curated {cat} starter guides, complimentary trial perks, and educational onboarding follow-ups."
    elif segment == "Inactive Customer":
        return f"Time-sensitive 'We Miss You' win-back incentives, personalized comeback discounts on {cat}, SMS/WhatsApp re-activation reminders, and feedback surveys."
    else:
        return "Multi-channel email and digital advertising promotions."


def generate_campaign(c: Dict[str, Any]) -> Dict[str, str]:
    """
    A — Action (Part 1): Defines campaign name, target channel, and deployment timing.
    """
    segment = c.get("segment", "")
    cat = c.get("favorite_category", "Products")
    recency = c.get("last_purchase_days", 30)

    if segment == "Premium Customer":
        return {
            "campaign_name": f"VIP Privilege Club - {cat} Elite",
            "marketing_channel": "Personalized VIP Email + Direct WhatsApp Concierge",
            "suggested_timing": "Weekend VIP preview (Friday 6:00 PM - Sunday 11:59 PM)"
        }
    elif segment == "Regular Customer":
        return {
            "campaign_name": f"Loyalty Multiplier - {cat} Favorites",
            "marketing_channel": "Automated Email Campaign + In-App Push Notification",
            "suggested_timing": "Mid-week replenishment trigger (Wednesday 10:00 AM)"
        }
    elif segment == "New Customer":
        return {
            "campaign_name": f"Welcome Step 2 - Complete Your {cat} Experience",
            "marketing_channel": "Welcome Email Journey + Mobile Push Notification",
            "suggested_timing": "Day 4 post-initial order delivery (11:00 AM)"
        }
    elif segment == "Inactive Customer":
        return {
            "campaign_name": f"Comeback Privilege - Reconnect with {cat}",
            "marketing_channel": "Re-engagement Email + SMS Win-Back Alert",
            "suggested_timing": f"Immediate win-back blast (Day {recency} inactivity trigger - Saturday 11:00 AM)"
        }
    else:
        return {
            "campaign_name": f"General Customer Showcase - {cat}",
            "marketing_channel": "Standard Email Newsletter",
            "suggested_timing": "Monthly scheduled delivery"
        }


def generate_offer(c: Dict[str, Any]) -> str:
    """
    Action (Part 2): Segment-appropriate, reasonable value propositions.
    """
    segment = c.get("segment", "")
    spent = c.get("total_spent", 0.0)
    cat = c.get("favorite_category", "items")

    if segment == "Premium Customer":
        if spent > 50000:
            return f"Exclusive 20% VIP Privilege Voucher + Complimentary Express Shipping on all {cat} orders"
        else:
            return f"15% Elite Loyalty Reward + Early Access Pass to upcoming {cat} collections"
    elif segment == "Regular Customer":
        return f"15% Bundle Discount on your next {cat} purchase over $50 + 250 Bonus Loyalty Points"
    elif segment == "New Customer":
        return f"Special $10 Welcome Credit & Free Shipping on your second {cat} purchase"
    elif segment == "Inactive Customer":
        return f"20% Limited-Time 'Welcome Back' Incentive valid for the next 7 days on all {cat}"
    else:
        return f"10% Promotional Discount on selected {cat}"


def generate_marketing_message(c: Dict[str, Any], offer: str, campaign_name: str) -> str:
    """
    Action (Part 3): Hyper-personalized message incorporating customer name,
    category, tone, and specific offer.
    """
    first_name = c["name"].split()[0]
    segment = c.get("segment", "")
    cat = c.get("favorite_category", "our store")

    if segment == "Premium Customer":
        return (
            f"Dear {first_name}, as one of our most distinguished VIP members, your exceptional loyalty inspires us. "
            f"We are delighted to present you with your private {campaign_name} privilege: {offer}. "
            f"Explore curated new arrivals in {cat} tailored to your distinctive taste."
        )
    elif segment == "Regular Customer":
        return (
            f"Hi {first_name}, thank you for making us your destination for {cat}! "
            f"To celebrate your ongoing loyalty, we've unlocked an exclusive perk for you: {offer}. "
            f"Upgrade your routine with handpicked favorites today."
        )
    elif segment == "New Customer":
        return (
            f"Welcome to the community, {first_name}! We hope you loved your first purchase. "
            f"To help you continue exploring the best in {cat}, enjoy {offer}. "
            f"Find your next favorite piece today!"
        )
    elif segment == "Inactive Customer":
        return (
            f"Hello {first_name}, we've truly missed having you around! "
            f"A lot has happened in {cat} since your last visit, and we'd love to welcome you back. "
            f"Here is a special comeback gift just for you: {offer}. We can't wait to see you again!"
        )
    else:
        return f"Hello {first_name}, check out our latest offers in {cat}: {offer}!"


def generate_kpis(c: Dict[str, Any]) -> Dict[str, str]:
    """
    C — Control: Defines primary and secondary performance indicators.
    """
    segment = c.get("segment", "")
    if segment == "Premium Customer":
        return {
            "primary_kpi": "Customer Retention Rate",
            "secondary_kpis": "Repeat Purchase Rate, Average Order Value (AOV), VIP Lifetime Value (LTV)"
        }
    elif segment == "Regular Customer":
        return {
            "primary_kpi": "Purchase Frequency Rate",
            "secondary_kpis": "Average Order Value (AOV), Loyalty Tier Migration Rate, Category Cross-Sell Rate"
        }
    elif segment == "New Customer":
        return {
            "primary_kpi": "Second-Purchase Conversion Rate",
            "secondary_kpis": "Time-to-Second-Purchase, Welcome Email Open Rate, 30-Day Cohort Retention"
        }
    elif segment == "Inactive Customer":
        return {
            "primary_kpi": "Customer Reactivation Rate",
            "secondary_kpis": "Win-Back Campaign Conversion Rate, Email Click-Through Rate (CTR), Churn Mitigation Revenue"
        }
    else:
        return {
            "primary_kpi": "Campaign Conversion Rate",
            "secondary_kpis": "Click-Through Rate, Total Revenue"
        }


def generate_marketing_strategy(customer: Dict[str, Any]) -> Dict[str, Any]:
    """
    Synthesizes all 6 SOSTAC framework dimensions into a unified personalized strategy record.
    """
    situation = generate_situation_analysis(customer)
    objective = generate_objective(customer)
    strategy = generate_strategy(customer)
    tactics = generate_tactics(customer)
    campaign = generate_campaign(customer)
    offer = generate_offer(customer)
    message = generate_marketing_message(customer, offer, campaign["campaign_name"])
    kpis = generate_kpis(customer)

    return {
        "customer_id": customer["customer_id"],
        "segment": customer.get("segment", "Unsegmented"),
        "situation_analysis": situation,
        "objective": objective,
        "strategy": strategy,
        "tactics": tactics,
        "campaign_name": campaign["campaign_name"],
        "marketing_channel": campaign["marketing_channel"],
        "offer": offer,
        "product_category": customer.get("favorite_category", "General"),
        "marketing_message": message,
        "suggested_timing": campaign["suggested_timing"],
        "primary_kpi": kpis["primary_kpi"],
        "secondary_kpis": kpis["secondary_kpis"]
    }


def generate_all_strategies() -> Dict[str, Any]:
    """
    Main orchestration routine:
    1. Reads customers with segments from SQLite database.
    2. Generates personalized SOSTAC marketing strategies for every customer.
    3. Persists strategies into the marketing_strategies database table idempotently.
    4. Prints a comprehensive terminal summary.
    """
    print("=" * 45)
    print("PERSONALIZED DIGITAL MARKETING (SOSTAC)")
    print("=" * 45)

    # Ensure tables exist
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        customers = db.query(Customer).all()
        if not customers:
            raise ValueError("No customers found in database. Run backend/init_db.py and ai/train_model.py first.")

        cust_dicts = [
            {
                "customer_id": c.customer_id,
                "name": c.name,
                "age": c.age,
                "gender": c.gender,
                "income": c.income,
                "total_spent": c.total_spent,
                "purchase_frequency": c.purchase_frequency,
                "last_purchase_days": c.last_purchase_days,
                "favorite_category": c.favorite_category,
                "segment": c.segment
            }
            for c in customers
        ]

        total_customers = len(cust_dicts)
        print(f"\nCustomers analyzed: {total_customers}")

        strategies_to_insert = []
        segment_counts = {}

        for c in cust_dicts:
            strat = generate_marketing_strategy(c)
            strategies_to_insert.append(strat)
            seg = strat["segment"]
            segment_counts[seg] = segment_counts.get(seg, 0) + 1

        print(f"Strategies generated: {len(strategies_to_insert)}")

        # Clean existing strategies to maintain idempotency
        db.query(MarketingStrategy).delete()
        db.commit()

        # Bulk insert new personalized strategies
        db_records = [MarketingStrategy(**s) for s in strategies_to_insert]
        db.bulk_save_objects(db_records)
        db.commit()

        print("\n" + "-" * 45)
        print("SEGMENT STRATEGIES & CHANNELS")
        print("-" * 45)

        sample_segments = ["Premium Customer", "Regular Customer", "New Customer", "Inactive Customer"]
        for seg in sample_segments:
            sample_strat = next((s for s in strategies_to_insert if s["segment"] == seg), None)
            if sample_strat:
                count = segment_counts.get(seg, 0)
                print(f"\n{seg}s ({count} customers):")
                print(f"  Objective:       {sample_strat['objective']}")
                print(f"  Strategy:        {sample_strat['strategy']}")
                print(f"  Primary Channel: {sample_strat['marketing_channel']}")
                print(f"  Primary KPI:     {sample_strat['primary_kpi']}")

        print("\n" + "-" * 45)
        print("SAMPLE PERSONALIZED STRATEGY PREVIEW")
        print("-" * 45)
        sample = strategies_to_insert[0]
        print(f"Customer ID:      {sample['customer_id']}")
        print(f"Segment:          {sample['segment']}")
        print(f"Category:         {sample['product_category']}")
        print(f"Campaign:         {sample['campaign_name']}")
        print(f"Offer:            {sample['offer']}")
        print(f"Timing:           {sample['suggested_timing']}")
        print(f"Message:          \"{sample['marketing_message']}\"")
        print(f"Control (KPI):    {sample['primary_kpi']} (Sec: {sample['secondary_kpis']})")

        print("\n" + "-" * 45)
        print("SOSTAC strategy generation completed.")
        print(f"Database updated successfully: {len(strategies_to_insert)} records in marketing_strategies.")
        print("=" * 45)

        return {
            "total_analyzed": total_customers,
            "strategies_generated": len(strategies_to_insert),
            "segment_counts": segment_counts,
            "sample_strategy": sample
        }

    except Exception as e:
        db.rollback()
        raise e
    finally:
        db.close()


if __name__ == "__main__":
    generate_all_strategies()
