from __future__ import annotations

from datetime import date, datetime
from typing import TYPE_CHECKING

from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from castmate.database.base import Base

if TYPE_CHECKING:
    from castmate.database.models.fishing_catch import (
        FishingCatchEquipment,
    )


class Equipment(Base):
    """Common information for all fishing equipment."""

    __tablename__ = "equipment"

    id: Mapped[int] = mapped_column(primary_key=True)

    name: Mapped[str] = mapped_column(
        String(120),
        nullable=False,
    )

    category: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    brand: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    model: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    purchase_date: Mapped[date | None] = mapped_column(
        Date,
        nullable=True,
    )

    purchase_price: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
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

    rod_specifications: Mapped[RodSpecifications | None] = relationship(
        back_populates="equipment",
        cascade="all, delete-orphan",
        uselist=False,
    )

    reel_specifications: Mapped[ReelSpecifications | None] = relationship(
        back_populates="equipment",
        cascade="all, delete-orphan",
        uselist=False,
    )

    catch_links: Mapped[list[FishingCatchEquipment]] = relationship(
        back_populates="equipment",
        passive_deletes="all",
    )

    def __repr__(self) -> str:
        return (
            f"Equipment(id={self.id!r}, name={self.name!r}, category={self.category!r})"
        )


class RodSpecifications(Base):
    """Specifications specific to fishing rods."""

    __tablename__ = "rod_specifications"

    equipment_id: Mapped[int] = mapped_column(
        ForeignKey("equipment.id"),
        primary_key=True,
    )

    length_mm: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    power: Mapped[str | None] = mapped_column(
        String(30),
        nullable=True,
    )

    action: Mapped[str | None] = mapped_column(
        String(30),
        nullable=True,
    )

    sections: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    transport_length_mm: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    weight_g: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    casting_weight_min_g: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    casting_weight_max_g: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    equipment: Mapped[Equipment] = relationship(
        back_populates="rod_specifications",
    )

    def __repr__(self) -> str:
        return f"RodSpecifications(equipment_id={self.equipment_id!r})"


class ReelSpecifications(Base):
    """Specifications specific to fishing reels."""

    __tablename__ = "reel_specifications"

    equipment_id: Mapped[int] = mapped_column(
        ForeignKey("equipment.id"),
        primary_key=True,
    )

    gear_ratio: Mapped[str | None] = mapped_column(
        String(20),
        nullable=True,
    )

    weight_g: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    bearing_count: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    max_drag_g: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    line_capacity_length_m: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    line_capacity_diameter_mm: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    equipment: Mapped[Equipment] = relationship(
        back_populates="reel_specifications",
    )

    def __repr__(self) -> str:
        return f"ReelSpecifications(equipment_id={self.equipment_id!r})"
