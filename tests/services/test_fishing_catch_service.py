from datetime import UTC, date, datetime, time

import pytest

from castmate.database.repositories import EquipmentRepository
from castmate.services.fishing_catch import FishingCatchService
from castmate.services.fishing_spot import FishingSpotService
from castmate.services.fishing_trip import FishingTripService


@pytest.fixture
def catch_context(db_session_factory):
    """Provide a trip and fishing spot associated with each other."""

    spot_service = FishingSpotService(db_session_factory)
    trip_service = FishingTripService(db_session_factory)

    spot = spot_service.create(name="Test Lake")
    trip = trip_service.create(
        fishing_date=date(2026, 6, 1),
        start_time=time(8, 0),
    )

    trip_service.add_spot(
        trip_id=trip.id,
        spot_id=spot.id,
    )

    return {
        "trip_id": trip.id,
        "spot_id": spot.id,
    }


@pytest.fixture
def fishing_catch(db_session_factory, catch_context):
    """Provide a persisted fishing catch."""

    service = FishingCatchService(db_session_factory)

    return service.create(
        fishing_trip_id=catch_context["trip_id"],
        fishing_spot_id=catch_context["spot_id"],
        species="Carp",
        caught_at=datetime(2026, 6, 1, 10, 0, tzinfo=UTC),
        weight=4.5,
        length=65.0,
        bait="Corn",
        notes="Test catch",
    )


def create_equipment(db_session_factory, is_active=True):
    """Create equipment for testing catch associations."""

    with db_session_factory.begin() as session:
        repository = EquipmentRepository(session)

        return repository.create(
            name="Test Rod",
            category="rod",
            is_active=is_active,
        )


# ---------------------------------------------------------------------------
# Create
# ---------------------------------------------------------------------------


def test_create_catch(db_session_factory, catch_context):
    service = FishingCatchService(db_session_factory)
    caught_at = datetime(2026, 6, 1, 10, 0, tzinfo=UTC)

    fishing_catch = service.create(
        fishing_trip_id=catch_context["trip_id"],
        fishing_spot_id=catch_context["spot_id"],
        species="Pike",
        caught_at=caught_at,
        weight=3.2,
        length=72.0,
        bait="Spinner",
        notes="Caught near the reeds",
        photo_path="/photos/pike.jpg",
    )

    assert fishing_catch.id is not None
    assert fishing_catch.species == "Pike"
    assert fishing_catch.weight == 3.2
    assert fishing_catch.length == 72.0
    assert fishing_catch.bait == "Spinner"
    assert fishing_catch.notes == "Caught near the reeds"
    assert fishing_catch.photo_path == "/photos/pike.jpg"


def test_create_catch_without_optional_fields(
    db_session_factory,
    catch_context,
):
    service = FishingCatchService(db_session_factory)

    fishing_catch = service.create(
        fishing_trip_id=catch_context["trip_id"],
        fishing_spot_id=catch_context["spot_id"],
        species="Perch",
        caught_at=datetime(2026, 6, 1, 10, 0, tzinfo=UTC),
    )

    assert fishing_catch.id is not None
    assert fishing_catch.weight is None
    assert fishing_catch.length is None
    assert fishing_catch.bait is None
    assert fishing_catch.notes is None
    assert fishing_catch.photo_path is None


def test_create_catch_with_unassigned_spot(
    db_session_factory,
    catch_context,
):
    service = FishingCatchService(db_session_factory)
    spot_service = FishingSpotService(db_session_factory)

    other_spot = spot_service.create(name="Other Lake")

    with pytest.raises(ValueError, match="not assigned"):
        service.create(
            fishing_trip_id=catch_context["trip_id"],
            fishing_spot_id=other_spot.id,
            species="Carp",
            caught_at=datetime(2026, 6, 1, 10, 0, tzinfo=UTC),
        )


# ---------------------------------------------------------------------------
# Retrieve
# ---------------------------------------------------------------------------


def test_get_by_id(db_session_factory, fishing_catch):
    service = FishingCatchService(db_session_factory)

    result = service.get_by_id(fishing_catch.id)

    assert result is not None
    assert result.id == fishing_catch.id
    assert result.species == "Carp"


def test_get_by_id_nonexistent(db_session_factory):
    service = FishingCatchService(db_session_factory)

    result = service.get_by_id(999)

    assert result is None


def test_get_all(db_session_factory, catch_context):
    service = FishingCatchService(db_session_factory)

    first = service.create(
        fishing_trip_id=catch_context["trip_id"],
        fishing_spot_id=catch_context["spot_id"],
        species="Carp",
        caught_at=datetime(2026, 6, 1, 10, 0, tzinfo=UTC),
    )

    second = service.create(
        fishing_trip_id=catch_context["trip_id"],
        fishing_spot_id=catch_context["spot_id"],
        species="Pike",
        caught_at=datetime(2026, 6, 1, 11, 0, tzinfo=UTC),
    )

    results = service.get_all()

    assert len(results) == 2
    assert {catch.id for catch in results} == {first.id, second.id}


def test_get_by_trip(db_session_factory, catch_context):
    service = FishingCatchService(db_session_factory)
    trip_service = FishingTripService(db_session_factory)
    spot_service = FishingSpotService(db_session_factory)

    first = service.create(
        fishing_trip_id=catch_context["trip_id"],
        fishing_spot_id=catch_context["spot_id"],
        species="Carp",
        caught_at=datetime(2026, 6, 1, 10, 0, tzinfo=UTC),
    )

    other_spot = spot_service.create(name="Other Lake")
    other_trip = trip_service.create(
        fishing_date=date(2026, 6, 2),
        start_time=time(8, 0),
    )
    trip_service.add_spot(other_trip.id, other_spot.id)

    service.create(
        fishing_trip_id=other_trip.id,
        fishing_spot_id=other_spot.id,
        species="Pike",
        caught_at=datetime(2026, 6, 2, 10, 0, tzinfo=UTC),
    )

    results = service.get_by_trip(catch_context["trip_id"])

    assert len(results) == 1
    assert results[0].id == first.id


