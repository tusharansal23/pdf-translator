import os
import json
import time
import hmac
import hashlib

import httpx

from datetime import datetime, timezone

from dotenv import load_dotenv

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Request
)

from pydantic import BaseModel

from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from database import get_db
from auth import get_current_user
from models import User, PaddleWebhookEvent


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


# Subscription plans and their Paddle price IDs
PLAN_CONFIG = {
    "pro": {
        "price_id": os.getenv("PADDLE_PRO_PRICE_ID"),
        "translation_limit": 100
    },
    "business": {
        "price_id": os.getenv("PADDLE_BUSINESS_PRICE_ID"),
        "translation_limit": 500
    }
}


class CheckoutRequest(BaseModel):
    plan: str


def parse_paddle_datetime(value):
    if not value:
        return None

    return datetime.fromisoformat(
        value.replace("Z", "+00:00")
    )


def verify_paddle_signature(
    raw_body: bytes,
    signature_header: str,
    secret: str
):
    if not signature_header:
        return False

    timestamp = None
    signatures = []

    for part in signature_header.split(";"):
        if "=" not in part:
            continue

        key, value = part.split("=", 1)

        if key == "ts":
            timestamp = value

        elif key == "h1":
            signatures.append(value)

    if not timestamp or not signatures:
        return False

    try:
        timestamp_int = int(timestamp)
    except ValueError:
        return False

    # Reject requests older than 5 minutes
    if abs(time.time() - timestamp_int) > 300:
        return False

    signed_payload = (
        timestamp.encode("utf-8")
        + b":"
        + raw_body
    )

    expected_signature = hmac.new(
        secret.encode("utf-8"),
        signed_payload,
        hashlib.sha256
    ).hexdigest()

    return any(
        hmac.compare_digest(
            expected_signature,
            received_signature
        )
        for received_signature in signatures
    )


def get_plan_from_price_id(price_id):
    for plan_name, config in PLAN_CONFIG.items():

        if config["price_id"] == price_id:
            return plan_name

    return None


# --------------------------------------------------
# CREATE CHECKOUT / UPDATE SUBSCRIPTION
# --------------------------------------------------

