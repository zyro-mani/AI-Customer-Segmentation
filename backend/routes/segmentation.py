"""
Segmentation API Router.
Provides endpoints for AI customer segmentation summaries, cohort breakdowns,
and detailed centroid statistics directly from the database.
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from backend.database import get_db
from backend.models import Customer
from backend.schemas import SegmentSummaryResponse, SegmentDetailsResponse, SegmentSummaryItem, SegmentDetailItem

router = APIRouter(prefix="/segmentation", tags=["Segmentation"])


@router.get(
    "/summary",
    response_model=SegmentSummaryResponse,
    summary="Get customer segmentation summary",
    description="Retrieve total customer count and segment distribution breakdown with percentages."
)
def get_segmentation_summary(db: Session = Depends(get_db)):
    total_customers = db.query(Customer).count()
    if total_customers == 0:
        return {"total_customers": 0, "segments": []}

    segment_data = (
        db.query(Customer.segment, func.count(Customer.id))
        .group_by(Customer.segment)
        .order_by(func.count(Customer.id).desc())
        .all()
    )

    segments = []
    for seg_name, count in segment_data:
        display_name = seg_name if seg_name else "Unsegmented"
        pct = round((count / total_customers) * 100, 2)
        segments.append(SegmentSummaryItem(name=display_name, count=count, percentage=pct))

    return {
        "total_customers": total_customers,
        "segments": segments
    }


@router.get(
    "/details",
    response_model=SegmentDetailsResponse,
    summary="Get detailed cluster statistics",
    description="Retrieve comprehensive demographic, spending, frequency, and recency averages for each segment."
)
def get_segmentation_details(db: Session = Depends(get_db)):
    total_customers = db.query(Customer).count()
    if total_customers == 0:
        return {"total_customers": 0, "segments": []}

    stats_query = (
        db.query(
            Customer.segment,
            func.count(Customer.id).label("count"),
            func.avg(Customer.age).label("avg_age"),
            func.avg(Customer.income).label("avg_income"),
            func.avg(Customer.total_spent).label("avg_spent"),
            func.avg(Customer.purchase_frequency).label("avg_freq"),
            func.avg(Customer.last_purchase_days).label("avg_recency")
        )
        .group_by(Customer.segment)
        .order_by(func.count(Customer.id).desc())
        .all()
    )

    segments = []
    for row in stats_query:
        seg_name = row.segment if row.segment else "Unsegmented"
        count = row.count
        pct = round((count / total_customers) * 100, 2)
        segments.append(
            SegmentDetailItem(
                name=seg_name,
                customer_count=count,
                percentage=pct,
                avg_age=round(float(row.avg_age or 0), 1),
                avg_income=round(float(row.avg_income or 0), 2),
                avg_total_spent=round(float(row.avg_spent or 0), 2),
                avg_purchase_frequency=round(float(row.avg_freq or 0), 1),
                avg_last_purchase_days=round(float(row.avg_recency or 0), 1)
            )
        )

    return {
        "total_customers": total_customers,
        "segments": segments
    }
