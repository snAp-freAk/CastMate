from sqlalchemy.orm import Session, sessionmaker

from castmate.database.models import FishingSpot
from castmate.database.repositories import FishingSpotRepository


class FishingSpotService:
    """Business operations for fishing spots."""

    def __init__(self, session_factory: sessionmaker[Session]) -> None:
        self.session_factory = session_factory

    def create(
        self,
        name: str,
        description: str | None = None,
        latitude: float | None = None,
        longitude: float | None = None,
        water_type: str | None = None,
    ) -> FishingSpot:
        """Create a fishing spot."""

        with self.session_factory.begin() as session:
            repository = FishingSpotRepository(session)

            return repository.create(
                name=name,
                description=description,
                latitude=latitude,
                longitude=longitude,
                water_type=water_type,
            )

    def get_by_id(self, spot_id: int) -> FishingSpot | None:
        """Retrieve a fishing spot by ID."""

        with self.session_factory() as session:
            repository = FishingSpotRepository(session)
            return repository.get_by_id(spot_id)

    def get_all(self) -> list[FishingSpot]:
        """Retrieve all fishing spots."""

        with self.session_factory() as session:
            repository = FishingSpotRepository(session)
            return repository.get_all()

    def update(
        self,
        spot_id: int,
        **changes: object,
    ) -> FishingSpot:
        """Update an existing fishing spot."""

        with self.session_factory.begin() as session:
            repository = FishingSpotRepository(session)

            fishing_spot = repository.get_by_id(spot_id)

            if fishing_spot is None:
                raise ValueError(f"Fishing spot {spot_id} does not exist")

            return repository.update(fishing_spot, **changes)

    def delete(self, spot_id: int) -> None:
        """Delete a fishing spot."""

        with self.session_factory.begin() as session:
            repository = FishingSpotRepository(session)

            fishing_spot = repository.get_by_id(spot_id)

            if fishing_spot is None:
                raise ValueError(f"Fishing spot {spot_id} does not exist")

            repository.delete(fishing_spot)
