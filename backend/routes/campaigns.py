"""
Campaigns API Router (Phase 8).
Exposes REST endpoints for campaign management, realistic academic execution simulation,
performance metrics, and SOSTAC Control benchmark comparisons and optimization recommendations.
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models import Customer
from backend.schemas import (
    CampaignDetailResponse,
    CampaignCreate,
    CampaignPerformanceItem,
    CampaignControlItem,
    CampaignOverviewStats,
)
from backend.services import campaign_service

router = APIRouter(prefix="/campaigns", tags=["Campaigns"])


@router.get(
    "/stats/overview",
    response_model=CampaignOverviewStats,
    summary="Get overall campaign performance statistics",
    description="Returns aggregate campaign counts, audience reach, simulated revenue, and average conversion rate."
)
def get_campaign_stats(db: Session = Depends(get_db)):
    return campaign_service.get_campaign_overview_stats(db)


@router.get(
    "",
    response_model=List[CampaignDetailResponse],
    summary="Get campaigns list",
    description="Retrieve all campaigns with optional filtering by target segment, lifecycle status, and search query."
)
def list_campaigns(
    segment: Optional[str] = Query(None, description="Filter by target segment name"),
    status: Optional[str] = Query(None, description="Filter by status (Draft, Scheduled, Active, Completed, Paused)"),
    search: Optional[str] = Query(None, description="Search by campaign name, offer, or category"),
    db: Session = Depends(get_db)
):
    return campaign_service.get_campaigns(db, segment=segment, status=status, search=search)


@router.get(
    "/{campaign_id}",
    response_model=CampaignDetailResponse,
    summary="Get campaign details",
    description="Retrieve complete campaign profile, latest simulated performance, and SOSTAC control analysis."
)
def get_campaign_details(campaign_id: int, db: Session = Depends(get_db)):
    camp = campaign_service.get_campaign_by_id(db, campaign_id)
    if not camp:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Campaign with ID {campaign_id} was not found."
        )
    return camp


@router.post(
    "",
    response_model=CampaignDetailResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new marketing campaign",
    description="Create a campaign with dynamic target audience size calculated from database customers."
)
def create_campaign_endpoint(payload: CampaignCreate, db: Session = Depends(get_db)):
    # 1. Validate segment exists
    existing_segments = [s[0] for s in db.query(Customer.segment).filter(Customer.segment != None).distinct().all()]
    if payload.target_segment not in existing_segments:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Target segment '{payload.target_segment}' does not exist. Available: {existing_segments}"
        )

    # 2. Validate channel is supported
    if payload.marketing_channel not in campaign_service.SUPPORTED_CHANNELS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Channel '{payload.marketing_channel}' not supported. Supported: {campaign_service.SUPPORTED_CHANNELS}"
        )

    # 3. Create campaign
    created = campaign_service.create_campaign(db, payload.model_dump())
    return created


@router.post(
    "/{campaign_id}/simulate",
    response_model=CampaignDetailResponse,
    summary="Simulate campaign execution",
    description="Executes a realistic academic simulation of the campaign funnel obeying all mathematical constraints."
)
def simulate_campaign_endpoint(campaign_id: int, db: Session = Depends(get_db)):
    updated = campaign_service.simulate_campaign(db, campaign_id)
    if not updated:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Campaign with ID {campaign_id} was not found."
        )
    return updated


@router.get(
    "/{campaign_id}/performance",
    response_model=CampaignPerformanceItem,
    summary="Get campaign performance",
    description="Retrieve latest simulated performance metrics and conversion funnel counts."
)
def get_campaign_performance(campaign_id: int, db: Session = Depends(get_db)):
    camp = campaign_service.get_campaign_by_id(db, campaign_id)
    if not camp:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Campaign with ID {campaign_id} was not found."
        )
    if not camp.get("latest_performance"):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No performance simulation has been run yet for Campaign {campaign_id}."
        )
    return camp["latest_performance"]


@router.get(
    "/{campaign_id}/control",
    response_model=CampaignControlItem,
    summary="Get campaign SOSTAC control analysis",
    description="Returns benchmark comparisons, health status, and explainable AI marketing optimization recommendations."
)
def get_campaign_control(campaign_id: int, db: Session = Depends(get_db)):
    camp = campaign_service.get_campaign_by_id(db, campaign_id)
    if not camp:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Campaign with ID {campaign_id} was not found."
        )
    return camp["control"]


@router.post(
    "/{campaign_id}/pause",
    response_model=CampaignDetailResponse,
    summary="Pause active campaign",
    description="Sets campaign status to Paused."
)
def pause_campaign_endpoint(campaign_id: int, db: Session = Depends(get_db)):
    paused = campaign_service.pause_campaign(db, campaign_id)
    if not paused:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Campaign with ID {campaign_id} was not found."
        )
    return paused


@router.post(
    "/{campaign_id}/complete",
    response_model=CampaignDetailResponse,
    summary="Complete campaign",
    description="Marks campaign lifecycle status as Completed."
)
def complete_campaign_endpoint(campaign_id: int, db: Session = Depends(get_db)):
    completed = campaign_service.complete_campaign(db, campaign_id)
    if not completed:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Campaign with ID {campaign_id} was not found."
        )
    return completed
