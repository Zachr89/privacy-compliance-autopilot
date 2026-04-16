from pydantic import BaseModel
from typing import List, Dict, Any

class PrivacyScore(BaseModel):
    overall_score: int  # 0-100
    connected_services: int
    recent_breaches: int
    pending_tos_changes: int
    deletion_requests_sent: int
    recommendations: List[str]
    risk_factors: List[Dict[str, Any]]
