from datetime import UTC, date, datetime, time

import pytest
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from castmate.database.models import (
    Equipment,
    FishingCatch,
    FishingCatchEquipment,
    FishingSpot,
    FishingTrip,
)
from castmate.database.repositories import (
    EquipmentRepository,
    FishingCatchRepository,
    FishingSpotRepository,
    FishingTripRepository,
)


def create_trip_with_spot(
    session: Session,
) -> tuple[FishingTrip, FishingSpot]:
    """Create a trip and associate a fishing spot with it."""

    trip_repository = FishingTripRepository(session)
    spot_repository = FishingSpotRepository(session)

    trip = trip_repository.create(
        name="Morning session",
        fishing_date=date(2026, 6, 15),
        start_time=time(6, 0),
    )
    spot = spot_repository.create(name="Lake North")

    trip_repository.add_spot(trip.id, spot.id)

    return trip, spot


def create_catch(
    session: Session,
    trip_id: int,
    spot_id: int,
    species: str = "Carp",
    caught_at: datetime | None = None,
) -> FishingCatch:
    repository = FishingCatchRepository(session)

    return repository.create(
        fishing_trip_id=trip_id,
        fishing_spot_id=spot_id,
        species=species,
        caught_at=caught_at or datetime(2026, 6, 15, 8, 30, tzinfo=UTC),
    )


def create_equipment(
    session: Session,
    name: str = "Test Rod",
    category: str = "rod",
) -> Equipment:
    repository = EquipmentRepository(session)

    return repository.create(
        name=name,
        category=category,
    )


def test_create_catch(db_session: Session) -> None:
    trip, spot = create_trip_with_spot(db_session)
    repository = FishingCatchRepository(db_session)

    caught_at = datetime(2026, 6, 15, 8, 30, tzinfo=UTC)

    fishing_catch = repository.create(
        fishing_trip_id=trip.id,
        fishing_spot_id=spot.id,
        species="Carp",
        caught_at=caught_at,
        weight=4.5,
        length=65.0,
        bait="Boilie",
        notes="Caught near the reeds.",
        photo_path="photos/2026/carp_001.jpg",
    )

    assert fishing_catch.id is not None
    assert fishing_catch.species == "Carp"
    assert fishing_catch.fishing_trip_id == trip.id
    assert fishing_catch.fishing_spot_id == spot.id
    assert fishing_catch.caught_at == caught_at
    assert fishing_catch.weight == 4.5
    assert fishing_catch.length == 65.0
    assert fishing_catch.bait == "Boilie"
    assert fishing_catch.notes == "Caught near the reeds."
    assert fishing_catch.photo_path == "photos/2026/carp_001.jpg"


def test_create_catch_without_optional_fields(
    db_session: Session,
) -> None:
    trip, spot = create_trip_with_spot(db_session)

    fishing_catch = create_catch(db_session, trip.id, spot.id)

    assert fishing_catch.species == "Carp"
    assert fishing_catch.weight is None
    assert fishing_catch.length is None
    assert fishing_catch.bait is None
    assert fishing_catch.notes is None
    assert fishing_catch.photo_path is None


def test_create_catch_rejects_unassigned_spot(
    db_session: Session,
) -> None:
    trip, _ = create_trip_with_spot(db_session)

    other_trip, other_spot = create_trip_with_spot(db_session)

    repository = FishingCatchRepository(db_session)

    with pytest.raises(ValueError, match="is not assigned"):
        repository.create(
            fishing_trip_id=trip.id,
            fishing_spot_id=other_spot.id,
            species="Carp",
            caught_at=datetime(2026, 6, 15, 8, 30, tzinfo=UTC),
        )


def test_get_catch_by_id(db_session: Session) -> None:
    trip, spot = create_trip_with_spot(db_session)
    repository = FishingCatchRepository(db_session)

    fishing_catch = create_catch(db_session, trip.id, spot.id)

    result = repository.get_by_id(fishing_catch.id)

    assert result is not None
    assert result.id == fishing_catch.id
    assert result.species == "Carp"
    assert result.trip_spot.fishing_trip.id == trip.id
    assert result.trip_spot.fishing_spot.id == spot.id


