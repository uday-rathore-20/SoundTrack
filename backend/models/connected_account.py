
from datetime import datetime, timezone

from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime,
    ForeignKey,
    UniqueConstraint
)

from sqlalchemy.orm import relationship

from backend.database import Base


class ConnectedAccount(Base):

    __tablename__ = "connected_accounts"

    # Primary Key
    id = Column(Integer, primary_key=True, index=True)

    # Foreign Key
    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    # Music platform
    platform = Column(
        String(50),
        nullable=False,
        default="spotify"
    )

    # Spotify account ID
    platform_user_id = Column(
        String(255),
        nullable=False
    )

    # OAuth credentials
    access_token = Column(
        String(1000),
        nullable=True
    )

    refresh_token = Column(
        String(1000),
        nullable=True
    )

    # OAuth token information
    token_type = Column(
        String(50),
        nullable=True
    )

    scope = Column(
        String(1000),
        nullable=True
    )

    # Token expiration datetime
    token_expiry = Column(
        DateTime(timezone=True),
        nullable=True
    )

    # Account connection date
    connected_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    # Relationship with User
    user = relationship(
        "User",
        back_populates="connected_accounts"
    )

    __table_args__ = (
        UniqueConstraint(
            "platform",
            "platform_user_id",
            name="unique_platform_account"
        ),
    )
