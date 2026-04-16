from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
import stripe
from datetime import datetime

from app.database import get_db
from app.models import User, Subscription
from app.routers.auth import get_current_user
from app.config import settings

router = APIRouter()
stripe.api_key = settings.stripe_secret_key

@router.post("/create-checkout-session")
async def create_checkout_session(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a Stripe checkout session for Pro subscription"""
    try:
        # Check if user already has a subscription
        if current_user.subscription and current_user.subscription.status == "active":
            raise HTTPException(status_code=400, detail="User already has an active subscription")
        
        # Create or retrieve Stripe customer
        if current_user.subscription and current_user.subscription.stripe_customer_id:
            customer_id = current_user.subscription.stripe_customer_id
        else:
            customer = stripe.Customer.create(
                email=current_user.email,
                metadata={"user_id": current_user.id}
            )
            customer_id = customer.id
        
        # Create checkout session
        checkout_session = stripe.checkout.Session.create(
            customer=customer_id,
            payment_method_types=["card"],
            line_items=[{
                "price_data": {
                    "currency": "usd",
                    "product_data": {
                        "name": "Privacy Compliance Autopilot Pro",
                        "description": "Unlimited service monitoring, auto-generated deletion requests, and priority breach alerts"
                    },
                    "unit_amount": 900,  # $9.00
                    "recurring": {
                        "interval": "month"
                    }
                },
                "quantity": 1
            }],
            mode="subscription",
            success_url=f"{settings.frontend_url}/success?session_id={{CHECKOUT_SESSION_ID}}",
            cancel_url=f"{settings.frontend_url}/cancel",
            metadata={"user_id": current_user.id}
        )
        
        return {"checkout_url": checkout_session.url}
    
    except stripe.error.StripeError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/success")
async def payment_success(
    session_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Handle successful payment"""
    try:
        session = stripe.checkout.Session.retrieve(session_id)
        
        if session.payment_status == "paid":
            # Retrieve subscription details
            subscription = stripe.Subscription.retrieve(session.subscription)
            
            # Update or create subscription record
            user_subscription = current_user.subscription
            if not user_subscription:
                user_subscription = Subscription(user_id=current_user.id)
                db.add(user_subscription)
            
            user_subscription.stripe_customer_id = session.customer
            user_subscription.stripe_subscription_id = session.subscription
            user_subscription.status = subscription.status
            user_subscription.current_period_start = datetime.fromtimestamp(subscription.current_period_start)
            user_subscription.current_period_end = datetime.fromtimestamp(subscription.current_period_end)
            
            # Upgrade user to Pro
            current_user.is_pro = True
            
            db.commit()
            
            return {"message": "Subscription activated successfully"}
        else:
            raise HTTPException(status_code=400, detail="Payment not completed")
    
    except stripe.error.StripeError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/cancel")
async def payment_cancelled():
    """Handle cancelled payment"""
    return {"message": "Payment cancelled"}

@router.post("/webhook")
async def stripe_webhook(request: Request, db: Session = Depends(get_db)):
    """Handle Stripe webhooks for subscription events"""
    payload = await request.body()
    sig_header = request.headers.get("stripe-signature")
    
    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, settings.stripe_webhook_secret
        )
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid payload")
    except stripe.error.SignatureVerificationError:
        raise HTTPException(status_code=400, detail="Invalid signature")
    
    # Handle subscription events
    if event["type"] == "customer.subscription.updated":
        subscription_data = event["data"]["object"]
        
        # Find user by subscription ID
        user_subscription = db.query(Subscription).filter(
            Subscription.stripe_subscription_id == subscription_data["id"]
        ).first()
        
        if user_subscription:
            user_subscription.status = subscription_data["status"]
            user_subscription.current_period_start = datetime.fromtimestamp(subscription_data["current_period_start"])
            user_subscription.current_period_end = datetime.fromtimestamp(subscription_data["current_period_end"])
            user_subscription.cancel_at_period_end = subscription_data.get("cancel_at_period_end", False)
            
            # Update user Pro status
            user = db.query(User).filter(User.id == user_subscription.user_id).first()
            if user:
                user.is_pro = subscription_data["status"] == "active"
            
            db.commit()
    
    elif event["type"] == "customer.subscription.deleted":
        subscription_data = event["data"]["object"]
        
        user_subscription = db.query(Subscription).filter(
            Subscription.stripe_subscription_id == subscription_data["id"]
        ).first()
        
        if user_subscription:
            user_subscription.status = "canceled"
            
            user = db.query(User).filter(User.id == user_subscription.user_id).first()
            if user:
                user.is_pro = False
            
            db.commit()
    
    return {"status": "success"}