@router.post("/create-checkout")
async def create_checkout(
    request: CheckoutRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    if request.plan not in PLAN_CONFIG:
        raise HTTPException(
            status_code=400,
            detail="Invalid subscription plan"
        )

    price_id = PLAN_CONFIG[request.plan]["price_id"]

    if not price_id:
        raise HTTPException(
            status_code=500,
            detail="Price ID is not configured"
        )

    api_key = os.getenv("PADDLE_API_KEY", "").strip()
    api_key = api_key.strip('"').strip("'")

    if api_key.lower().startswith("bearer "):
        api_key = api_key[7:].strip()

    environment = os.getenv("PADDLE_ENVIRONMENT", "sandbox").lower()

    expected_prefix = (
        "pdl_sdbx_apikey_"
        if environment == "sandbox"
        else "pdl_live_apikey_"
    )

    if not api_key.startswith(expected_prefix):
        raise HTTPException(
            status_code=500,
            detail="Invalid Paddle API key format"
        )

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "Paddle-Version": "1"
    }

    try:

        # --------------------------------------------------
        # CHECK EXISTING SUBSCRIPTION
        # --------------------------------------------------

        if current_user.provider_subscription_id:

            subscription_id = current_user.provider_subscription_id

            async with httpx.AsyncClient(timeout=30.0) as client:

                response = await client.get(
                    f"{PADDLE_API_BASE}/subscriptions/{subscription_id}",
                    headers=headers
                )

                if response.status_code != 200:
                    print(
                        "Paddle subscription lookup error:",
                        response.text
                    )

                    raise HTTPException(
                        status_code=502,
                        detail="Could not verify your existing subscription. Please try again."
                    )

                subscription = response.json().get("data", {})

                # Verify that this subscription belongs to this user.
                paddle_customer_id = subscription.get("customer_id")

                if (
                    current_user.provider_customer_id
                    and paddle_customer_id
                    != current_user.provider_customer_id
                ):
                    raise HTTPException(
                        status_code=403,
                        detail="Subscription ownership verification failed"
                    )

                subscription_status = subscription.get("status")

                # --------------------------------------------------
                # ACTIVE SUBSCRIPTION: UPDATE EXISTING PLAN
                # --------------------------------------------------

                if subscription_status == "active":

                    existing_items = subscription.get("items", [])

                    current_plan = None

                    for item in existing_items:
                        existing_price = item.get("price") or {}
                        existing_price_id = existing_price.get("id")

                        detected_plan = get_plan_from_price_id(
                            existing_price_id
                        )

                        if detected_plan:
                            current_plan = detected_plan
                            break

                    if current_plan == request.plan:
                        return {
                            "success": True,
                            "action": "unchanged",
                            "plan": request.plan,
                            "message": "You are already subscribed to this plan."
                        }

                    # Preserve other subscription items, such as add-ons.
                    # Replace the existing plan item with the requested plan.
                    updated_items = []
                    plan_item_added = False

                    for item in existing_items:

                        existing_price = item.get("price") or {}
                        existing_price_id = existing_price.get("id")

                        detected_plan = get_plan_from_price_id(
                            existing_price_id
                        )

                        if detected_plan:

                            if not plan_item_added:
                                updated_items.append({
                                    "price_id": price_id,
                                    "quantity": 1
                                })
                                plan_item_added = True

                            continue

                        if existing_price_id:
                            updated_items.append({
                                "price_id": existing_price_id,
                                "quantity": item.get("quantity", 1)
                            })

                    if not plan_item_added:
                        updated_items.append({
                            "price_id": price_id,
                            "quantity": 1
                        })

                    # Clear any pending scheduled change separately.
                    # Paddle does not allow this field to be combined
                    # with other subscription updates.
                    if subscription.get("scheduled_change") is not None:

                        clear_schedule_response = await client.patch(
                            f"{PADDLE_API_BASE}/subscriptions/{subscription_id}",
                            json={"scheduled_change": None},
                            headers=headers
                        )

                        if clear_schedule_response.status_code not in (200, 201):

                            print(
                                "Paddle scheduled change clearing error:",
                                clear_schedule_response.text
                            )

                            raise HTTPException(
                                status_code=502,
                                detail="Could not clear the pending subscription change. Your existing plan has not been changed."
                            )

                    # Apply the requested plan change.
                    update_payload = {
                        "items": updated_items,
                        "proration_billing_mode": "prorated_immediately",
                        "on_payment_failure": "prevent_change"
                    }

                    update_response = await client.patch(
                        f"{PADDLE_API_BASE}/subscriptions/{subscription_id}",
                        json=update_payload,
                        headers=headers
                    )

                    if update_response.status_code not in (200, 201):

                        print(
                            "Paddle subscription update error:",
                            update_response.text
                        )

                        raise HTTPException(
                            status_code=502,
                            detail="Paddle could not apply the plan change. Your existing subscription has not been changed."
                        )

                    return {
                        "success": True,
                        "action": "updated",
                        "plan": request.plan,
                        "message": "Your subscription plan has been updated."
                    }

                # --------------------------------------------------
                # CANCELED SUBSCRIPTION: ALLOW NEW CHECKOUT
                # --------------------------------------------------

                elif subscription_status == "canceled":

                    current_user.provider_subscription_id = None
                    current_user.plan = "free"
                    current_user.subscription_status = "free"
                    current_user.translation_limit = 5
                    current_user.billing_period_start = None
                    current_user.billing_period_end = None

                    db.commit()

                else:

                    raise HTTPException(
                        status_code=409,
                        detail=(
                            f"Your existing subscription is currently "
                            f"{subscription_status}. Please resolve its "
                            f"status before changing plans."
                        )
                    )

        # --------------------------------------------------
        # NO ACTIVE SUBSCRIPTION: CREATE NEW CHECKOUT
        # --------------------------------------------------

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

        async with httpx.AsyncClient(timeout=30.0) as client:

            response = await client.post(
                f"{PADDLE_API_BASE}/transactions",
                json=payload,
                headers=headers
            )

        if response.status_code not in (200, 201):

            print(
                "Paddle transaction error:",
                response.text
            )

            raise HTTPException(
                status_code=502,
                detail="Unable to create Paddle checkout"
            )

        transaction = response.json().get("data", {})
        transaction_id = transaction.get("id")

        if not transaction_id:
            raise HTTPException(
                status_code=502,
                detail="Paddle did not return a transaction ID"
            )

        return {
            "success": True,
            "action": "checkout",
            "transaction_id": transaction_id,
            "plan": request.plan
        }

    except httpx.RequestError as error:

        print("Paddle connection error:", str(error))

        raise HTTPException(
            status_code=503,
            detail="Could not connect to Paddle"
        )


