"""
Pydantic Schemas for AI Customer Segmentation and Digital Marketing REST APIs.
Defines structured response models, validation schemas, and pagination wrappers.
"""
from typing import List, Optional, Any
from pydantic import BaseModel, Field
from pydantic import BaseModel, Field, computed_field



# ----------------------------------------------------
# Pagination
# ----------------------------------------------------
class PaginationMeta(BaseModel):
    page: int = Field(..., description="Current page number (1-indexed)")
    limit: int = Field(..., description="Number of items per page")
    total: int = Field(..., description="Total number of matching records")
    total_pages: int = Field(..., description="Total pages available")


# ----------------------------------------------------
# Marketing Strategy Schema
# ----------------------------------------------------
class MarketingStrategySchema(BaseModel):
    customer_id: str
    segment: str
    situation_analysis: str
    objective: str
    strategy: str
    tactics: str
    campaign_name: str
    marketing_channel: str
    offer: str
    product_category: str
    marketing_message: str
    suggested_timing: str
    primary_kpi: str
    secondary_kpis: str

    class Config:
        from_attributes = True


# ----------------------------------------------------
# Customer Schemas
# ----------------------------------------------------
class CustomerBase(BaseModel):
    customer_id: str
    name: str
    age: int
    gender: str
    income: float
    total_spent: float
    purchase_frequency: int
    last_purchase_days: int
    favorite_category: str
    segment: Optional[str] = None

    class Config:
        from_attributes = True


class CustomerDetailResponse(CustomerBase):
    marketing_strategy: Optional[MarketingStrategySchema] = None


class CustomerListResponse(BaseModel):
    data: List[CustomerBase]
    pagination: PaginationMeta


# ----------------------------------------------------
# Segmentation Schemas
# ----------------------------------------------------
class SegmentSummaryItem(BaseModel):
    name: str
    count: int
    percentage: float


class SegmentSummaryResponse(BaseModel):
    total_customers: int
    segments: List[SegmentSummaryItem]


class SegmentDetailItem(BaseModel):
    name: str
    customer_count: int
    percentage: float
    avg_age: float
    avg_income: float
    avg_total_spent: float
    avg_purchase_frequency: float
    avg_last_purchase_days: float


class SegmentDetailsResponse(BaseModel):
    total_customers: int
    segments: List[SegmentDetailItem]


# ----------------------------------------------------
# Recommendation Schemas
# ----------------------------------------------------
class RecommendationItem(MarketingStrategySchema):
    customer_name: Optional[str] = None


class RecommendationListResponse(BaseModel):
    data: List[RecommendationItem]
    pagination: PaginationMeta


# ----------------------------------------------------
# Analytics Schemas
# ----------------------------------------------------
class AnalyticsOverviewResponse(BaseModel):
    total_customers: int
    total_spending: float
    average_spending: float
    average_purchase_frequency: float
    average_recency: float
    total_segments: int
    active_customers: int
    inactive_customers: int


class SegmentRevenueItem(BaseModel):
    segment: str
    revenue: float
    percentage: float


class CategoryAnalyticsItem(BaseModel):
    category: str
    customer_count: int
    total_spending: float
    average_spending: float


# ----------------------------------------------------
# Campaign Schemas
# Campaign Schemas (Phase 8)
# ----------------------------------------------------
class CampaignSummaryItem(BaseModel):
    campaign_name: str
    target_segment: str
    marketing_channel: str
    offer: str
    targeted_customers: int
    primary_kpi: str


class CampaignCreate(BaseModel):
    campaign_name: str = Field(..., min_length=2, description="Name of the campaign")
    target_segment: str = Field(..., description="Target AI Customer Segment")
    objective: str = Field(..., min_length=5, description="Quantified campaign goal")
    strategy: str = Field(..., min_length=5, description="Strategic posture")
    marketing_channel: str = Field(..., description="Email, WhatsApp, Push, or Social")
    offer: str = Field(..., min_length=3, description="Promotional voucher or incentive")
    product_category: str = Field(default="All", description="Target product category")
    marketing_message: str = Field(..., min_length=10, description="Personalized marketing message copy")
    start_date: Optional[str] = Field(default=None, description="Start date (YYYY-MM-DD)")
    end_date: Optional[str] = Field(default=None, description="End date (YYYY-MM-DD)")
    status: Optional[str] = Field(default="Draft", description="Draft, Scheduled, Active, Completed, Paused")


class CampaignPerformanceItem(BaseModel):
    id: int
    campaign_id: int
    targeted: int
    reached: int
    opened: int
    clicked: int
    converted: int
    revenue: float
    reach_rate: float
    open_rate: float
    ctr: float
    conversion_rate: float
    avg_revenue_per_conversion: float
    created_at: Optional[str] = None

    class Config:
        from_attributes = True


class CampaignControlItem(BaseModel):
    primary_kpi: str
    secondary_kpis: str
    actual_kpi_value: float
    benchmark_value: float
    status: str
    optimization_recommendation: str


class CampaignDetailResponse(BaseModel):
    id: int
    campaign_name: str
    target_segment: str
    objective: str
    strategy: str
    marketing_channel: str
    offer: str
    product_category: str
    marketing_message: str
    target_customer_count: int
    status: str
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    created_at: Optional[str] = None
    latest_performance: Optional[CampaignPerformanceItem] = None
    control: Optional[CampaignControlItem] = None

    # Backward-compatible convenience aliases
    @computed_field
    @property
    def targeted_customers(self) -> int:
        return self.target_customer_count

    @computed_field
    @property
    def primary_kpi(self) -> str:
        return self.control.primary_kpi if self.control else "Conversion Rate"


    class Config:
        from_attributes = True


class CampaignOverviewStats(BaseModel):
    total_campaigns: int
    active_campaigns: int
    completed_campaigns: int
    scheduled_campaigns: int
    draft_campaigns: int
    paused_campaigns: int
    total_targeted_customers: int
    total_simulated_revenue: float
    average_conversion_rate: float
    best_campaign: Optional[str] = None


# ----------------------------------------------------
# System Health
# ----------------------------------------------------
class HealthResponse(BaseModel):
    status: str
    message: str

