from sqlalchemy import Column, Integer, String, DateTime, Boolean
from sqlalchemy.sql import func

from database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)

    # Plan and usage
    plan = Column(String(20), default="free", nullable=False)
    translations_used = Column(Integer, default=0, nullable=False)
    translation_limit = Column(Integer, default=5, nullable=False)

    # Subscription lifecycle
    subscription_status = Column(
        String(30), default="free", nullable=False
    )

    billing_period_start = Column(DateTime(timezone=True), nullable=True)
    billing_period_end = Column(DateTime(timezone=True), nullable=True)

    # Payment provider details
    payment_provider = Column(String(30), nullable=True)
    provider_customer_id = Column(String(255), nullable=True)
    provider_subscription_id = Column(String(255), nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

class PaddleWebhookEvent(Base):
    __tablename__ = "paddle_webhook_events"

    id = Column(Integer, primary_key=True, index=True)

    event_id = Column(
        String(255),
        unique=True,
        nullable=False,
        index=True
    )

    event_type = Column(String(100), nullable=False)

    processed_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )