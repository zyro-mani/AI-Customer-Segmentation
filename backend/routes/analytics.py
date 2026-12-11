"""
Analytics API Router.
Provides endpoints for high-level store KPIs, segment distribution,
segment-wise revenue breakdowns, and category sales analytics.
"""
from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from backend.database import get_db
from backend.models import Customer
from backend.schemas import (
    AnalyticsOverviewResponse,
    SegmentRevenueItem,
    CategoryAnalyticsItem,
    SegmentSummaryItem
)

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get(
    "/overview",
    response_model=AnalyticsOverviewResponse,
    summary="Get analytics overview",
    description="Retrieve high-level business KPIs, customer counts, average spending, recency, and activity status."
)
def get_analytics_overview(db: Session = Depends(get_db)):
    total_customers = db.query(Customer).count()
    if total_customers == 0:
        return {
            "total_customers": 0,
            "total_spending": 0.0,
            "average_spending": 0.0,
            "average_purchase_frequency": 0.0,
            "average_recency": 0.0,
            "total_segments": 0,
            "active_customers": 0,
            "inactive_customers": 0
        }

    stats = db.query(
        func.sum(Customer.total_spent).label("total_spent"),
        func.avg(Customer.total_spent).label("avg_spent"),
        func.avg(Customer.purchase_frequency).label("avg_freq"),
        func.avg(Customer.last_purchase_days).label("avg_recency"),
        func.count(func.distinct(Customer.segment)).label("distinct_segments")
    ).first()

    inactive_count = (
        db.query(Customer)
        .filter(Customer.segment.ilike("%Inactive%"))
        .count()
    )
    active_count = total_customers - inactive_count

    return {
        "total_customers": total_customers,
        "total_spending": round(float(stats.total_spent or 0), 2),
        "average_spending": round(float(stats.avg_spent or 0), 2),
        "average_purchase_frequency": round(float(stats.avg_freq or 0), 1),
        "average_recency": round(float(stats.avg_recency or 0), 1),
        "total_segments": int(stats.distinct_segments or 0),
        "active_customers": active_count,
        "inactive_customers": inactive_count
    }


@router.get(
    "/segments",
    response_model=List[SegmentSummaryItem],
    summary="Get segment distribution",
    description="Retrieve breakdown of customers across all AI-generated segments with percentage share."
)
def get_analytics_segments(db: Session = Depends(get_db)):
    total = db.query(Customer).count()
    if total == 0:
        return []

    query = (
        db.query(Customer.segment, func.count(Customer.id))
        .group_by(Customer.segment)
        .order_by(func.count(Customer.id).desc())
        .all()
    )

    results = []
    for seg_name, count in query:
        display = seg_name if seg_name else "Unsegmented"
        pct = round((count / total) * 100, 2)
        results.append(SegmentSummaryItem(name=display, count=count, percentage=pct))

    return results


@router.get(
    "/revenue",
    response_model=List[SegmentRevenueItem],
    summary="Get revenue by segment",
    description="Retrieve total and percentage revenue contributed by each customer segment."
)
def get_analytics_revenue(db: Session = Depends(get_db)):
    total_rev = db.query(func.sum(Customer.total_spent)).scalar() or 0.0

    query = (
        db.query(Customer.segment, func.sum(Customer.total_spent))
        .group_by(Customer.segment)
        .order_by(func.sum(Customer.total_spent).desc())
        .all()
    )

    results = []
    for seg_name, rev in query:
        revenue = round(float(rev or 0), 2)
        pct = round((revenue / total_rev) * 100, 2) if total_rev > 0 else 0.0
        results.append(
            SegmentRevenueItem(
                segment=seg_name if seg_name else "Unsegmented",
                revenue=revenue,
                percentage=pct
            )
        )

    return results


@router.get(
    "/categories",
    response_model=List[CategoryAnalyticsItem],
    summary="Get category analytics",
    description="Retrieve sales performance, customer headcount, and average basket spending per product category."
)
def get_analytics_categories(db: Session = Depends(get_db)):
    query = (
        db.query(
            Customer.favorite_category,
            func.count(Customer.id).label("count"),
            func.sum(Customer.total_spent).label("total_spent"),
            func.avg(Customer.total_spent).label("avg_spent")
        )
        .group_by(Customer.favorite_category)
        .order_by(func.sum(Customer.total_spent).desc())
        .all()
    )

    results = []
    for row in query:
        results.append(
            CategoryAnalyticsItem(
                category=row.favorite_category,
                customer_count=row.count,
                total_spending=round(float(row.total_spent or 0), 2),
                average_spending=round(float(row.avg_spent or 0), 2)
            )
        )

    return results
