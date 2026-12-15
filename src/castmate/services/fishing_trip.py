from datetime import UTC, datetime

from sqlalchemy.orm import Session, sessionmaker

from castmate.database.models import FishingTrip
from castmate.database.repositories import FishingTripRepository


def _as_utc(value: datetime) -> datetime:
    """Interpret naive datetimes as UTC and normalize aware ones to UTC."""

    if value.tzinfo is None or value.utcoffset() is None:
        return value.replace(tzinfo=UTC)

    return value.astimezone(UTC)


class FishingTripService:
    """Business operations for fishing trips."""

    def __init__(self, session_factory: sessionmaker[Session]) -> None:
        self.session_factory = session_factory

    def create(
        self,
        started_at: datetime,
        name: str | None = None,
        notes: str | None = None,
    ) -> FishingTrip:
        """Create a fishing trip with its relationships loaded."""

        with self.session_factory.begin() as session:
            repository = FishingTripRepository(session)

            fishing_trip = repository.create(
                started_at=started_at,
                name=name,
                notes=notes,
            )

            created_trip = repository.get_by_id(fishing_trip.id)

            if created_trip is None:
                raise RuntimeError(
                    f"Created fishing trip {fishing_trip.id} could not be retrieved"
                )

            return created_trip

    def get_by_id(self, trip_id: int) -> FishingTrip | None:
        """Retrieve a fishing trip by ID."""

        with self.session_factory() as session:
            repository = FishingTripRepository(session)
            return repository.get_by_id(trip_id)

    def get_all(self) -> list[FishingTrip]:
        """Retrieve all fishing trips."""

        with self.session_factory() as session:
            repository = FishingTripRepository(session)
            return repository.get_all()

    def update(
        self,
        trip_id: int,
        **changes: object,
    ) -> FishingTrip:
        """Update an existing fishing trip."""

        with self.session_factory.begin() as session:
            repository = FishingTripRepository(session)

            fishing_trip = repository.get_by_id(trip_id)

            if fishing_trip is None:
                raise ValueError(f"Fishing trip {trip_id} does not exist")

            started_at = changes.get("started_at", fishing_trip.started_at)
            ended_at = changes.get("ended_at", fishing_trip.ended_at)

            if (
                isinstance(started_at, datetime)
                and isinstance(ended_at, datetime)
                and _as_utc(ended_at) < _as_utc(started_at)
            ):
                raise ValueError("Trip end time cannot be earlier than its start time")

            return repository.update(fishing_trip, **changes)

    def finish(
        self,
        trip_id: int,
        ended_at: datetime | None = None,
    ) -> FishingTrip:
        """Finish an ongoing fishing trip."""

        if ended_at is None:
            ended_at = datetime.now(UTC)

        with self.session_factory.begin() as session:
            repository = FishingTripRepository(session)

            fishing_trip = repository.get_by_id(trip_id)

            if fishing_trip is None:
                raise ValueError(f"Fishing trip {trip_id} does not exist")

            if fishing_trip.ended_at is not None:
                raise ValueError(f"Fishing trip {trip_id} is already finished")

            if _as_utc(ended_at) < _as_utc(fishing_trip.started_at):
                raise ValueError("Trip end time cannot be earlier than its start time")

            return repository.update(
                fishing_trip,
                ended_at=ended_at,
            )

    def delete(self, trip_id: int) -> None:
        """Delete a fishing trip."""

        with self.session_factory.begin() as session:
            repository = FishingTripRepository(session)

            fishing_trip = repository.get_by_id(trip_id)

            if fishing_trip is None:
                raise ValueError(f"Fishing trip {trip_id} does not exist")

            repository.delete(fishing_trip)

    def add_spot(
        self,
        trip_id: int,
        spot_id: int,
        visit_order: int | None = None,
    ) -> None:
        """Associate a fishing spot with a trip."""

        with self.session_factory.begin() as session:
            repository = FishingTripRepository(session)

            repository.add_spot(
                trip_id=trip_id,
                spot_id=spot_id,
                visit_order=visit_order,
            )

    def remove_spot(self, trip_id: int, spot_id: int) -> None:
        """Remove a fishing spot association from a trip."""

        with self.session_factory.begin() as session:
            repository = FishingTripRepository(session)

            repository.remove_spot(
                trip_id=trip_id,
                spot_id=spot_id,
            )

    def reorder_spots(
        self,
        trip_id: int,
        spot_ids: list[int],
    ) -> None:
        """Reorder the fishing spots associated with a trip."""

        with self.session_factory.begin() as session:
            repository = FishingTripRepository(session)

            repository.reorder_spots(
                trip_id=trip_id,
                spot_ids=spot_ids,
            )
