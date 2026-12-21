from datetime import date, time

import pytest
from sqlalchemy.orm import Session

from castmate.database.models import FishingSpot
from castmate.database.repositories import FishingSpotRepository


def test_create_fishing_spot(db_session: Session) -> None:
    repository = FishingSpotRepository(db_session)

    spot = repository.create(
        name="Test Lake",
        description="A beautiful fishing spot.",
        latitude=44.7866,
        longitude=20.4489,
        water_type="Lake",
    )

    assert spot.id is not None
    assert spot.name == "Test Lake"
    assert spot.description == "A beautiful fishing spot."
    assert spot.latitude == 44.7866
    assert spot.longitude == 20.4489
    assert spot.water_type == "Lake"


def test_get_by_id(db_session: Session) -> None:
    repository = FishingSpotRepository(db_session)

    created = repository.create(name="Test Lake")

    result = repository.get_by_id(created.id)

    assert result is not None
    assert result.name == "Test Lake"


def test_get_nonexistent_spot(db_session: Session) -> None:
    repository = FishingSpotRepository(db_session)

    result = repository.get_by_id(999)

    assert result is None


def test_get_all(db_session: Session) -> None:
    repository = FishingSpotRepository(db_session)

    repository.create(name="Zebra Lake")
    repository.create(name="Apple Lake")

    spots = repository.get_all()

    assert len(spots) == 2
    assert [spot.name for spot in spots] == [
        "Apple Lake",
        "Zebra Lake",
    ]


def test_update_fishing_spot(db_session: Session) -> None:
    repository = FishingSpotRepository(db_session)

    spot = repository.create(name="Old Name")

    repository.update(
        spot,
        name="New Name",
        water_type="River",
    )

    assert spot.name == "New Name"
    assert spot.water_type == "River"


def test_update_rejects_unknown_fields(
    db_session: Session,
) -> None:
    repository = FishingSpotRepository(db_session)

    spot = repository.create(name="Test Lake")

    with pytest.raises(ValueError):
        repository.update(
            spot,
            invalid_field="something",
        )

    assert spot.name == "Test Lake"


def test_delete_fishing_spot(db_session: Session) -> None:
    repository = FishingSpotRepository(db_session)

    spot = repository.create(name="Test Lake")
    spot_id = spot.id

    repository.delete(spot)

    assert repository.get_by_id(spot_id) is None


def test_delete_spot_removes_trip_associations(db_session):
    from castmate.database.models import FishingTrip, FishingTripSpot
    from castmate.database.repositories import FishingTripRepository

    spot_repository = FishingSpotRepository(db_session)
    trip_repository = FishingTripRepository(db_session)

    spot = spot_repository.create(name="Lake North")

    trip = trip_repository.create(
        name="Morning session",
        fishing_date=date(2026, 6, 15),
        start_time=time(6, 0),
    )

    trip_repository.add_spot(trip.id, spot.id)

    spot_repository.delete(spot)

    assert db_session.get(FishingSpot, spot.id) is None
    assert (
        db_session.get(
            FishingTripSpot,
            (trip.id, spot.id),
        )
        is None
    )
    assert db_session.get(FishingTrip, trip.id) is not None


def test_transaction_rollback(db_session: Session) -> None:
    repository = FishingSpotRepository(db_session)

    spot = repository.create(name="Temporary Lake")
    spot_id = spot.id

    db_session.rollback()

    assert repository.get_by_id(spot_id) is None
