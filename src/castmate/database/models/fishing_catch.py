from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import (
    DateTime,
    Float,
    ForeignKeyConstraint,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from castmate.database.base import Base

if TYPE_CHECKING:
    from castmate.database.models.fishing_trip import FishingTripSpot


class FishingCatch(Base):
    __tablename__ = "fishing_catches"

    __table_args__ = (
        ForeignKeyConstraint(
            ["fishing_trip_id", "fishing_spot_id"],
            [
                "fishing_trip_spots.fishing_trip_id",
                "fishing_trip_spots.fishing_spot_id",
            ],
            ondelete="RESTRICT",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    fishing_trip_id: Mapped[int] = mapped_column(nullable=False)

    fishing_spot_id: Mapped[int] = mapped_column(nullable=False)

    species: Mapped[str] = mapped_column(
        String(120),
        nullable=False,
    )

    weight: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    length: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    caught_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )

    bait: Mapped[str | None] = mapped_column(
        String(120),
        nullable=True,
    )

    notes: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    photo_path: Mapped[str | None] = mapped_column(
        String(500),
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

    trip_spot: Mapped[FishingTripSpot] = relationship()

    def __repr__(self) -> str:
        return f"FishingCatch(id={self.id!r}, species={self.species!r})"
