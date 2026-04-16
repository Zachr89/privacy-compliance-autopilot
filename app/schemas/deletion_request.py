from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class DeletionRequestCreate(BaseModel):
    service_name: str
    request_type: str  # "gdpr" or "ccpa"
    recipient_email: Optional[str] = None

class DeletionRequestResponse(BaseModel):
    id: int
    service_name: str
    request_type: str
    status: str
    generated_letter: Optional[str]
    created_at: datetime
    submitted_at: Optional[datetime]
    
    class Config:
        from_attributes = True
