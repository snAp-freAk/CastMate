from datetime import date, time

import pytest
from sqlalchemy.orm import Session, sessionmaker

from castmate.database.models import FishingTrip
from castmate.services.fishing_spot import FishingSpotService
from castmate.services.fishing_trip import FishingTripService


@pytest.fixture
def fishing_trip_service(
    db_session_factory: sessionmaker[Session],
) -> FishingTripService:
    """Provide a fishing trip service."""

    return FishingTripService(db_session_factory)


@pytest.fixture
def fishing_spot_service(
    db_session_factory: sessionmaker[Session],
) -> FishingSpotService:
    """Provide a fishing spot service."""

    return FishingSpotService(db_session_factory)


def test_create_fishing_trip(
    fishing_trip_service: FishingTripService,
    db_session_factory: sessionmaker[Session],
):
    fishing_date = date(2026, 6, 1)
    start_time = time(8, 0)
    end_time = time(18, 0)

    trip = fishing_trip_service.create(
        fishing_date=fishing_date,
        start_time=start_time,
        end_time=end_time,
        name="Morning Fishing",
        notes="A day at the lake",
    )

    assert trip.id is not None
    assert trip.name == "Morning Fishing"
    assert trip.fishing_date == fishing_date
    assert trip.start_time == start_time
    assert trip.end_time == end_time
    assert trip.notes == "A day at the lake"

    with db_session_factory() as session:
        saved_trip = session.get(FishingTrip, trip.id)

        assert saved_trip is not None
        assert saved_trip.name == "Morning Fishing"
        assert saved_trip.fishing_date == fishing_date


def test_create_fishing_trip_without_optional_times(
    fishing_trip_service: FishingTripService,
):
    trip = fishing_trip_service.create(
        fishing_date=date(2026, 6, 1),
        name="Fishing without recorded times",
    )

    assert trip.start_time is None
    assert trip.end_time is None


def test_create_rejects_end_time_before_start_time(
    fishing_trip_service: FishingTripService,
):
    with pytest.raises(ValueError, match="Trip end time cannot be earlier"):
        fishing_trip_service.create(
            fishing_date=date(2026, 6, 1),
            start_time=time(18, 0),
            end_time=time(8, 0),
        )


def test_get_fishing_trip_by_id(
    fishing_trip_service: FishingTripService,
):
    trip = fishing_trip_service.create(
        fishing_date=date(2026, 6, 1),
        start_time=time(8, 0),
        name="Morning Fishing",
    )

    retrieved_trip = fishing_trip_service.get_by_id(trip.id)

    assert retrieved_trip is not None
    assert retrieved_trip.id == trip.id
    assert retrieved_trip.name == "Morning Fishing"


def test_get_nonexistent_fishing_trip(
    fishing_trip_service: FishingTripService,
):
    trip = fishing_trip_service.get_by_id(999)

    assert trip is None


def test_get_all_fishing_trips(
    fishing_trip_service: FishingTripService,
):
    fishing_trip_service.create(
        fishing_date=date(2026, 6, 1),
        start_time=time(8, 0),
        name="Morning Fishing",
    )
    fishing_trip_service.create(
        fishing_date=date(2026, 6, 2),
        start_time=time(9, 0),
        name="Evening Fishing",
    )

    trips = fishing_trip_service.get_all()

    assert len(trips) == 2
    assert {trip.name for trip in trips} == {
        "Morning Fishing",
        "Evening Fishing",
    }


def test_update_fishing_trip(
    fishing_trip_service: FishingTripService,
):
    trip = fishing_trip_service.create(
        fishing_date=date(2026, 6, 1),
        start_time=time(8, 0),
        name="Old Name",
    )

    updated_trip = fishing_trip_service.update(
        trip.id,
        name="New Name",
        fishing_date=date(2026, 6, 2),
        start_time=time(9, 0),
        end_time=time(18, 0),
        notes="Updated notes",
    )

    assert updated_trip.id == trip.id
    assert updated_trip.name == "New Name"
    assert updated_trip.fishing_date == date(2026, 6, 2)
    assert updated_trip.start_time == time(9, 0)
    assert updated_trip.end_time == time(18, 0)
    assert updated_trip.notes == "Updated notes"


