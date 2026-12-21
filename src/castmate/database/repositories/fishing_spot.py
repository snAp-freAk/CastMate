from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from castmate.database.models import FishingSpot


class FishingSpotRepository:
    """Database operations for fishing spots."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def create(
        self,
        name: str,
        description: str | None = None,
        latitude: float | None = None,
        longitude: float | None = None,
        water_type: str | None = None,
        body_of_water_id: int | None = None,
    ) -> FishingSpot:
        fishing_spot = FishingSpot(
            name=name,
            description=description,
            latitude=latitude,
            longitude=longitude,
            water_type=water_type,
            body_of_water_id=body_of_water_id,
        )

        self.session.add(fishing_spot)
        self.session.flush()

        return fishing_spot

    def get_by_id(self, spot_id: int) -> FishingSpot | None:
        statement = (
            select(FishingSpot)
            .options(selectinload(FishingSpot.body_of_water))
            .where(FishingSpot.id == spot_id)
        )

        return self.session.scalars(statement).first()

    def get_all(self) -> list[FishingSpot]:
        statement = (
            select(FishingSpot)
            .options(selectinload(FishingSpot.body_of_water))
            .order_by(FishingSpot.name)
        )

        return list(self.session.scalars(statement).all())

    def update(
        self,
        fishing_spot: FishingSpot,
        **changes: object,
    ) -> FishingSpot:
        allowed_fields = {
            "name",
            "description",
            "latitude",
            "longitude",
            "water_type",
            "body_of_water_id",
        }

        unknown_fields = changes.keys() - allowed_fields

        if unknown_fields:
            raise ValueError(f"Unknown fishing spot fields: {unknown_fields}")

        for field, value in changes.items():
            setattr(fishing_spot, field, value)

        self.session.flush()

        return fishing_spot

    def delete(self, fishing_spot: FishingSpot) -> None:
        self.session.delete(fishing_spot)
        self.session.flush()
