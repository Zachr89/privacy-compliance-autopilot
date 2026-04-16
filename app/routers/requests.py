from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime, timedelta

from app.database import get_db
from app.models import User, DeletionRequest, ConnectedService
from app.models.deletion_request import RequestType, RequestStatus
from app.schemas import DeletionRequestCreate, DeletionRequestResponse
from app.routers.auth import get_current_user
from app.services.letter_generator import generate_deletion_letter

router = APIRouter()

@router.post("/generate", response_model=DeletionRequestResponse)
async def generate_request(
    request_data: DeletionRequestCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Generate a GDPR/CCPA deletion request letter"""
    # Check if user has connected this service
    service = db.query(ConnectedService).filter(
        ConnectedService.user_id == current_user.id,
        ConnectedService.service_name == request_data.service_name
    ).first()
    
    # Free users can only monitor 3 services
    if not current_user.is_pro:
        request_count = db.query(DeletionRequest).filter(
            DeletionRequest.user_id == current_user.id
        ).count()
        if request_count >= 3:
            raise HTTPException(
                status_code=403,
                detail="Free tier limited to 3 deletion requests. Upgrade to Pro for unlimited."
            )
    
    # Generate the letter
    letter = generate_deletion_letter(
        service_name=request_data.service_name,
        user_name=current_user.full_name or current_user.email,
        user_email=current_user.email,
        request_type=request_data.request_type
    )
    
    # Calculate response deadline
    if request_data.request_type == "gdpr":
        deadline = datetime.utcnow() + timedelta(days=30)
    else:  # CCPA
        deadline = datetime.utcnow() + timedelta(days=45)
    
    # Create request record
    deletion_request = DeletionRequest(
        user_id=current_user.id,
        service_name=request_data.service_name,
        request_type=RequestType(request_data.request_type),
        status=RequestStatus.GENERATED,
        generated_letter=letter,
        recipient_email=request_data.recipient_email,
        response_deadline=deadline
    )
    
    db.add(deletion_request)
    db.commit()
    db.refresh(deletion_request)
    
    return deletion_request

@router.get("", response_model=List[DeletionRequestResponse])
async def list_requests(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List all deletion requests for current user"""
    requests = db.query(DeletionRequest).filter(
        DeletionRequest.user_id == current_user.id
    ).order_by(DeletionRequest.created_at.desc()).all()
    return requests

@router.patch("/{request_id}", response_model=DeletionRequestResponse)
async def update_request_status(
    request_id: int,
    status: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update deletion request status"""
    request = db.query(DeletionRequest).filter(
        DeletionRequest.id == request_id,
        DeletionRequest.user_id == current_user.id
    ).first()
    
    if not request:
        raise HTTPException(status_code=404, detail="Request not found")
    
    try:
        request.status = RequestStatus(status)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid status")
    
    if status == "sent":
        request.submitted_at = datetime.utcnow()
    elif status == "completed":
        request.completed_at = datetime.utcnow()
    
    db.commit()
    db.refresh(request)
    
    return request
