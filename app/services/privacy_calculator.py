from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import List, Dict, Any

from app.models import User, ConnectedService, BreachAlert, ToSChange, DeletionRequest
from app.schemas import PrivacyScore

def calculate_privacy_score(user: User, db: Session) -> PrivacyScore:
    """Calculate comprehensive privacy health score for a user"""
    
    # Base score starts at 100
    score = 100
    risk_factors = []
    recommendations = []
    
    # Count connected services
    connected_services = db.query(ConnectedService).filter(
        ConnectedService.user_id == user.id
    ).count()
    
    # Deduct points for each connected service (more connections = more risk)
    if connected_services > 5:
        score -= (connected_services - 5) * 3
        risk_factors.append({
            "factor": "High service count",
            "impact": -((connected_services - 5) * 3),
            "description": f"{connected_services} services connected increases exposure"
        })
        recommendations.append("Consider disconnecting unused services to reduce your attack surface")
    
    # Recent breaches (last 90 days)
    recent_breaches = db.query(BreachAlert).filter(
        BreachAlert.user_id == user.id,
        BreachAlert.created_at >= datetime.utcnow() - timedelta(days=90)
    ).count()
    
    if recent_breaches > 0:
        score -= recent_breaches * 10
        risk_factors.append({
            "factor": "Recent breaches",
            "impact": -(recent_breaches * 10),
            "description": f"Found in {recent_breaches} data breach(es) in the last 90 days"
        })
        recommendations.append("Generate and send deletion requests for breached services immediately")
    
    # Pending ToS changes
    pending_tos = db.query(ToSChange).filter(
        ToSChange.user_id == user.id,
        ToSChange.notified == False,
        ToSChange.affects_privacy == True
    ).count()
    
    if pending_tos > 0:
        score -= pending_tos * 5
        risk_factors.append({
            "factor": "Unreviewed privacy policy changes",
            "impact": -(pending_tos * 5),
            "description": f"{pending_tos} services have updated their privacy policies"
        })
        recommendations.append("Review recent privacy policy changes and consider opting out")
    
    # Deletion requests sent (positive indicator)
    deletion_requests = db.query(DeletionRequest).filter(
        DeletionRequest.user_id == user.id,
        DeletionRequest.status.in_(["sent", "completed"])
    ).count()
    
    # Add bonus points for proactive deletion requests (max +15)
    bonus = min(deletion_requests * 5, 15)
    score += bonus
    if bonus > 0:
        risk_factors.append({
            "factor": "Active privacy management",
            "impact": bonus,
            "description": f"Sent {deletion_requests} deletion request(s)"
        })
    
    # Ensure score stays in 0-100 range
    score = max(0, min(100, score))
    
    # Add general recommendations
    if score < 50:
        recommendations.insert(0, "URGENT: Your privacy exposure is high. Take immediate action.")
    elif score < 70:
        recommendations.insert(0, "Your privacy health needs attention. Review recommendations below.")
    
    if not user.is_pro and connected_services >= 3:
        recommendations.append("Upgrade to Pro to monitor unlimited services and auto-send deletion requests")
    
    return PrivacyScore(
        overall_score=score,
        connected_services=connected_services,
        recent_breaches=recent_breaches,
        pending_tos_changes=pending_tos,
        deletion_requests_sent=deletion_requests,
        recommendations=recommendations,
        risk_factors=risk_factors
    )
