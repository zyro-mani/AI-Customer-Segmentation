"""
Customer API Router.
Provides endpoints to list customers with filtering, search, and pagination,
and to retrieve individual customer profiles with personalized marketing strategies.
"""
import math
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_

from backend.database import get_db
from backend.models import Customer, MarketingStrategy
from backend.schemas import CustomerListResponse, CustomerDetailResponse, PaginationMeta

router = APIRouter(prefix="/customers", tags=["Customers"])


@router.get(
    "",
    response_model=CustomerListResponse,
    summary="Get paginated customers",
    description="Retrieve a paginated list of customers with optional search, segment, and category filtering."
)
def get_customers(
    search: Optional[str] = Query(None, description="Search by customer ID or name"),
    segment: Optional[str] = Query(None, description="Filter by segment (e.g., 'Premium Customer')"),
    category: Optional[str] = Query(None, description="Filter by favorite category (e.g., 'Fashion')"),
    page: int = Query(1, ge=1, description="Page number (1-indexed)"),
    limit: int = Query(20, ge=1, le=100, description="Number of items per page (max 100)"),
    db: Session = Depends(get_db)
):
    query = db.query(Customer)

    if search:
        search_clean = f"%{search.strip()}%"
        query = query.filter(
            or_(
                Customer.name.ilike(search_clean),
                Customer.customer_id.ilike(search_clean)
            )
        )

    if segment:
        query = query.filter(Customer.segment.ilike(segment.strip()))

    if category:
        query = query.filter(Customer.favorite_category.ilike(category.strip()))

    total = query.count()
    total_pages = math.ceil(total / limit) if total > 0 else 1

    records = query.order_by(Customer.id.asc()).offset((page - 1) * limit).limit(limit).all()

    return {
        "data": records,
        "pagination": {
            "page": page,
            "limit": limit,
            "total": total,
            "total_pages": total_pages
        }
    }


@router.get(
    "/{customer_id}",
    response_model=CustomerDetailResponse,
    summary="Get customer by ID",
    description="Retrieve full customer profile and attached personalized marketing strategy."
)
def get_customer_by_id(
    customer_id: str,
    db: Session = Depends(get_db)
):
    customer = db.query(Customer).filter(Customer.customer_id == customer_id.strip()).first()
    if not customer:
        raise HTTPException(
            status_code=404,
            detail=f"Customer with ID '{customer_id}' not found."
        )

    strategy = db.query(MarketingStrategy).filter(MarketingStrategy.customer_id == customer.customer_id).first()

    return {
        "customer_id": customer.customer_id,
        "name": customer.name,
        "age": customer.age,
        "gender": customer.gender,
        "income": customer.income,
        "total_spent": customer.total_spent,
        "purchase_frequency": customer.purchase_frequency,
        "last_purchase_days": customer.last_purchase_days,
        "favorite_category": customer.favorite_category,
        "segment": customer.segment,
        "marketing_strategy": strategy
    }