def test_get_by_spot(db_session_factory, catch_context):
    service = FishingCatchService(db_session_factory)
    spot_service = FishingSpotService(db_session_factory)
    trip_service = FishingTripService(db_session_factory)

    first = service.create(
        fishing_trip_id=catch_context["trip_id"],
        fishing_spot_id=catch_context["spot_id"],
        species="Carp",
        caught_at=datetime(2026, 6, 1, 10, 0, tzinfo=UTC),
    )

    other_spot = spot_service.create(name="Other Lake")
    other_trip = trip_service.create(
        fishing_date=date(2026, 6, 2),
        start_time=time(8, 0),
    )
    trip_service.add_spot(other_trip.id, other_spot.id)

    service.create(
        fishing_trip_id=other_trip.id,
        fishing_spot_id=other_spot.id,
        species="Pike",
        caught_at=datetime(2026, 6, 2, 10, 0, tzinfo=UTC),
    )

    results = service.get_by_spot(catch_context["spot_id"])

    assert len(results) == 1
    assert results[0].id == first.id


# ---------------------------------------------------------------------------
# Update
# ---------------------------------------------------------------------------


def test_update_catch(db_session_factory, fishing_catch):
    service = FishingCatchService(db_session_factory)

    result = service.update(
        fishing_catch.id,
        species="Common Carp",
        weight=5.0,
        notes="Updated catch details",
    )

    assert result.species == "Common Carp"
    assert result.weight == 5.0
    assert result.notes == "Updated catch details"


def test_update_catch_nonexistent(db_session_factory):
    service = FishingCatchService(db_session_factory)

    with pytest.raises(ValueError, match="does not exist"):
        service.update(999, species="Carp")


def test_update_catch_unknown_field(db_session_factory, fishing_catch):
    service = FishingCatchService(db_session_factory)

    with pytest.raises(ValueError, match="Unknown fishing catch fields"):
        service.update(fishing_catch.id, unknown_field="value")


def test_failed_update_rolls_back(db_session_factory, fishing_catch):
    service = FishingCatchService(db_session_factory)

    with pytest.raises(ValueError):
        service.update(
            fishing_catch.id,
            species="Updated Carp",
            unknown_field="value",
        )

    result = service.get_by_id(fishing_catch.id)

    assert result is not None
    assert result.species == "Carp"


# ---------------------------------------------------------------------------
# Delete
# ---------------------------------------------------------------------------


def test_delete_catch(db_session_factory, fishing_catch):
    service = FishingCatchService(db_session_factory)

    service.delete(fishing_catch.id)

    assert service.get_by_id(fishing_catch.id) is None


def test_delete_catch_nonexistent(db_session_factory):
    service = FishingCatchService(db_session_factory)

    with pytest.raises(ValueError, match="does not exist"):
        service.delete(999)


# ---------------------------------------------------------------------------
# Equipment associations
# ---------------------------------------------------------------------------


def test_add_equipment(db_session_factory, fishing_catch):
    service = FishingCatchService(db_session_factory)
    equipment = create_equipment(db_session_factory)

    service.add_equipment(
        catch_id=fishing_catch.id,
        equipment_id=equipment.id,
    )

    result = service.get_by_id(fishing_catch.id)

    assert result is not None
    assert len(result.equipment_links) == 1
    assert result.equipment_links[0].equipment.id == equipment.id


def test_add_inactive_equipment(db_session_factory, fishing_catch):
    """Inactive equipment can still be assigned to a catch."""

    service = FishingCatchService(db_session_factory)
    equipment = create_equipment(
        db_session_factory,
        is_active=False,
    )

    service.add_equipment(
        catch_id=fishing_catch.id,
        equipment_id=equipment.id,
    )

    result = service.get_by_id(fishing_catch.id)

    assert result is not None
    assert len(result.equipment_links) == 1
    assert result.equipment_links[0].equipment.is_active is False


def test_add_duplicate_equipment(db_session_factory, fishing_catch):
    service = FishingCatchService(db_session_factory)
    equipment = create_equipment(db_session_factory)

    service.add_equipment(fishing_catch.id, equipment.id)

    with pytest.raises(ValueError, match="already assigned"):
        service.add_equipment(fishing_catch.id, equipment.id)


def test_add_equipment_to_nonexistent_catch(db_session_factory):
    service = FishingCatchService(db_session_factory)
    equipment = create_equipment(db_session_factory)

    with pytest.raises(ValueError, match="Fishing catch 999 does not exist"):
        service.add_equipment(999, equipment.id)


def test_add_nonexistent_equipment(db_session_factory, fishing_catch):
    service = FishingCatchService(db_session_factory)

    with pytest.raises(ValueError, match="Equipment 999 does not exist"):
        service.add_equipment(fishing_catch.id, 999)


def test_remove_equipment(db_session_factory, fishing_catch):
    service = FishingCatchService(db_session_factory)
    equipment = create_equipment(db_session_factory)

    service.add_equipment(fishing_catch.id, equipment.id)
    service.remove_equipment(fishing_catch.id, equipment.id)

    result = service.get_by_id(fishing_catch.id)

    assert result is not None
    assert result.equipment_links == []


def test_remove_unassigned_equipment(db_session_factory, fishing_catch):
    service = FishingCatchService(db_session_factory)
    equipment = create_equipment(db_session_factory)

    with pytest.raises(ValueError, match="is not assigned"):
        service.remove_equipment(fishing_catch.id, equipment.id)
