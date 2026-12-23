from datetime import date, time

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from castmate.database.models import (
    FishingSpot,
    FishingTrip,
    FishingTripSpot,
)


class FishingTripRepository:
    """Database operations for fishing trips."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def create(
        self,
        fishing_date: date,
        start_time: time | None = None,
        end_time: time | None = None,
        name: str | None = None,
        notes: str | None = None,
    ) -> FishingTrip:
        """Create a new fishing trip."""

        fishing_trip = FishingTrip(
            name=name,
            fishing_date=fishing_date,
            start_time=start_time,
            end_time=end_time,
            notes=notes,
        )

        self.session.add(fishing_trip)
        self.session.flush()

        return fishing_trip

    def get_by_id(self, trip_id: int) -> FishingTrip | None:
        """Retrieve a fishing trip by ID, including its spots and bodies of water."""

        statement = (
            select(FishingTrip)
            .options(
                selectinload(FishingTrip.spot_links)
                .selectinload(FishingTripSpot.fishing_spot)
                .selectinload(FishingSpot.body_of_water)
            )
            .where(FishingTrip.id == trip_id)
        )

        return self.session.scalars(statement).first()

    def get_all(self) -> list[FishingTrip]:
        """Retrieve all fishing trips, newest first."""

        statement = (
            select(FishingTrip)
            .options(
                selectinload(FishingTrip.spot_links)
                .selectinload(FishingTripSpot.fishing_spot)
                .selectinload(FishingSpot.body_of_water)
            )
            .order_by(
                FishingTrip.fishing_date.desc(),
                FishingTrip.start_time.desc(),
            )
        )

        return list(self.session.scalars(statement).all())

    def update(
        self,
        fishing_trip: FishingTrip,
        **changes: object,
    ) -> FishingTrip:
        """Update fishing trip fields."""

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

        for field, value in changes.items():
            setattr(fishing_trip, field, value)

        self.session.flush()

        return fishing_trip

    def delete(self, fishing_trip: FishingTrip) -> None:
        """Delete a fishing trip and its spot associations."""

        self.session.delete(fishing_trip)
        self.session.flush()

    def add_spot(
        self,
        trip_id: int,
        spot_id: int,
        visit_order: int | None = None,
    ) -> FishingTripSpot:
        """Add a fishing spot to a trip."""

        fishing_trip = self.session.get(FishingTrip, trip_id)
        if fishing_trip is None:
            raise ValueError(f"Fishing trip {trip_id} does not exist")

        fishing_spot = self.session.get(FishingSpot, spot_id)
        if fishing_spot is None:
            raise ValueError(f"Fishing spot {spot_id} does not exist")

        existing_link = self.session.get(
            FishingTripSpot,
            (trip_id, spot_id),
        )

        if existing_link is not None:
            raise ValueError(
                f"Fishing spot {spot_id} is already assigned to trip {trip_id}"
            )

        if visit_order is None:
            visit_order = (
                self.session.scalar(
                    select(
                        func.coalesce(func.max(FishingTripSpot.visit_order), -1)
                    ).where(FishingTripSpot.fishing_trip_id == trip_id)
                )
                + 1
            )

        fishing_trip_spot = FishingTripSpot(
            fishing_trip_id=trip_id,
            fishing_spot_id=spot_id,
            visit_order=visit_order,
        )

        self.session.add(fishing_trip_spot)
        self.session.flush()

        return fishing_trip_spot

    def remove_spot(self, trip_id: int, spot_id: int) -> None:
        """Remove a fishing spot association from a trip."""

        fishing_trip_spot = self.session.get(
            FishingTripSpot,
            (trip_id, spot_id),
        )

        if fishing_trip_spot is None:
            raise ValueError(
                f"Fishing spot {spot_id} is not assigned to trip {trip_id}"
            )

        self.session.delete(fishing_trip_spot)
        self.session.flush()

    def reorder_spots(
        self,
        trip_id: int,
        spot_ids: list[int],
    ) -> list[FishingTripSpot]:
        """Reorder fishing spots associated with a trip."""

        fishing_trip = self.session.get(FishingTrip, trip_id)
        if fishing_trip is None:
            raise ValueError(f"Fishing trip {trip_id} does not exist")

        if len(spot_ids) != len(set(spot_ids)):
            raise ValueError("Duplicate fishing spot IDs are not allowed")

        existing_links = {
            link.fishing_spot_id: link
            for link in self.session.scalars(
                select(FishingTripSpot)
                .where(FishingTripSpot.fishing_trip_id == trip_id)
                .order_by(FishingTripSpot.visit_order)
            )
        }

        if len(spot_ids) != len(existing_links) or set(spot_ids) != set(existing_links):
            raise ValueError(
                "The supplied spot IDs must match all spots assigned to the trip"
            )

        reordered_links = []

        for visit_order, spot_id in enumerate(spot_ids):
            link = existing_links[spot_id]
            link.visit_order = visit_order
            reordered_links.append(link)

        self.session.flush()

        return reordered_links
