from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from castmate.database.base import Base

if TYPE_CHECKING:
    from castmate.database.models.fishing_spot import FishingSpot


class BodyOfWater(Base):
    __tablename__ = "bodies_of_water"

    id: Mapped[int] = mapped_column(primary_key=True)

    name: Mapped[str] = mapped_column(
        String(120),
        nullable=False,
    )

    water_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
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

    fishing_spots: Mapped[list[FishingSpot]] = relationship(
        back_populates="body_of_water",
    )

    def __repr__(self) -> str:
        return (
            f"BodyOfWater(id={self.id!r}, "
            f"name={self.name!r}, "
            f"water_type={self.water_type!r})"
        )