def test_get_nonexistent_catch(db_session: Session) -> None:
    repository = FishingCatchRepository(db_session)

    result = repository.get_by_id(999)

    assert result is None


def test_get_all_catches_newest_first(db_session: Session) -> None:
    trip, spot = create_trip_with_spot(db_session)
    repository = FishingCatchRepository(db_session)

    older_catch = create_catch(
        db_session,
        trip.id,
        spot.id,
        "Carp",
        datetime(2026, 6, 14, 8, 0, tzinfo=UTC),
    )

    newer_catch = create_catch(
        db_session,
        trip.id,
        spot.id,
        "Pike",
        datetime(2026, 6, 15, 8, 0, tzinfo=UTC),
    )

    catches = repository.get_all()

    assert [catch.id for catch in catches] == [
        newer_catch.id,
        older_catch.id,
    ]


def test_get_catches_by_trip(db_session: Session) -> None:
    first_trip, first_spot = create_trip_with_spot(db_session)
    second_trip, second_spot = create_trip_with_spot(db_session)

    repository = FishingCatchRepository(db_session)

    first_catch = create_catch(
        db_session,
        first_trip.id,
        first_spot.id,
    )

    create_catch(
        db_session,
        second_trip.id,
        second_spot.id,
    )

    catches = repository.get_by_trip(first_trip.id)

    assert len(catches) == 1
    assert catches[0].id == first_catch.id
    assert catches[0].trip_spot.fishing_spot.id == first_spot.id


def test_get_catches_by_spot(db_session: Session) -> None:
    trip, spot = create_trip_with_spot(db_session)
    other_trip, other_spot = create_trip_with_spot(db_session)

    repository = FishingCatchRepository(db_session)

    first_catch = create_catch(
        db_session,
        trip.id,
        spot.id,
    )

    create_catch(
        db_session,
        other_trip.id,
        other_spot.id,
    )

    catches = repository.get_by_spot(spot.id)

    assert len(catches) == 1
    assert catches[0].id == first_catch.id
    assert catches[0].trip_spot.fishing_trip.id == trip.id


def test_update_catch(db_session: Session) -> None:
    trip, spot = create_trip_with_spot(db_session)
    repository = FishingCatchRepository(db_session)

    fishing_catch = create_catch(db_session, trip.id, spot.id)

    new_caught_at = datetime(2026, 6, 15, 10, 0, tzinfo=UTC)

    repository.update(
        fishing_catch,
        species="Common carp",
        weight=5.2,
        length=70.0,
        caught_at=new_caught_at,
        bait="Sweet corn",
        notes="Updated catch details.",
        photo_path="photos/2026/carp_002.jpg",
    )

    assert fishing_catch.species == "Common carp"
    assert fishing_catch.weight == 5.2
    assert fishing_catch.length == 70.0
    assert fishing_catch.caught_at == new_caught_at
    assert fishing_catch.bait == "Sweet corn"
    assert fishing_catch.notes == "Updated catch details."
    assert fishing_catch.photo_path == "photos/2026/carp_002.jpg"


def test_update_catch_rejects_unknown_fields(
    db_session: Session,
) -> None:
    trip, spot = create_trip_with_spot(db_session)
    repository = FishingCatchRepository(db_session)

    fishing_catch = create_catch(db_session, trip.id, spot.id)

    with pytest.raises(ValueError, match="Unknown fishing catch fields"):
        repository.update(fishing_catch, invalid_field="value")


def test_delete_catch(db_session: Session) -> None:
    trip, spot = create_trip_with_spot(db_session)
    repository = FishingCatchRepository(db_session)

    fishing_catch = create_catch(db_session, trip.id, spot.id)
    catch_id = fishing_catch.id

    repository.delete(fishing_catch)

    assert repository.get_by_id(catch_id) is None


