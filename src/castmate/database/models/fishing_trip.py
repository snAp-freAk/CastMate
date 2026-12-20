from __future__ import annotations

from datetime import date, datetime, time
from typing import TYPE_CHECKING

from sqlalchemy import Date, DateTime, ForeignKey, String, Text, Time, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from castmate.database.base import Base

if TYPE_CHECKING:
    from castmate.database.models.fishing_spot import FishingSpot
    from castmate.database.models.fishing_technique import FishingTechnique


class FishingTrip(Base):
    __tablename__ = "fishing_trips"

    id: Mapped[int] = mapped_column(primary_key=True)

    name: Mapped[str | None] = mapped_column(
        String(120),
        nullable=True,
    )

    fishing_date: Mapped[date] = mapped_column(
        Date,
        nullable=False,
    )

    start_time: Mapped[time | None] = mapped_column(
        Time,
        nullable=True,
    )

    end_time: Mapped[time | None] = mapped_column(
        Time,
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

    techniques: Mapped[list[FishingTechnique]] = relationship(
        secondary="fishing_trip_techniques",
        back_populates="trips",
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
