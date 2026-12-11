from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Float, DateTime, Text, ForeignKey
from sqlalchemy.orm import relationship
from backend.database import Base

class Customer(Base):
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    customer_id = Column(String(50), unique=True, nullable=False, index=True)
    name = Column(String(100), nullable=False)
    age = Column(Integer, nullable=False)
    gender = Column(String(20), nullable=False)
    income = Column(Float, nullable=False)
    total_spent = Column(Float, nullable=False)
    purchase_frequency = Column(Integer, nullable=False)
    last_purchase_days = Column(Integer, nullable=False)
    favorite_category = Column(String(50), nullable=False)
    segment = Column(String(50), nullable=True, default=None)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    def __repr__(self):
        return f"<Customer(customer_id='{self.customer_id}', name='{self.name}', segment='{self.segment}')>"


class MarketingStrategy(Base):
    __tablename__ = "marketing_strategies"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    customer_id = Column(String(50), ForeignKey("customers.customer_id"), nullable=False, index=True)
    segment = Column(String(50), nullable=False)
    situation_analysis = Column(Text, nullable=False)
    objective = Column(String(255), nullable=False)
    strategy = Column(String(255), nullable=False)
    tactics = Column(String(255), nullable=False)
    campaign_name = Column(String(255), nullable=False)
    marketing_channel = Column(String(255), nullable=False)
    offer = Column(String(255), nullable=False)
    product_category = Column(String(100), nullable=False)
    marketing_message = Column(Text, nullable=False)
    suggested_timing = Column(String(255), nullable=False)
    primary_kpi = Column(String(100), nullable=False)
    secondary_kpis = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    def __repr__(self):
        return f"<MarketingStrategy(customer_id='{self.customer_id}', segment='{self.segment}', campaign='{self.campaign_name}')>"


class Campaign(Base):
    __tablename__ = "campaigns"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    campaign_name = Column(String(255), nullable=False)
    target_segment = Column(String(50), nullable=False, index=True)
    objective = Column(String(255), nullable=False)
    strategy = Column(String(255), nullable=False)
    marketing_channel = Column(String(100), nullable=False)
    offer = Column(String(255), nullable=False)
    product_category = Column(String(100), nullable=False)
    marketing_message = Column(Text, nullable=False)
    target_customer_count = Column(Integer, nullable=False, default=0)
    status = Column(String(50), nullable=False, default="Draft")  # Draft, Scheduled, Active, Completed, Paused
    start_date = Column(String(50), nullable=True)
    end_date = Column(String(50), nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    performances = relationship("CampaignPerformance", back_populates="campaign", cascade="all, delete-orphan", order_by="desc(CampaignPerformance.id)")

    def __repr__(self):
        return f"<Campaign(id={self.id}, name='{self.campaign_name}', segment='{self.target_segment}', status='{self.status}')>"


class CampaignPerformance(Base):
    __tablename__ = "campaign_performance"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    campaign_id = Column(Integer, ForeignKey("campaigns.id"), nullable=False, index=True)
    targeted = Column(Integer, nullable=False)
    reached = Column(Integer, nullable=False)
    opened = Column(Integer, nullable=False)
    clicked = Column(Integer, nullable=False)
    converted = Column(Integer, nullable=False)
    revenue = Column(Float, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    campaign = relationship("Campaign", back_populates="performances")

    def __repr__(self):
        return f"<CampaignPerformance(campaign_id={self.campaign_id}, reached={self.reached}, converted={self.converted}, revenue={self.revenue})>"


