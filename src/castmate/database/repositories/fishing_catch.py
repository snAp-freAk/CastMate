from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from castmate.database.models import (
    FishingCatch,
    FishingTripSpot,
)


class FishingCatchRepository:
    """Database operations for fishing catches."""

    def __init__(self, session: Session) -> None:
        self.session = session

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
        """Create a catch belonging to a trip and one of its spots."""

        trip_spot = self.session.get(
            FishingTripSpot,
            (fishing_trip_id, fishing_spot_id),
        )

        if trip_spot is None:
            raise ValueError(
                f"Fishing spot {fishing_spot_id} is not assigned "
                f"to trip {fishing_trip_id}"
            )

        fishing_catch = FishingCatch(
            trip_spot=trip_spot,
            species=species,
            caught_at=caught_at,
            weight=weight,
            length=length,
            bait=bait,
            notes=notes,
            photo_path=photo_path,
        )

        self.session.add(fishing_catch)
        self.session.flush()

        return fishing_catch

    def get_by_id(self, catch_id: int) -> FishingCatch | None:
        """Retrieve a catch by ID, including its trip and spot."""

        statement = (
            select(FishingCatch)
            .options(
                selectinload(FishingCatch.trip_spot).selectinload(
                    FishingTripSpot.fishing_trip
                ),
                selectinload(FishingCatch.trip_spot).selectinload(
                    FishingTripSpot.fishing_spot
                ),
            )
            .where(FishingCatch.id == catch_id)
        )

        return self.session.scalars(statement).first()

    def get_all(self) -> list[FishingCatch]:
        """Retrieve all catches, newest first."""

        statement = (
            select(FishingCatch)
            .options(
                selectinload(FishingCatch.trip_spot).selectinload(
                    FishingTripSpot.fishing_trip
                ),
                selectinload(FishingCatch.trip_spot).selectinload(
                    FishingTripSpot.fishing_spot
                ),
            )
            .order_by(FishingCatch.caught_at.desc())
        )

        return list(self.session.scalars(statement).all())

    def get_by_trip(self, trip_id: int) -> list[FishingCatch]:
        """Retrieve all catches belonging to a fishing trip."""

        statement = (
            select(FishingCatch)
            .join(FishingCatch.trip_spot)
            .options(
                selectinload(FishingCatch.trip_spot).selectinload(
                    FishingTripSpot.fishing_spot
                )
            )
            .where(FishingTripSpot.fishing_trip_id == trip_id)
            .order_by(FishingCatch.caught_at.desc())
        )

        return list(self.session.scalars(statement).all())

    def get_by_spot(self, spot_id: int) -> list[FishingCatch]:
        """Retrieve all catches recorded at a fishing spot."""

        statement = (
            select(FishingCatch)
            .join(FishingCatch.trip_spot)
            .options(
                selectinload(FishingCatch.trip_spot).selectinload(
                    FishingTripSpot.fishing_trip
                )
            )
            .where(FishingTripSpot.fishing_spot_id == spot_id)
            .order_by(FishingCatch.caught_at.desc())
        )

        return list(self.session.scalars(statement).all())

    def update(
        self,
        fishing_catch: FishingCatch,
        **changes: object,
    ) -> FishingCatch:
        """Update catch details."""

        allowed_fields = {
            "species",
            "weight",
            "length",
            "caught_at",
            "bait",
            "notes",
            "photo_path",
        }

        unknown_fields = changes.keys() - allowed_fields

        if unknown_fields:
            raise ValueError(f"Unknown fishing catch fields: {unknown_fields}")

        for field, value in changes.items():
            setattr(fishing_catch, field, value)

        self.session.flush()

        return fishing_catch

    def delete(self, fishing_catch: FishingCatch) -> None:
        """Delete a fishing catch."""

        self.session.delete(fishing_catch)
        self.session.flush()