def test_delete_trip_with_catches_is_restricted(
    db_session: Session,
) -> None:
    trip, spot = create_trip_with_spot(db_session)
    trip_repository = FishingTripRepository(db_session)

    create_catch(db_session, trip.id, spot.id)

    with pytest.raises(IntegrityError):
        with db_session.begin_nested():
            trip_repository.delete(trip)

    assert db_session.get(FishingTrip, trip.id) is not None


def test_delete_spot_with_catches_is_restricted(
    db_session: Session,
) -> None:
    trip, spot = create_trip_with_spot(db_session)
    spot_repository = FishingSpotRepository(db_session)

    create_catch(db_session, trip.id, spot.id)

    with pytest.raises(IntegrityError):
        with db_session.begin_nested():
            spot_repository.delete(spot)

    assert db_session.get(FishingSpot, spot.id) is not None


def test_rollback_catch_creation(db_session: Session) -> None:
    trip, spot = create_trip_with_spot(db_session)
    repository = FishingCatchRepository(db_session)

    fishing_catch = create_catch(db_session, trip.id, spot.id)
    catch_id = fishing_catch.id

    db_session.rollback()

    assert repository.get_by_id(catch_id) is None


def test_add_equipment_to_catch(db_session: Session) -> None:
    trip, spot = create_trip_with_spot(db_session)
    fishing_catch = create_catch(db_session, trip.id, spot.id)
    equipment = create_equipment(db_session)

    repository = FishingCatchRepository(db_session)

    link = repository.add_equipment(
        fishing_catch.id,
        equipment.id,
    )

    assert link.fishing_catch_id == fishing_catch.id
    assert link.equipment_id == equipment.id


def test_add_multiple_equipment_items_to_catch(
    db_session: Session,
) -> None:
    trip, spot = create_trip_with_spot(db_session)
    fishing_catch = create_catch(db_session, trip.id, spot.id)

    rod = create_equipment(db_session, "Fishing Rod", "rod")
    reel = create_equipment(db_session, "Fishing Reel", "reel")
    lure = create_equipment(db_session, "Fishing Lure", "lure")

    repository = FishingCatchRepository(db_session)

    repository.add_equipment(fishing_catch.id, rod.id)
    repository.add_equipment(fishing_catch.id, reel.id)
    repository.add_equipment(fishing_catch.id, lure.id)

    links = (
        db_session.query(FishingCatchEquipment)
        .filter_by(
            fishing_catch_id=fishing_catch.id,
        )
        .all()
    )

    assert len(links) == 3
    assert {link.equipment_id for link in links} == {
        rod.id,
        reel.id,
        lure.id,
    }


def test_add_equipment_rejects_duplicate_assignment(
    db_session: Session,
) -> None:
    trip, spot = create_trip_with_spot(db_session)
    fishing_catch = create_catch(db_session, trip.id, spot.id)
    equipment = create_equipment(db_session)

    repository = FishingCatchRepository(db_session)

    repository.add_equipment(fishing_catch.id, equipment.id)

    with pytest.raises(ValueError, match="already assigned"):
        repository.add_equipment(fishing_catch.id, equipment.id)


def test_add_equipment_rejects_nonexistent_catch(
    db_session: Session,
) -> None:
    equipment = create_equipment(db_session)
    repository = FishingCatchRepository(db_session)

    with pytest.raises(ValueError, match="does not exist"):
        repository.add_equipment(999, equipment.id)


def test_add_equipment_rejects_nonexistent_equipment(
    db_session: Session,
) -> None:
    trip, spot = create_trip_with_spot(db_session)
    fishing_catch = create_catch(db_session, trip.id, spot.id)
    repository = FishingCatchRepository(db_session)

    with pytest.raises(ValueError, match="does not exist"):
        repository.add_equipment(fishing_catch.id, 999)


