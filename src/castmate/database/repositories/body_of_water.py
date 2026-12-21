from sqlalchemy import select
from sqlalchemy.orm import Session

from castmate.database.models import BodyOfWater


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
