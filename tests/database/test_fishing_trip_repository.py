from datetime import UTC, datetime

import pytest
from sqlalchemy.orm import Session

from castmate.database.models import FishingSpot, FishingTrip, FishingTripSpot
from castmate.database.repositories import (
    FishingSpotRepository,
    FishingTripRepository,
)


def create_trip(
    session: Session,
    started_at: datetime | None = None,
    name: str | None = "Morning session",
) -> FishingTrip:
    repository = FishingTripRepository(session)
    return repository.create(
        name=name,
        started_at=started_at or datetime(2026, 6, 15, 6, 0, tzinfo=UTC),
    )


def create_spot(session: Session, name: str = "Lake North") -> FishingSpot:
    repository = FishingSpotRepository(session)
    return repository.create(name=name)


def test_create_trip(db_session: Session) -> None:
    repository = FishingTripRepository(db_session)
    started_at = datetime(2026, 6, 15, 6, 0, tzinfo=UTC)

    trip = repository.create(
        name="Morning session",
        started_at=started_at,
        notes="Caught a few fish.",
    )

    assert trip.id is not None
    assert trip.name == "Morning session"
    assert trip.started_at == started_at
    assert trip.notes == "Caught a few fish."
    assert trip.ended_at is None


def test_get_trip_by_id(db_session: Session) -> None:
    repository = FishingTripRepository(db_session)
    trip = create_trip(db_session)

    result = repository.get_by_id(trip.id)

    assert result is not None
    assert result.id == trip.id
    assert result.name == trip.name


def test_get_nonexistent_trip(db_session: Session) -> None:
    repository = FishingTripRepository(db_session)

    result = repository.get_by_id(999)

    assert result is None


def test_get_all_trips_newest_first(db_session: Session) -> None:
    repository = FishingTripRepository(db_session)

    older_trip = create_trip(
        db_session,
        datetime(2026, 6, 14, 6, 0, tzinfo=UTC),
        "Older trip",
    )
    newer_trip = create_trip(
        db_session,
        datetime(2026, 6, 15, 6, 0, tzinfo=UTC),
        "Newer trip",
    )

    trips = repository.get_all()

    assert [trip.id for trip in trips] == [
        newer_trip.id,
        older_trip.id,
    ]


def test_update_trip(db_session: Session) -> None:
    repository = FishingTripRepository(db_session)
    trip = create_trip(db_session)

    new_end_time = datetime(2026, 6, 15, 12, 0, tzinfo=UTC)

    repository.update(
        trip,
        name="Afternoon session",
        ended_at=new_end_time,
        notes="Updated notes.",
    )

    assert trip.name == "Afternoon session"
    assert trip.ended_at == new_end_time
    assert trip.notes == "Updated notes."


def test_update_trip_rejects_unknown_fields(db_session: Session) -> None:
    repository = FishingTripRepository(db_session)
    trip = create_trip(db_session)

    with pytest.raises(ValueError, match="Unknown fishing trip fields"):
        repository.update(trip, invalid_field="value")


def test_delete_trip(db_session: Session) -> None:
    repository = FishingTripRepository(db_session)
    trip = create_trip(db_session)
    spot = create_spot(db_session)

    repository.add_spot(trip.id, spot.id)

    repository.delete(trip)

    assert repository.get_by_id(trip.id) is None
    assert db_session.query(FishingTripSpot).count() == 0


def test_add_spot_to_trip(db_session: Session) -> None:
    repository = FishingTripRepository(db_session)
    trip = create_trip(db_session)
    spot = create_spot(db_session)

    link = repository.add_spot(trip.id, spot.id)

    assert link.fishing_trip_id == trip.id
    assert link.fishing_spot_id == spot.id
    assert link.visit_order == 0


def test_add_multiple_spots_assigns_default_visit_order(
    db_session: Session,
) -> None:
    repository = FishingTripRepository(db_session)
    trip = create_trip(db_session)

    first_spot = create_spot(db_session, "Lake North")
    second_spot = create_spot(db_session, "Lake South")
    third_spot = create_spot(db_session, "River East")

    first_link = repository.add_spot(trip.id, first_spot.id)
    second_link = repository.add_spot(trip.id, second_spot.id)
    third_link = repository.add_spot(trip.id, third_spot.id)

    assert first_link.visit_order == 0
    assert second_link.visit_order == 1
    assert third_link.visit_order == 2


