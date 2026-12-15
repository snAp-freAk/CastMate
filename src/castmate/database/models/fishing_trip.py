from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from castmate.database.base import Base

if TYPE_CHECKING:
    from castmate.database.models.fishing_spot import FishingSpot


class FishingTrip(Base):
    __tablename__ = "fishing_trips"

    id: Mapped[int] = mapped_column(primary_key=True)

    name: Mapped[str | None] = mapped_column(
        String(120),
        nullable=True,
    )

    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )

    ended_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    notes: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    spot_links: Mapped[list[FishingTripSpot]] = relationship(
        back_populates="fishing_trip",
        cascade="all, delete-orphan",
        order_by="FishingTripSpot.visit_order",
    )

    def __repr__(self) -> str:
        return f"FishingTrip(id={self.id!r}, name={self.name!r})"


class FishingTripSpot(Base):
    __tablename__ = "fishing_trip_spots"

    fishing_trip_id: Mapped[int] = mapped_column(
        ForeignKey("fishing_trips.id"),
        primary_key=True,
    )

    fishing_spot_id: Mapped[int] = mapped_column(
        ForeignKey("fishing_spots.id"),
        primary_key=True,
    )

    visit_order: Mapped[int] = mapped_column(
        nullable=False,
        default=0,
    )

    fishing_trip: Mapped[FishingTrip] = relationship(
        back_populates="spot_links",
    )

    fishing_spot: Mapped[FishingSpot] = relationship(
        back_populates="trip_links",
    )

    def __repr__(self) -> str:
        return (
            f"FishingTripSpot("
            f"trip_id={self.fishing_trip_id!r}, "
            f"spot_id={self.fishing_spot_id!r})"
        )
