from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Float, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from castmate.database.base import Base

if TYPE_CHECKING:
    from castmate.database.models.body_of_water import BodyOfWater
    from castmate.database.models.fishing_trip import FishingTripSpot


class FishingSpot(Base):
    __tablename__ = "fishing_spots"

    id: Mapped[int] = mapped_column(primary_key=True)

    body_of_water_id: Mapped[int | None] = mapped_column(
        ForeignKey("bodies_of_water.id"),
        nullable=True,
    )

    body_of_water: Mapped[BodyOfWater | None] = relationship(
        back_populates="fishing_spots",
    )

    name: Mapped[str] = mapped_column(
        String(120),
        nullable=False,
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    latitude: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    longitude: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    water_type: Mapped[str | None] = mapped_column(
        String(50),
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

    trip_links: Mapped[list[FishingTripSpot]] = relationship(
        back_populates="fishing_spot",
        cascade="all, delete-orphan",
    )

    def __repr__(self) -> str:
        return f"FishingSpot(id={self.id!r}, name={self.name!r})"
