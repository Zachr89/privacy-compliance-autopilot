from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models import User, BreachAlert, ToSChange
from app.schemas import BreachResponse, ToSChangeResponse, PrivacyScore
from app.routers.auth import get_current_user
from app.services.privacy_calculator import calculate_privacy_score

router = APIRouter()

@router.get("/breaches", response_model=List[BreachResponse])
async def get_breaches(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all breach alerts for current user"""
    breaches = db.query(BreachAlert).filter(
        BreachAlert.user_id == current_user.id
    ).order_by(BreachAlert.breach_date.desc()).all()
    return breaches

@router.get("/tos-changes", response_model=List[ToSChangeResponse])
async def get_tos_changes(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all ToS change notifications for current user"""
    changes = db.query(ToSChange).filter(
        ToSChange.user_id == current_user.id
    ).order_by(ToSChange.change_date.desc()).all()
    return changes

@router.get("/privacy-score", response_model=PrivacyScore)
async def get_privacy_score(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Calculate and return current privacy health score"""
    return calculate_privacy_score(current_user, db)