def test_add_spot_with_explicit_visit_order(db_session: Session) -> None:
    repository = FishingTripRepository(db_session)
    trip = create_trip(db_session)
    spot = create_spot(db_session)

    link = repository.add_spot(trip.id, spot.id, visit_order=5)

    assert link.visit_order == 5


def test_add_duplicate_spot_raises_error(db_session: Session) -> None:
    repository = FishingTripRepository(db_session)
    trip = create_trip(db_session)
    spot = create_spot(db_session)

    repository.add_spot(trip.id, spot.id)

    with pytest.raises(ValueError, match="already assigned"):
        repository.add_spot(trip.id, spot.id)


def test_add_spot_to_nonexistent_trip_raises_error(
    db_session: Session,
) -> None:
    repository = FishingTripRepository(db_session)
    spot = create_spot(db_session)

    with pytest.raises(ValueError, match="does not exist"):
        repository.add_spot(999, spot.id)


def test_add_nonexistent_spot_raises_error(db_session: Session) -> None:
    repository = FishingTripRepository(db_session)
    trip = create_trip(db_session)

    with pytest.raises(ValueError, match="does not exist"):
        repository.add_spot(trip.id, 999)


def test_remove_spot_from_trip(db_session: Session) -> None:
    repository = FishingTripRepository(db_session)
    trip = create_trip(db_session)
    spot = create_spot(db_session)

    repository.add_spot(trip.id, spot.id)
    repository.remove_spot(trip.id, spot.id)

    assert (
        db_session.get(
            FishingTripSpot,
            (trip.id, spot.id),
        )
        is None
    )


def test_remove_unassigned_spot_raises_error(db_session: Session) -> None:
    repository = FishingTripRepository(db_session)
    trip = create_trip(db_session)
    spot = create_spot(db_session)

    with pytest.raises(ValueError, match="is not assigned"):
        repository.remove_spot(trip.id, spot.id)


def test_reorder_spots(db_session: Session) -> None:
    repository = FishingTripRepository(db_session)
    trip = create_trip(db_session)

    first_spot = create_spot(db_session, "Lake North")
    second_spot = create_spot(db_session, "Lake South")
    third_spot = create_spot(db_session, "River East")

    repository.add_spot(trip.id, first_spot.id)
    repository.add_spot(trip.id, second_spot.id)
    repository.add_spot(trip.id, third_spot.id)

    reordered = repository.reorder_spots(
        trip.id,
        [third_spot.id, first_spot.id, second_spot.id],
    )

    assert [link.fishing_spot_id for link in reordered] == [
        third_spot.id,
        first_spot.id,
        second_spot.id,
    ]
    assert [link.visit_order for link in reordered] == [0, 1, 2]


def test_reorder_spots_rejects_duplicate_ids(db_session: Session) -> None:
    repository = FishingTripRepository(db_session)
    trip = create_trip(db_session)

    first_spot = create_spot(db_session, "Lake North")
    second_spot = create_spot(db_session, "Lake South")

    repository.add_spot(trip.id, first_spot.id)
    repository.add_spot(trip.id, second_spot.id)

    with pytest.raises(ValueError, match="Duplicate"):
        repository.reorder_spots(
            trip.id,
            [first_spot.id, first_spot.id],
        )


def test_reorder_spots_requires_all_assigned_spots(
    db_session: Session,
) -> None:
    repository = FishingTripRepository(db_session)
    trip = create_trip(db_session)

    first_spot = create_spot(db_session, "Lake North")
    second_spot = create_spot(db_session, "Lake South")

    repository.add_spot(trip.id, first_spot.id)
    repository.add_spot(trip.id, second_spot.id)

    with pytest.raises(ValueError, match="must match all spots"):
        repository.reorder_spots(trip.id, [first_spot.id])


def test_rollback_trip_creation(db_session: Session) -> None:
    repository = FishingTripRepository(db_session)

    trip = repository.create(
        name="Temporary trip",
        started_at=datetime(2026, 6, 15, 6, 0, tzinfo=UTC),
    )
    trip_id = trip.id

    db_session.rollback()

    assert repository.get_by_id(trip_id) is None
