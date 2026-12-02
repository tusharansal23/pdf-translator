import os

import httpx
from dotenv import load_dotenv
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from database import get_db
from auth import get_current_user
from models import User


load_dotenv()

router = APIRouter(
    prefix="/paddle",
    tags=["Paddle Payments"]
)

PADDLE_API_BASE = (
    "https://sandbox-api.paddle.com"
    if os.getenv("PADDLE_ENVIRONMENT", "sandbox") == "sandbox"
    else "https://api.paddle.com"
)


class CheckoutRequest(BaseModel):
    plan: str


@router.post("/create-checkout")
async def create_checkout(
    request: CheckoutRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Only allow paid plans
    price_ids = {
        "pro": os.getenv("PADDLE_PRO_PRICE_ID"),
        "business": os.getenv("PADDLE_BUSINESS_PRICE_ID")
    }

    if request.plan not in price_ids:
        raise HTTPException(
            status_code=400,
            detail="Invalid subscription plan"
        )

    price_id = price_ids[request.plan]

    if not price_id:
        raise HTTPException(
            status_code=500,
            detail="Price ID is not configured"
        )

    api_key = os.getenv("PADDLE_API_KEY", "").strip()

    # Remove accidental quotes
    api_key = api_key.strip('"').strip("'")

    # Prevent duplicate Bearer prefix
    if api_key.lower().startswith("bearer "):
        api_key = api_key[7:].strip()

    if not api_key.startswith("pdl_sdbx_apikey_"):
        raise HTTPException(
            status_code=500,
            detail="Invalid Paddle Sandbox API key format"
        )

    payload = {
        "items": [
            {
                "price_id": price_id,
                "quantity": 1
            }
        ],
        "custom_data": {
            "user_id": str(current_user.id),
            "plan": request.plan
        }
    }

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "Paddle-Version": "1"
    }

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{PADDLE_API_BASE}/transactions",
                json=payload,
                headers=headers
            )

        if response.status_code not in (200, 201):
            print("Paddle transaction error:", response.text)

            raise HTTPException(
                status_code=502,
                detail="Unable to create Paddle checkout"
            )

        result = response.json()
        transaction = result.get("data", {})

        transaction_id = transaction.get("id")

        if not transaction_id:
            raise HTTPException(
                status_code=502,
                detail="Paddle did not return a transaction ID"
            )

        return {
            "success": True,
            "transaction_id": transaction_id,
            "plan": request.plan
        }

    except httpx.RequestError:
        raise HTTPException(
            status_code=503,
            detail="Could not connect to Paddle"
        )