from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
import httpx
from datetime import datetime, timedelta

from app.database import get_db
from app.models import User, ConnectedService
from app.schemas import ServiceConnect, ServiceResponse
from app.routers.auth import get_current_user
from app.config import settings
from app.services.oauth_helpers import encrypt_token, decrypt_token

router = APIRouter()

@router.get("", response_model=List[ServiceResponse])
async def list_services(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List all connected services for current user"""
    services = db.query(ConnectedService).filter(
        ConnectedService.user_id == current_user.id
    ).all()
    return services

@router.post("/google/connect")
async def connect_google(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Initiate Google OAuth flow"""
    auth_url = (
        f"https://accounts.google.com/o/oauth2/v2/auth?"
        f"client_id={settings.google_client_id}&"
        f"redirect_uri={settings.google_redirect_uri}&"
        f"response_type=code&"
        f"scope=openid email profile https://www.googleapis.com/auth/userinfo.profile&"
        f"access_type=offline&"
        f"state={current_user.id}"
    )
    return {"auth_url": auth_url}

@router.get("/google/callback")
async def google_callback(
    code: str,
    state: str,
    db: Session = Depends(get_db)
):
    """Handle Google OAuth callback"""
    user_id = int(state)
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Exchange code for tokens
    async with httpx.AsyncClient() as client:
        token_response = await client.post(
            "https://oauth2.googleapis.com/token",
            data={
                "code": code,
                "client_id": settings.google_client_id,
                "client_secret": settings.google_client_secret,
                "redirect_uri": settings.google_redirect_uri,
                "grant_type": "authorization_code"
            }
        )
        token_data = token_response.json()
    
    if "error" in token_data:
        raise HTTPException(status_code=400, detail=token_data["error"])
    
    # Get user info
    async with httpx.AsyncClient() as client:
        user_info = await client.get(
            "https://www.googleapis.com/oauth2/v2/userinfo",
            headers={"Authorization": f"Bearer {token_data['access_token']}"}
        )
        user_data = user_info.json()
    
    # Store or update service connection
    service = db.query(ConnectedService).filter(
        ConnectedService.user_id == user_id,
        ConnectedService.service_name == "google"
    ).first()
    
    if not service:
        service = ConnectedService(
            user_id=user_id,
            service_name="google"
        )
        db.add(service)
    
    service.service_user_id = user_data.get("id")
    service.access_token = encrypt_token(token_data["access_token"])
    if "refresh_token" in token_data:
        service.refresh_token = encrypt_token(token_data["refresh_token"])
    service.token_expires_at = datetime.utcnow() + timedelta(seconds=token_data.get("expires_in", 3600))
    service.scope = token_data.get("scope", "")
    service.last_sync = datetime.utcnow()
    
    db.commit()
    
    return {"message": "Google account connected successfully", "redirect": f"{settings.frontend_url}/dashboard"}

@router.post("/meta/connect")
async def connect_meta(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Initiate Meta/Facebook OAuth flow"""
    auth_url = (
        f"https://www.facebook.com/v18.0/dialog/oauth?"
        f"client_id={settings.meta_app_id}&"
        f"redirect_uri={settings.meta_redirect_uri}&"
        f"state={current_user.id}&"
        f"scope=email,public_profile"
    )
    return {"auth_url": auth_url}

@router.get("/meta/callback")
async def meta_callback(
    code: str,
    state: str,
    db: Session = Depends(get_db)
):
    """Handle Meta OAuth callback"""
    user_id = int(state)
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Exchange code for access token
    async with httpx.AsyncClient() as client:
        token_response = await client.get(
            "https://graph.facebook.com/v18.0/oauth/access_token",
            params={
                "client_id": settings.meta_app_id,
                "client_secret": settings.meta_app_secret,
                "redirect_uri": settings.meta_redirect_uri,
                "code": code
            }
        )
        token_data = token_response.json()
    
    if "error" in token_data:
        raise HTTPException(status_code=400, detail=token_data["error"]["message"])
    
    # Get user info
    async with httpx.AsyncClient() as client:
        user_info = await client.get(
            "https://graph.facebook.com/me",
            params={
                "fields": "id,name,email",
                "access_token": token_data["access_token"]
            }
        )
        user_data = user_info.json()
    
    # Store service connection
    service = db.query(ConnectedService).filter(
        ConnectedService.user_id == user_id,
        ConnectedService.service_name == "meta"
    ).first()
    
    if not service:
        service = ConnectedService(
            user_id=user_id,
            service_name="meta"
        )
        db.add(service)
    
    service.service_user_id = user_data.get("id")
    service.access_token = encrypt_token(token_data["access_token"])
    service.token_expires_at = datetime.utcnow() + timedelta(seconds=token_data.get("expires_in", 5184000))
    service.last_sync = datetime.utcnow()
    
    db.commit()
    
    return {"message": "Meta account connected successfully", "redirect": f"{settings.frontend_url}/dashboard"}

@router.delete("/{service_id}")
async def disconnect_service(
    service_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Disconnect a service"""
    service = db.query(ConnectedService).filter(
        ConnectedService.id == service_id,
        ConnectedService.user_id == current_user.id
    ).first()
    
    if not service:
        raise HTTPException(status_code=404, detail="Service not found")
    
    db.delete(service)
    db.commit()
    
    return {"message": "Service disconnected successfully"}
