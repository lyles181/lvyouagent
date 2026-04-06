from __future__ import annotations

from datetime import date
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user
from app.models import TripPlan, User
from app.schemas import (
    MessageResponse,
    TripListItem,
    TripPlanningRequest,
    TripRead,
    TripSaveRequest,
)
from app.services.planner_service import planner_service

router = APIRouter(prefix="/trips", tags=["trips"])


@router.get("", response_model=list[TripListItem])
def list_trips(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[TripListItem]:
    trips = (
        db.scalars(
            select(TripPlan)
            .where(TripPlan.user_id == current_user.id)
            .order_by(TripPlan.updated_at.desc())
        )
        .unique()
        .all()
    )
    return [serialize_trip_summary(trip) for trip in trips]


@router.post("/plan", response_model=TripRead, status_code=status.HTTP_201_CREATED)
async def create_trip(
    payload: TripPlanningRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> TripRead:
    plan = await planner_service.generate_trip(payload)
    record = TripPlan(
        user_id=current_user.id,
        title=str(plan.get("title") or f"{payload.destination}智能旅行方案"),
        destination=payload.destination,
        start_date=payload.start_date,
        end_date=payload.end_date,
        plan_data=plan,
        notes=payload.notes or None,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return serialize_trip(record)


@router.get("/{trip_id}", response_model=TripRead)
async def get_trip(
    trip_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> TripRead:
    trip = get_owned_trip(trip_id, db, current_user)

    plan = trip.plan_data or {}
    if planner_service.spot_image_service.has_missing_images(plan):
        refreshed = await planner_service.enrich_existing_trip_images(plan)
        trip.plan_data = refreshed
        db.add(trip)
        db.commit()
        db.refresh(trip)

    return serialize_trip(trip)


@router.put("/{trip_id}", response_model=TripRead)
async def update_trip(
    trip_id: int,
    payload: TripSaveRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> TripRead:
    trip = get_owned_trip(trip_id, db, current_user)
    normalized_plan = await planner_service.refresh_trip(payload.plan)

    trip.title = payload.title or str(normalized_plan.get("title") or trip.title)
    trip.destination = str(normalized_plan.get("destination") or trip.destination)
    trip.start_date = parse_iso_date(normalized_plan.get("start_date")) or trip.start_date
    trip.end_date = parse_iso_date(normalized_plan.get("end_date")) or trip.end_date
    trip.plan_data = normalized_plan
    trip.notes = normalized_plan.get("notes") or trip.notes

    db.add(trip)
    db.commit()
    db.refresh(trip)
    return serialize_trip(trip)


@router.delete("/{trip_id}", response_model=MessageResponse)
def delete_trip(
    trip_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> MessageResponse:
    trip = get_owned_trip(trip_id, db, current_user)
    db.delete(trip)
    db.commit()
    return MessageResponse(message="行程已删除")


def get_owned_trip(trip_id: int, db: Session, current_user: User) -> TripPlan:
    trip = db.get(TripPlan, trip_id)
    if not trip or trip.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="行程不存在")
    return trip


def parse_iso_date(value: Any) -> date | None:
    if isinstance(value, date):
        return value
    if isinstance(value, str):
        try:
            return date.fromisoformat(value)
        except ValueError:
            return None
    return None


def serialize_trip_summary(trip: TripPlan) -> TripListItem:
    plan = trip.plan_data or {}
    budget_total = float((plan.get("budget") or {}).get("total") or 0)
    planner_mode = str(plan.get("planner_mode") or "demo")
    return TripListItem(
        id=trip.id,
        title=trip.title,
        destination=trip.destination,
        start_date=trip.start_date,
        end_date=trip.end_date,
        created_at=trip.created_at,
        updated_at=trip.updated_at,
        budget_total=budget_total,
        planner_mode=planner_mode,
    )


def serialize_trip(trip: TripPlan) -> TripRead:
    return TripRead(
        id=trip.id,
        title=trip.title,
        destination=trip.destination,
        start_date=trip.start_date,
        end_date=trip.end_date,
        created_at=trip.created_at,
        updated_at=trip.updated_at,
        plan=trip.plan_data or {},
    )
