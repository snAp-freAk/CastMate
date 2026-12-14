from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from castmate.database.models.equipment import (
    Equipment,
    ReelSpecifications,
    RodSpecifications,
)
from castmate.database.models.fishing_catch import FishingCatchEquipment


class EquipmentRepository:
    """Persistence operations for fishing equipment."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def create(
        self,
        name: str,
        category: str,
        brand: str | None = None,
        model: str | None = None,
        description: str | None = None,
        purchase_date: date | None = None,
        purchase_price: float | None = None,
        is_active: bool = True,
    ) -> Equipment:
        """Create a new equipment record."""

        equipment = Equipment(
            name=name,
            category=category,
            brand=brand,
            model=model,
            description=description,
            purchase_date=purchase_date,
            purchase_price=purchase_price,
            is_active=is_active,
        )

        self.session.add(equipment)
        self.session.flush()

        return equipment

    def get_by_id(self, equipment_id: int) -> Equipment | None:
        """Retrieve equipment by ID, including its specifications."""

        statement = (
            select(Equipment)
            .where(Equipment.id == equipment_id)
            .options(
                selectinload(Equipment.rod_specifications),
                selectinload(Equipment.reel_specifications),
            )
        )

        return self.session.scalar(statement)

    def get_all(self) -> list[Equipment]:
        """Retrieve all equipment, ordered by category and name."""

        statement = (
            select(Equipment)
            .options(
                selectinload(Equipment.rod_specifications),
                selectinload(Equipment.reel_specifications),
            )
            .order_by(Equipment.category, Equipment.name)
        )

        return list(self.session.scalars(statement).all())

    def get_by_category(self, category: str) -> list[Equipment]:
        """Retrieve equipment matching a category."""

        statement = (
            select(Equipment)
            .where(Equipment.category == category)
            .options(
                selectinload(Equipment.rod_specifications),
                selectinload(Equipment.reel_specifications),
            )
            .order_by(Equipment.name)
        )

        return list(self.session.scalars(statement).all())

    def update(self, equipment: Equipment, **changes) -> Equipment:
        """Update common equipment fields."""

        allowed_fields = {
            "name",
            "category",
            "brand",
            "model",
            "description",
            "purchase_date",
            "purchase_price",
            "is_active",
        }

        invalid_fields = set(changes) - allowed_fields
        if invalid_fields:
            raise ValueError(
                f"Invalid equipment fields: {', '.join(sorted(invalid_fields))}"
            )

        for field, value in changes.items():
            setattr(equipment, field, value)

        self.session.flush()

        return equipment

    def delete(self, equipment: Equipment) -> None:
        """Delete equipment only if it has no catch history."""

        existing_link = self.session.scalar(
            select(FishingCatchEquipment.fishing_catch_id)
            .where(FishingCatchEquipment.equipment_id == equipment.id)
            .limit(1)
        )

        if existing_link is not None:
            raise ValueError(
                f"Equipment {equipment.id} has catch history and cannot be deleted"
            )

        self.session.delete(equipment)
        self.session.flush()

    def add_rod_specifications(
        self,
        equipment_id: int,
        **specifications,
    ) -> RodSpecifications:
        """Add rod-specific specifications to equipment."""

        equipment = self.get_by_id(equipment_id)

        if equipment is None:
            raise ValueError(f"Equipment with ID {equipment_id} does not exist.")

        if equipment.category.lower() != "rod":
            raise ValueError("Rod specifications can only be added to rod equipment.")

        if equipment.rod_specifications is not None:
            raise ValueError("This equipment already has rod specifications.")

        if equipment.reel_specifications is not None:
            raise ValueError("This equipment already has reel specifications.")

        allowed_fields = {
            "length_mm",
            "power",
            "action",
            "sections",
            "transport_length_mm",
            "weight_g",
            "casting_weight_min_g",
            "casting_weight_max_g",
        }

        invalid_fields = set(specifications) - allowed_fields
        if invalid_fields:
            raise ValueError(
                f"Invalid rod specification fields: {', '.join(sorted(invalid_fields))}"
            )

        rod_specifications = RodSpecifications(**specifications)
        equipment.rod_specifications = rod_specifications

        self.session.flush()

        return rod_specifications

    def add_reel_specifications(
        self,
        equipment_id: int,
        **specifications,
    ) -> ReelSpecifications:
        """Add reel-specific specifications to equipment."""

        equipment = self.get_by_id(equipment_id)

        if equipment is None:
            raise ValueError(f"Equipment with ID {equipment_id} does not exist.")

        if equipment.category.lower() != "reel":
            raise ValueError("Reel specifications can only be added to reel equipment.")

        if equipment.reel_specifications is not None:
            raise ValueError("This equipment already has reel specifications.")

        if equipment.rod_specifications is not None:
            raise ValueError("This equipment already has rod specifications.")

        allowed_fields = {
            "gear_ratio",
            "weight_g",
            "bearing_count",
            "max_drag_g",
            "line_capacity_length_m",
            "line_capacity_diameter_mm",
        }

        invalid_fields = set(specifications) - allowed_fields
        if invalid_fields:
            raise ValueError(
                f"Invalid reel specification fields: "
                f"{', '.join(sorted(invalid_fields))}"
            )

        reel_specifications = ReelSpecifications(**specifications)
        equipment.reel_specifications = reel_specifications

        self.session.flush()

        return reel_specifications
