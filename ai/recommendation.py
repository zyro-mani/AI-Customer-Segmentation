"""
AI Personalized Marketing Recommendation Interface.
Connects customer behavioral metrics and segments to personalized strategy generation.
"""
import os
import sys
from typing import Dict, Any, Optional, List

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from backend.database import SessionLocal
from backend.models import Customer, MarketingStrategy
from ai.marketing_strategy import generate_marketing_strategy, generate_all_strategies


def get_recommendation_for_customer(customer_id: str) -> Optional[Dict[str, Any]]:
    """
    Fetches the generated marketing strategy for a specific customer from the database.
    If no strategy is stored yet, dynamically generates one from the customer profile.
    """
    db = SessionLocal()
    try:
        strat = db.query(MarketingStrategy).filter(MarketingStrategy.customer_id == customer_id).first()
        if strat:
            return {
                "customer_id": strat.customer_id,
                "segment": strat.segment,
                "situation_analysis": strat.situation_analysis,
                "objective": strat.objective,
                "strategy": strat.strategy,
                "tactics": strat.tactics,
                "campaign_name": strat.campaign_name,
                "marketing_channel": strat.marketing_channel,
                "offer": strat.offer,
                "product_category": strat.product_category,
                "marketing_message": strat.marketing_message,
                "suggested_timing": strat.suggested_timing,
                "primary_kpi": strat.primary_kpi,
                "secondary_kpis": strat.secondary_kpis,
                "created_at": strat.created_at.isoformat() if strat.created_at else None
            }

        # If not yet generated in table, generate dynamically from Customer record
        cust = db.query(Customer).filter(Customer.customer_id == customer_id).first()
        if not cust:
            return None

        cust_dict = {
            "customer_id": cust.customer_id,
            "name": cust.name,
            "age": cust.age,
            "gender": cust.gender,
            "income": cust.income,
            "total_spent": cust.total_spent,
            "purchase_frequency": cust.purchase_frequency,
            "last_purchase_days": cust.last_purchase_days,
            "favorite_category": cust.favorite_category,
            "segment": cust.segment
        }
        return generate_marketing_strategy(cust_dict)
    finally:
        db.close()


def run_strategy_engine():
    """Runs the complete marketing strategy generator for all customers."""
    return generate_all_strategies()


if __name__ == "__main__":
    run_strategy_engine()
