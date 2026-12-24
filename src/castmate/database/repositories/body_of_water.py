from sqlalchemy import select
from sqlalchemy.orm import Session

from castmate.database.models import BodyOfWater
from castmate.database.models import BodyOfWater, FishingSpot

class BodyOfWaterRepository:
    """Database operations for bodies of water."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def create(
        self,
        name: str,
        water_type: str,
    ) -> BodyOfWater:
        body_of_water = BodyOfWater(
            name=name,
            water_type=water_type,
        )

        self.session.add(body_of_water)
        self.session.flush()

        return body_of_water

    def get_by_id(self, body_of_water_id: int) -> BodyOfWater | None:
        return self.session.get(BodyOfWater, body_of_water_id)

    def get_all(self) -> list[BodyOfWater]:
        statement = select(BodyOfWater).order_by(
            BodyOfWater.water_type,
            BodyOfWater.name,
        )

        return list(self.session.scalars(statement).all())

    def is_in_use(self, body_of_water_id: int) -> bool:
        statement = select(FishingSpot.id).where(
            FishingSpot.body_of_water_id == body_of_water_id
        ).limit(1)

        return self.session.scalar(statement) is not None


    def delete(self, body_of_water_id: int) -> bool:
        body = self.get_by_id(body_of_water_id)

        if body is None:
            return False

        if self.is_in_use(body_of_water_id):
            raise ValueError(
                "This body of water is assigned to one or more fishing spots "
                "and cannot be removed."
            )

        self.session.delete(body)
        return True