from datetime import datetime

from sqlalchemy.orm import Session, sessionmaker

from castmate.database.models import FishingCatch
from castmate.database.repositories import FishingCatchRepository


class FishingCatchService:
    """Business operations for fishing catches."""

    def __init__(self, session_factory: sessionmaker[Session]) -> None:
        self.session_factory = session_factory

    def create(
        self,
        fishing_trip_id: int,
        fishing_spot_id: int,
        species: str,
        caught_at: datetime,
        weight: float | None = None,
        length: float | None = None,
        bait: str | None = None,
        notes: str | None = None,
        photo_path: str | None = None,
    ) -> FishingCatch:
        """Create a fishing catch."""

        with self.session_factory.begin() as session:
            repository = FishingCatchRepository(session)

            return repository.create(
                fishing_trip_id=fishing_trip_id,
                fishing_spot_id=fishing_spot_id,
                species=species,
                caught_at=caught_at,
                weight=weight,
                length=length,
                bait=bait,
                notes=notes,
                photo_path=photo_path,
            )

    def get_by_id(self, catch_id: int) -> FishingCatch | None:
        """Retrieve a fishing catch by ID."""

        with self.session_factory() as session:
            repository = FishingCatchRepository(session)
            return repository.get_by_id(catch_id)

    def get_all(self) -> list[FishingCatch]:
        """Retrieve all fishing catches."""

        with self.session_factory() as session:
            repository = FishingCatchRepository(session)
            return repository.get_all()

    def get_by_trip(self, trip_id: int) -> list[FishingCatch]:
        """Retrieve all catches belonging to a fishing trip."""

        with self.session_factory() as session:
            repository = FishingCatchRepository(session)
            return repository.get_by_trip(trip_id)

    def get_by_spot(self, spot_id: int) -> list[FishingCatch]:
        """Retrieve all catches recorded at a fishing spot."""

        with self.session_factory() as session:
            repository = FishingCatchRepository(session)
            return repository.get_by_spot(spot_id)

    def update(
        self,
        catch_id: int,
        **changes: object,
    ) -> FishingCatch:
        """Update an existing fishing catch."""

        with self.session_factory.begin() as session:
            repository = FishingCatchRepository(session)

            fishing_catch = repository.get_by_id(catch_id)

            if fishing_catch is None:
                raise ValueError(f"Fishing catch {catch_id} does not exist")

            return repository.update(fishing_catch, **changes)

    def delete(self, catch_id: int) -> None:
        """Delete a fishing catch."""

        with self.session_factory.begin() as session:
            repository = FishingCatchRepository(session)

            fishing_catch = repository.get_by_id(catch_id)

            if fishing_catch is None:
                raise ValueError(f"Fishing catch {catch_id} does not exist")

            repository.delete(fishing_catch)

    def add_equipment(
        self,
        catch_id: int,
        equipment_id: int,
    ) -> None:
        """Associate equipment with a fishing catch."""

        with self.session_factory.begin() as session:
            repository = FishingCatchRepository(session)

            repository.add_equipment(
                catch_id=catch_id,
                equipment_id=equipment_id,
            )

    def remove_equipment(
        self,
        catch_id: int,
        equipment_id: int,
    ) -> None:
        """Remove an equipment association from a fishing catch."""

        with self.session_factory.begin() as session:
            repository = FishingCatchRepository(session)

            repository.remove_equipment(
                catch_id=catch_id,
                equipment_id=equipment_id,
            )
