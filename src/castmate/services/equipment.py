from datetime import date

from sqlalchemy.orm import Session, sessionmaker

from castmate.database.models import (
    Equipment,
    ReelSpecifications,
    RodSpecifications,
)
from castmate.database.repositories import EquipmentRepository


class EquipmentService:
    """Business operations for fishing equipment."""

    def __init__(self, session_factory: sessionmaker[Session]) -> None:
        self.session_factory = session_factory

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

        with self.session_factory.begin() as session:
            repository = EquipmentRepository(session)

            return repository.create(
                name=name,
                category=category,
                brand=brand,
                model=model,
                description=description,
                purchase_date=purchase_date,
                purchase_price=purchase_price,
                is_active=is_active,
            )

    def get_by_id(self, equipment_id: int) -> Equipment | None:
        """Retrieve equipment by ID."""

        with self.session_factory() as session:
            repository = EquipmentRepository(session)
            return repository.get_by_id(equipment_id)

    def get_all(self) -> list[Equipment]:
        """Retrieve all equipment."""

        with self.session_factory() as session:
            repository = EquipmentRepository(session)
            return repository.get_all()

    def get_by_category(self, category: str) -> list[Equipment]:
        """Retrieve equipment matching a category."""

        with self.session_factory() as session:
            repository = EquipmentRepository(session)
            return repository.get_by_category(category)

    def update(
        self,
        equipment_id: int,
        **changes: object,
    ) -> Equipment:
        """Update an existing equipment record."""

        with self.session_factory.begin() as session:
            repository = EquipmentRepository(session)

            equipment = repository.get_by_id(equipment_id)

            if equipment is None:
                raise ValueError(f"Equipment {equipment_id} does not exist")

            return repository.update(equipment, **changes)

    def delete(self, equipment_id: int) -> None:
        """Delete equipment without catch history."""

        with self.session_factory.begin() as session:
            repository = EquipmentRepository(session)

            equipment = repository.get_by_id(equipment_id)

            if equipment is None:
                raise ValueError(f"Equipment {equipment_id} does not exist")

            repository.delete(equipment)

    def add_rod_specifications(
        self,
        equipment_id: int,
        **specifications: object,
    ) -> RodSpecifications:
        """Add rod-specific specifications to equipment."""

        with self.session_factory.begin() as session:
            repository = EquipmentRepository(session)

            return repository.add_rod_specifications(
                equipment_id=equipment_id,
                **specifications,
            )

    def add_reel_specifications(
        self,
        equipment_id: int,
        **specifications: object,
    ) -> ReelSpecifications:
        """Add reel-specific specifications to equipment."""

        with self.session_factory.begin() as session:
            repository = EquipmentRepository(session)

            return repository.add_reel_specifications(
                equipment_id=equipment_id,
                **specifications,
            )
