from datetime import datetime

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
        started_at: datetime,
        name: str | None = None,
        ended_at: datetime | None = None,
        notes: str | None = None,
    ) -> FishingTrip:
        """Create a new fishing trip."""
        fishing_trip = FishingTrip(
            name=name,
            started_at=started_at,
            ended_at=ended_at,
            notes=notes,
        )

        self.session.add(fishing_trip)
        self.session.flush()

        return fishing_trip

    def get_by_id(self, trip_id: int) -> FishingTrip | None:
        """Retrieve a fishing trip by ID, including its spots."""
        statement = (
            select(FishingTrip)
            .options(
                selectinload(FishingTrip.spot_links).selectinload(
                    FishingTripSpot.fishing_spot
                )
            )
            .where(FishingTrip.id == trip_id)
        )

        return self.session.scalars(statement).first()

    def get_all(self) -> list[FishingTrip]:
        """Retrieve all fishing trips, newest first."""
        statement = (
            select(FishingTrip)
            .options(
                selectinload(FishingTrip.spot_links).selectinload(
                    FishingTripSpot.fishing_spot
                )
            )
            .order_by(FishingTrip.started_at.desc())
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
            "started_at",
            "ended_at",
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
            highest_order = self.session.scalar(
                select(func.max(FishingTripSpot.visit_order)).where(
                    FishingTripSpot.fishing_trip_id == trip_id
                )
            )
            visit_order = (highest_order if highest_order is not None else -1) + 1

        link = FishingTripSpot(
            fishing_trip=fishing_trip,
            fishing_spot=fishing_spot,
            visit_order=visit_order,
        )

        self.session.add(link)
        self.session.flush()

        return link

    def remove_spot(self, trip_id: int, spot_id: int) -> None:
        """Remove a fishing spot association from a trip."""
        link = self.session.get(
            FishingTripSpot,
            (trip_id, spot_id),
        )

        if link is None:
            raise ValueError(
                f"Fishing spot {spot_id} is not assigned to trip {trip_id}"
            )

        self.session.delete(link)
        self.session.flush()

    def reorder_spots(
        self,
        trip_id: int,
        spot_ids: list[int],
    ) -> list[FishingTripSpot]:
        """Reorder the spots belonging to a trip.

        The supplied IDs must contain every associated spot exactly once.
        """
        links = list(
            self.session.scalars(
                select(FishingTripSpot).where(
                    FishingTripSpot.fishing_trip_id == trip_id
                )
            ).all()
        )

        existing_ids = {link.fishing_spot_id for link in links}

        if len(spot_ids) != len(set(spot_ids)):
            raise ValueError("Duplicate fishing spot IDs are not allowed")

        if set(spot_ids) != existing_ids:
            raise ValueError(
                "The supplied spot IDs must match all spots "
                "currently assigned to the trip"
            )

        links_by_spot_id = {link.fishing_spot_id: link for link in links}

        for order, spot_id in enumerate(spot_ids):
            links_by_spot_id[spot_id].visit_order = order

        self.session.flush()

        return sorted(links, key=lambda link: link.visit_order)