def test_remove_equipment_from_catch(db_session: Session) -> None:
    trip, spot = create_trip_with_spot(db_session)
    fishing_catch = create_catch(db_session, trip.id, spot.id)
    equipment = create_equipment(db_session)

    repository = FishingCatchRepository(db_session)

    repository.add_equipment(fishing_catch.id, equipment.id)
    repository.remove_equipment(fishing_catch.id, equipment.id)

    link = db_session.get(
        FishingCatchEquipment,
        (fishing_catch.id, equipment.id),
    )

    assert link is None
    assert db_session.get(Equipment, equipment.id) is not None


def test_remove_equipment_rejects_missing_assignment(
    db_session: Session,
) -> None:
    trip, spot = create_trip_with_spot(db_session)
    fishing_catch = create_catch(db_session, trip.id, spot.id)
    equipment = create_equipment(db_session)

    repository = FishingCatchRepository(db_session)

    with pytest.raises(ValueError, match="is not assigned"):
        repository.remove_equipment(fishing_catch.id, equipment.id)


def test_get_catch_by_id_loads_associated_equipment(
    db_session: Session,
) -> None:
    trip, spot = create_trip_with_spot(db_session)
    fishing_catch = create_catch(db_session, trip.id, spot.id)

    rod = create_equipment(db_session, "Fishing Rod", "rod")
    reel = create_equipment(db_session, "Fishing Reel", "reel")

    repository = FishingCatchRepository(db_session)

    repository.add_equipment(fishing_catch.id, rod.id)
    repository.add_equipment(fishing_catch.id, reel.id)

    db_session.expire_all()

    result = repository.get_by_id(fishing_catch.id)

    assert result is not None
    assert {link.equipment.name for link in result.equipment_links} == {
        "Fishing Rod",
        "Fishing Reel",
    }


def test_get_all_catches_loads_associated_equipment(
    db_session: Session,
) -> None:
    trip, spot = create_trip_with_spot(db_session)
    fishing_catch = create_catch(db_session, trip.id, spot.id)
    equipment = create_equipment(db_session)

    repository = FishingCatchRepository(db_session)
    repository.add_equipment(fishing_catch.id, equipment.id)

    db_session.expire_all()

    catches = repository.get_all()

    assert len(catches) == 1
    assert catches[0].equipment_links[0].equipment.id == equipment.id


def test_get_catches_by_trip_loads_associated_equipment(
    db_session: Session,
) -> None:
    trip, spot = create_trip_with_spot(db_session)
    fishing_catch = create_catch(db_session, trip.id, spot.id)
    equipment = create_equipment(db_session)

    repository = FishingCatchRepository(db_session)
    repository.add_equipment(fishing_catch.id, equipment.id)

    db_session.expire_all()

    catches = repository.get_by_trip(trip.id)

    assert len(catches) == 1
    assert catches[0].equipment_links[0].equipment.id == equipment.id


def test_get_catches_by_spot_loads_associated_equipment(
    db_session: Session,
) -> None:
    trip, spot = create_trip_with_spot(db_session)
    fishing_catch = create_catch(db_session, trip.id, spot.id)
    equipment = create_equipment(db_session)

    repository = FishingCatchRepository(db_session)
    repository.add_equipment(fishing_catch.id, equipment.id)

    db_session.expire_all()

    catches = repository.get_by_spot(spot.id)

    assert len(catches) == 1
    assert catches[0].equipment_links[0].equipment.id == equipment.id


def test_delete_catch_with_equipment_is_restricted(
    db_session: Session,
) -> None:
    trip, spot = create_trip_with_spot(db_session)
    fishing_catch = create_catch(db_session, trip.id, spot.id)
    equipment = create_equipment(db_session)

    repository = FishingCatchRepository(db_session)

    repository.add_equipment(fishing_catch.id, equipment.id)

    with pytest.raises(IntegrityError):
        with db_session.begin_nested():
            repository.delete(fishing_catch)

    assert db_session.get(FishingCatch, fishing_catch.id) is not None
