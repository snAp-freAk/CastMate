from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import Column, ForeignKey, String, Table
from sqlalchemy.orm import Mapped, mapped_column, relationship

from castmate.database.base import Base

if TYPE_CHECKING:
    from castmate.database.models.fishing_trip import FishingTrip


fishing_trip_techniques = Table(
    "fishing_trip_techniques",
    Base.metadata,
    Column(
        "fishing_trip_id",
        ForeignKey("fishing_trips.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column(
        "fishing_technique_id",
        ForeignKey("fishing_techniques.id", ondelete="CASCADE"),
        primary_key=True,
    ),
)


class FishingTechnique(Base):
    __tablename__ = "fishing_techniques"

    id: Mapped[int] = mapped_column(primary_key=True)

    name: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        nullable=False,
    )

    trips: Mapped[list[FishingTrip]] = relationship(
        secondary=fishing_trip_techniques,
        back_populates="techniques",
    )

    def __repr__(self) -> str:
        return f"FishingTechnique(id={self.id!r}, name={self.name!r})"
