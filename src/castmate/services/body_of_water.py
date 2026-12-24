from sqlalchemy.orm import Session, sessionmaker

from castmate.database.models import BodyOfWater
from castmate.database.repositories import BodyOfWaterRepository


class BodyOfWaterService:
    """Business operations for bodies of water."""

    def __init__(self, session_factory: sessionmaker[Session]) -> None:
        self.session_factory = session_factory

    def create(
        self,
        name: str,
        water_type: str,
    ) -> BodyOfWater:
        """Create a body of water."""

        normalized_name = name.strip()

        if not normalized_name:
            raise ValueError("Body of water name cannot be empty")

        normalized_type = water_type.strip().lower()

        if not normalized_type:
            raise ValueError("Water type cannot be empty")

        with self.session_factory.begin() as session:
            repository = BodyOfWaterRepository(session)

            return repository.create(
                name=normalized_name,
                water_type=normalized_type,
            )

    def get_by_id(self, body_of_water_id: int) -> BodyOfWater | None:
        """Retrieve a body of water by ID."""

        with self.session_factory() as session:
            repository = BodyOfWaterRepository(session)
            return repository.get_by_id(body_of_water_id)

    def get_all(self) -> list[BodyOfWater]:
        """Retrieve all bodies of water."""

        with self.session_factory() as session:
            repository = BodyOfWaterRepository(session)
            return repository.get_all()

    def delete(self, body_of_water_id: int) -> bool:
        """Delete a body of water if it is not in use."""

        with self.session_factory.begin() as session:
            repository = BodyOfWaterRepository(session)
            return repository.delete(body_of_water_id)