# PADDLE WEBHOOK
# --------------------------------------------------

@router.post("/webhook")
async def paddle_webhook(
    request: Request,
    db: Session = Depends(get_db)
):

    secret = os.getenv(
        "PADDLE_WEBHOOK_SECRET",
        ""
    ).strip()

    if not secret:
        raise HTTPException(
            status_code=500,
            detail="Paddle webhook secret is not configured"
        )

    # Read the original request body.
    # Do not parse JSON before signature verification.
    raw_body = await request.body()

    signature = request.headers.get(
        "Paddle-Signature",
        ""
    )

    if not verify_paddle_signature(
        raw_body,
        signature,
        secret
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid Paddle webhook signature"
        )

    try:
        event = json.loads(raw_body)

    except json.JSONDecodeError:

        raise HTTPException(
            status_code=400,
            detail="Invalid webhook JSON"
        )

    event_id = event.get("event_id")
    event_type = event.get("event_type")
    event_data = event.get("data", {})

    if not event_id or not event_type:
        raise HTTPException(
            status_code=400,
            detail="Invalid Paddle event"
        )

    # Record the event before processing.
    # Unique event_id prevents duplicate processing.
    webhook_record = PaddleWebhookEvent(
        event_id=event_id,
        event_type=event_type
    )

    try:

        db.add(webhook_record)
        db.flush()

    except IntegrityError:

        db.rollback()

        return {
            "success": True,
            "message": "Event already processed"
        }

    try:

        # We only update subscription data here.
        # transaction.completed is acknowledged,
        # but does not independently grant access.
        if not event_type.startswith("subscription."):

            db.commit()

            return {
                "success": True,
                "message": "Event received"
            }

        subscription_id = event_data.get("id")

        custom_data = event_data.get("custom_data") or {}

        user_id = custom_data.get("user_id")

        user = None

        # First try matching the existing subscription ID.
        if subscription_id:

            user = (
                db.query(User)
                .filter(
                    User.provider_subscription_id
                    == subscription_id
                )
                .with_for_update()
                .first()
            )

        # For a new subscription, use the user ID
        # passed through checkout custom_data.
        if (
            not user
            and event_type == "subscription.created"
            and user_id
        ):

            try:
                user_id = int(user_id)

            except (TypeError, ValueError):

                raise HTTPException(
                    status_code=400,
                    detail="Invalid user ID in Paddle event"
                )

            user = (
                db.query(User)
                .filter(User.id == user_id)
                .with_for_update()
                .first()
            )

        if not user:

            # Only subscription.created may establish a new
            # subscription-to-user association using custom_data.
            # Ignore unmatched updates/cancellations.
            if event_type != "subscription.created":
                db.commit()

                return {
                    "success": True,
                    "message": "Unmatched subscription event ignored"
                }

            raise HTTPException(
                status_code=400,
                detail="Could not identify new subscription owner"
            )

        # If a different subscription is already associated with
        # this user, compare creation dates before accepting a new one.
        if (
            subscription_id
            and user.provider_subscription_id
            and user.provider_subscription_id != subscription_id
        ):

            # Updates and cancellations must match the current
            # subscription. Only subscription.created can replace it.
            if event_type != "subscription.created":
                print(
                    f"Ignoring stale Paddle event: {event_type}, "
                    f"subscription_id={subscription_id}"
                )

                db.commit()

                return {
                    "success": True,
                    "message": "Stale subscription event ignored"
                }

            incoming_created = parse_paddle_datetime(
                event_data.get("created_at")
            )

            api_key = os.getenv("PADDLE_API_KEY", "").strip()
            api_key = api_key.strip('"').strip("'")

            if api_key.lower().startswith("bearer "):
                api_key = api_key[7:].strip()

            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "Paddle-Version": "1"
            }

            try:
                async with httpx.AsyncClient(timeout=30.0) as client:
                    existing_response = await client.get(
                        f"{PADDLE_API_BASE}/subscriptions/"
                        f"{user.provider_subscription_id}",
                        headers=headers
                    )

            except httpx.RequestError as error:
                print("Paddle subscription comparison failed:", str(error))
                raise HTTPException(
                    status_code=503,
                    detail="Could not verify subscription order"
                )

            if existing_response.status_code != 200:
                print(
                    "Paddle existing subscription lookup failed:",
                    existing_response.status_code,
                    existing_response.text
                )
                raise HTTPException(
                    status_code=503,
                    detail="Could not verify existing subscription"
                )

            existing_data = existing_response.json().get("data", {})

            existing_created = parse_paddle_datetime(
                existing_data.get("created_at")
            )

            if not incoming_created or not existing_created:
                raise HTTPException(
                    status_code=503,
                    detail="Could not compare subscription creation dates"
                )

            if incoming_created <= existing_created:
                print(
                    f"Ignoring older subscription.created event: "
                    f"incoming={subscription_id}, "
                    f"current={user.provider_subscription_id}"
                )

                db.commit()

                return {
                    "success": True,
                    "message": "Older subscription event ignored"
                }

            print(
                f"Accepting newer subscription: "
                f"{subscription_id} replaces "
                f"{user.provider_subscription_id}"
            )

        status = event_data.get("status")

        customer_id = event_data.get("customer_id")

        current_period = (
            event_data.get("current_billing_period") or {}
        )

        period_start = parse_paddle_datetime(
            current_period.get("starts_at")
        )

        period_end = parse_paddle_datetime(
            current_period.get("ends_at")
        )

        # Save Paddle customer/subscription references.
        user.payment_provider = "paddle"

        user.provider_customer_id = customer_id

        user.provider_subscription_id = subscription_id

        # --------------------------------------------------
        # CANCELED SUBSCRIPTION
        # --------------------------------------------------

        if status == "canceled":

            user.plan = "free"

            user.subscription_status = "free"

            user.translation_limit = 5

            user.billing_period_start = None

            user.billing_period_end = None

            # Clear the subscription reference so a new checkout
            # can be created after cancellation takes effect.
            user.provider_subscription_id = None

        # --------------------------------------------------
        # ACTIVE SUBSCRIPTION
        # --------------------------------------------------

        elif status == "active":

            items = event_data.get("items", [])

            price_id = None

            for item in items:

                price = item.get("price") or {}

                price_id = price.get("id")

                if price_id:
                    break

            plan = get_plan_from_price_id(price_id)

            if not plan:

                print(
                    "Unknown Paddle price ID:",
                    price_id
                )

                db.commit()

                return {
                    "success": True,
                    "message": "Unknown price; subscription not activated"
                }

            config = PLAN_CONFIG[plan]

            # Reset monthly usage only when a new
            # billing period begins.
            if (
                period_start
                and user.billing_period_start != period_start
            ):
                user.translations_used = 0

            user.plan = plan

            user.subscription_status = "active"

            user.translation_limit = config[
                "translation_limit"
            ]

            user.billing_period_start = period_start

            user.billing_period_end = period_end

        # --------------------------------------------------
        # OTHER SUBSCRIPTION STATES
        # --------------------------------------------------

        else:

            # Examples: past_due, paused, trialing.
            # Keep the plan information but update status.
            # Your existing translation endpoint requires
            # status == active before allowing paid usage.
            user.subscription_status = status or "unknown"

            if period_start:
                user.billing_period_start = period_start

            if period_end:
                user.billing_period_end = period_end

        db.commit()

        print(
            f"Paddle event processed: {event_type}, "
            f"user_id={user.id}, status={status}"
        )

        return {
            "success": True,
            "message": "Webhook processed successfully"
        }

    except HTTPException:

        db.rollback()

        raise

    except Exception as error:

        db.rollback()

        print(
            "Paddle webhook processing error:",
            str(error)
        )

        raise HTTPException(
            status_code=500,
            detail="Webhook processing failed"
        )