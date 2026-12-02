from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from auth import get_current_user
from models import User


router = APIRouter(
    prefix="/subscription",
    tags=["Subscription"]
)


# Available subscription plans
PLANS = [
    {
        "id": "free",
        "name": "Free",
        "price": 0,
        "currency": "USD",
        "billing_period": "lifetime",
        "translation_limit": 5,
        "max_file_size_mb": 20,
        "features": [
            "5 lifetime translations",
            "PDF preview",
            "Formatting preservation",
            "Standard processing"
        ]
    },
    {
        "id": "pro",
        "name": "Pro",
        "price": 9,
        "currency": "USD",
        "billing_period": "monthly",
        "translation_limit": 100,
        "max_file_size_mb": 50,
        "features": [
            "100 translations per month",
            "PDF preview",
            "Advanced formatting preservation",
            "Priority processing",
            "Translation history"
        ]
    },
    {
        "id": "business",
        "name": "Business",
        "price": 29,
        "currency": "USD",
        "billing_period": "monthly",
        "translation_limit": 500,
        "max_file_size_mb": 100,
        "features": [
            "500 translations per month",
            "PDF preview",
            "Advanced formatting preservation",
            "Priority processing",
            "Translation history",
            "Business support"
        ]
    }
]


# Get all available plans
@router.get("/plans")
def get_plans():
    return {
        "plans": PLANS
    }


# Get current user's subscription
@router.get("/status")
def get_subscription_status(
    current_user: User = Depends(get_current_user)
):
    remaining = max(
        0,
        current_user.translation_limit -
        current_user.translations_used
    )

    return {
        "plan": current_user.plan,
        "subscription_status": current_user.subscription_status,
        "translations_used": current_user.translations_used,
        "translation_limit": current_user.translation_limit,
        "translations_remaining": remaining,
        "billing_period_start": current_user.billing_period_start,
        "billing_period_end": current_user.billing_period_end,
        "payment_provider": current_user.payment_provider
    }