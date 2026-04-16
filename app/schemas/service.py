from pydantic import BaseModel
from datetime import datetime
from typing import Optional, Dict, Any

class ServiceConnect(BaseModel):
    service_name: str
    authorization_code: Optional[str] = None

class ServiceResponse(BaseModel):
    id: int
    service_name: str
    service_user_id: Optional[str]
    connected_at: datetime
    last_sync: Optional[datetime]
    
    class Config:
        from_attributes = True