def test_update_nonexistent_fishing_trip(
    fishing_trip_service: FishingTripService,
):
    with pytest.raises(ValueError, match="Fishing trip 999 does not exist"):
        fishing_trip_service.update(999, name="New Name")


def test_update_rejects_end_time_before_start_time(
    fishing_trip_service: FishingTripService,
):
    trip = fishing_trip_service.create(
        fishing_date=date(2026, 6, 1),
        start_time=time(8, 0),
    )

    with pytest.raises(ValueError, match="Trip end time cannot be earlier"):
        fishing_trip_service.update(
            trip.id,
            end_time=time(7, 0),
        )


def test_update_rejects_start_time_after_existing_end_time(
    fishing_trip_service: FishingTripService,
):
    trip = fishing_trip_service.create(
        fishing_date=date(2026, 6, 1),
        start_time=time(8, 0),
        end_time=time(18, 0),
    )

    with pytest.raises(ValueError, match="Trip end time cannot be earlier"):
        fishing_trip_service.update(
            trip.id,
            start_time=time(19, 0),
        )


def test_delete_fishing_trip(
    fishing_trip_service: FishingTripService,
):
    trip = fishing_trip_service.create(
        fishing_date=date(2026, 6, 1),
    )

    fishing_trip_service.delete(trip.id)

    assert fishing_trip_service.get_by_id(trip.id) is None


def test_delete_nonexistent_fishing_trip(
    fishing_trip_service: FishingTripService,
):
    with pytest.raises(ValueError, match="Fishing trip 999 does not exist"):
        fishing_trip_service.delete(999)


def test_add_spot_to_trip(
    fishing_trip_service: FishingTripService,
    fishing_spot_service: FishingSpotService,
):
    trip = fishing_trip_service.create(
        fishing_date=date(2026, 6, 1),
    )
    spot = fishing_spot_service.create(name="Lake Superior")

    fishing_trip_service.add_spot(trip.id, spot.id)

    retrieved_trip = fishing_trip_service.get_by_id(trip.id)

    assert retrieved_trip is not None
    assert len(retrieved_trip.spot_links) == 1
    assert retrieved_trip.spot_links[0].fishing_spot.id == spot.id


def test_remove_spot_from_trip(
    fishing_trip_service: FishingTripService,
    fishing_spot_service: FishingSpotService,
):
    trip = fishing_trip_service.create(
        fishing_date=date(2026, 6, 1),
    )
    spot = fishing_spot_service.create(name="Lake Superior")

    fishing_trip_service.add_spot(trip.id, spot.id)
    fishing_trip_service.remove_spot(trip.id, spot.id)

    retrieved_trip = fishing_trip_service.get_by_id(trip.id)

    assert retrieved_trip is not None
    assert retrieved_trip.spot_links == []


def test_reorder_spots(
    fishing_trip_service: FishingTripService,
    fishing_spot_service: FishingSpotService,
):
    trip = fishing_trip_service.create(
        fishing_date=date(2026, 6, 1),
    )
    first_spot = fishing_spot_service.create(name="First Lake")
    second_spot = fishing_spot_service.create(name="Second Lake")
    third_spot = fishing_spot_service.create(name="Third Lake")

    fishing_trip_service.add_spot(trip.id, first_spot.id)
    fishing_trip_service.add_spot(trip.id, second_spot.id)
    fishing_trip_service.add_spot(trip.id, third_spot.id)

    fishing_trip_service.reorder_spots(
        trip.id,
        [third_spot.id, first_spot.id, second_spot.id],
    )

    retrieved_trip = fishing_trip_service.get_by_id(trip.id)

    assert retrieved_trip is not None
    assert [link.fishing_spot.id for link in retrieved_trip.spot_links] == [
        third_spot.id,
        first_spot.id,
        second_spot.id,
    ]


def test_failed_update_does_not_persist_changes(
    fishing_trip_service: FishingTripService,
):
    trip = fishing_trip_service.create(
        fishing_date=date(2026, 6, 1),
        name="Original Name",
    )

    with pytest.raises(ValueError):
        fishing_trip_service.update(
            trip.id,
            invalid_field="Invalid value",
        )

    saved_trip = fishing_trip_service.get_by_id(trip.id)

    assert saved_trip is not None
    assert saved_trip.name == "Original Name"
