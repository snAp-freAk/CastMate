from datetime import date, time

from sqlalchemy.orm import Session, sessionmaker

from castmate.database.models import FishingTrip
from castmate.database.repositories import FishingTripRepository


class FishingTripService:
    """Business operations for fishing trips."""

    def __init__(self, session_factory: sessionmaker[Session]) -> None:
        self.session_factory = session_factory

    def create(
        self,
        fishing_date: date,
        start_time: time | None = None,
        end_time: time | None = None,
        name: str | None = None,
        notes: str | None = None,
    ) -> FishingTrip:
        """Create a fishing trip with its relationships loaded."""

        self._validate_times(start_time, end_time)

        with self.session_factory.begin() as session:
            repository = FishingTripRepository(session)

            fishing_trip = repository.create(
                fishing_date=fishing_date,
                start_time=start_time,
                end_time=end_time,
                name=name,
                notes=notes,
            )

            created_trip = repository.get_by_id(fishing_trip.id)

            if created_trip is None:
                raise RuntimeError(
                    f"Created fishing trip {fishing_trip.id} could not be retrieved"
                )

            return created_trip

    @staticmethod
    def _validate_times(
        start_time: time | None,
        end_time: time | None,
    ) -> None:
        """Validate the start and end times of a fishing trip."""

        if start_time is not None and end_time is not None and end_time < start_time:
            raise ValueError("Trip end time cannot be earlier than its start time")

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

        allowed_fields = {
            "name",
            "fishing_date",
            "start_time",
            "end_time",
            "notes",
        }

        unknown_fields = changes.keys() - allowed_fields

        if unknown_fields:
            raise ValueError(f"Unknown fishing trip fields: {unknown_fields}")

        with self.session_factory.begin() as session:
            repository = FishingTripRepository(session)

            fishing_trip = repository.get_by_id(trip_id)

            if fishing_trip is None:
                raise ValueError(f"Fishing trip {trip_id} does not exist")

            start_time = changes.get("start_time", fishing_trip.start_time)
            end_time = changes.get("end_time", fishing_trip.end_time)

            if not isinstance(start_time, time | None):
                raise ValueError("start_time must be a time or None")

            if not isinstance(end_time, time | None):
                raise ValueError("end_time must be a time or None")

            self._validate_times(start_time, end_time)

            return repository.update(fishing_trip, **changes)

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
