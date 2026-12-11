"""
Marketing Recommendations & Strategy API Router.
Exposes personalized SOSTAC marketing recommendations, targeted campaigns,
personalized offers, and KPI monitoring frameworks.
"""
import math
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models import Customer, MarketingStrategy
from backend.schemas import (
    RecommendationListResponse,
    RecommendationItem,
    MarketingStrategySchema,
    PaginationMeta
)

router = APIRouter(prefix="/recommendations", tags=["Marketing Recommendations"])


@router.get(
    "",
    response_model=RecommendationListResponse,
    summary="Get paginated marketing recommendations",
    description="Retrieve personalized marketing recommendations with optional filtering by segment, category, or campaign."
)
def get_recommendations(
    segment: Optional[str] = Query(None, description="Filter by customer segment"),
    category: Optional[str] = Query(None, description="Filter by product category"),
    campaign: Optional[str] = Query(None, description="Filter by campaign name"),
    page: int = Query(1, ge=1, description="Page number (1-indexed)"),
    limit: int = Query(20, ge=1, le=100, description="Items per page (max 100)"),
    db: Session = Depends(get_db)
):
    query = (
        db.query(MarketingStrategy, Customer.name.label("customer_name"))
        .join(Customer, MarketingStrategy.customer_id == Customer.customer_id)
    )

    if segment:
        query = query.filter(MarketingStrategy.segment.ilike(segment.strip()))

    if category:
        query = query.filter(MarketingStrategy.product_category.ilike(category.strip()))

    if campaign:
        query = query.filter(MarketingStrategy.campaign_name.ilike(f"%{campaign.strip()}%"))

    total = query.count()
    total_pages = math.ceil(total / limit) if total > 0 else 1

    records = query.order_by(MarketingStrategy.id.asc()).offset((page - 1) * limit).limit(limit).all()

    data = []
    for strat, cust_name in records:
        data.append(
            RecommendationItem(
                customer_id=strat.customer_id,
                customer_name=cust_name,
                segment=strat.segment,
                situation_analysis=strat.situation_analysis,
                objective=strat.objective,
                strategy=strat.strategy,
                tactics=strat.tactics,
                campaign_name=strat.campaign_name,
                marketing_channel=strat.marketing_channel,
                offer=strat.offer,
                product_category=strat.product_category,
                marketing_message=strat.marketing_message,
                suggested_timing=strat.suggested_timing,
                primary_kpi=strat.primary_kpi,
                secondary_kpis=strat.secondary_kpis
            )
        )

    return {
        "data": data,
        "pagination": {
            "page": page,
            "limit": limit,
            "total": total,
            "total_pages": total_pages
        }
    }


@router.get(
    "/{customer_id}",
    response_model=RecommendationItem,
    summary="Get personalized recommendation by customer ID",
    description="Retrieve the complete SOSTAC marketing plan for a specific customer."
)
def get_recommendation_by_customer_id(
    customer_id: str,
    db: Session = Depends(get_db)
):
    record = (
        db.query(MarketingStrategy, Customer.name.label("customer_name"))
        .join(Customer, MarketingStrategy.customer_id == Customer.customer_id)
        .filter(MarketingStrategy.customer_id == customer_id.strip())
        .first()
    )

    if not record:
        raise HTTPException(
            status_code=404,
            detail=f"No marketing strategy found for customer ID '{customer_id}'."
        )

    strat, cust_name = record
    return RecommendationItem(
        customer_id=strat.customer_id,
        customer_name=cust_name,
        segment=strat.segment,
        situation_analysis=strat.situation_analysis,
        objective=strat.objective,
        strategy=strat.strategy,
        tactics=strat.tactics,
        campaign_name=strat.campaign_name,
        marketing_channel=strat.marketing_channel,
        offer=strat.offer,
        product_category=strat.product_category,
        marketing_message=strat.marketing_message,
        suggested_timing=strat.suggested_timing,
        primary_kpi=strat.primary_kpi,
        secondary_kpis=strat.secondary_kpis
    )
