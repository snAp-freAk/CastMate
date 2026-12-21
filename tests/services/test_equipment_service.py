from datetime import UTC, date, datetime, time

import pytest

from castmate.services.equipment import EquipmentService
from castmate.services.fishing_catch import FishingCatchService
from castmate.services.fishing_spot import FishingSpotService
from castmate.services.fishing_trip import FishingTripService


@pytest.fixture
def equipment_service(db_session_factory):
    return EquipmentService(db_session_factory)


@pytest.fixture
def rod(equipment_service):
    return equipment_service.create(
        name="Test Rod",
        category="rod",
        brand="Test Brand",
        model="R-100",
    )


@pytest.fixture
def reel(equipment_service):
    return equipment_service.create(
        name="Test Reel",
        category="reel",
        brand="Test Brand",
        model="RE-100",
    )


@pytest.fixture
def catch_context(db_session_factory):
    """Provide a trip and spot associated with each other."""

    spot_service = FishingSpotService(db_session_factory)
    trip_service = FishingTripService(db_session_factory)

    spot = spot_service.create(name="Test Lake")
    trip = trip_service.create(
        fishing_date=date(2026, 6, 1),
        start_time=time(8, 0),
    )
    trip_service.add_spot(trip.id, spot.id)

    return {
        "trip_id": trip.id,
        "spot_id": spot.id,
    }


@pytest.fixture
def fishing_catch(db_session_factory, catch_context):
    """Provide a persisted catch for equipment history tests."""

    service = FishingCatchService(db_session_factory)

    return service.create(
        fishing_trip_id=catch_context["trip_id"],
        fishing_spot_id=catch_context["spot_id"],
        species="Carp",
        caught_at=datetime(2026, 6, 1, 10, 0, tzinfo=UTC),
    )


# ---------------------------------------------------------------------------
# Create
# ---------------------------------------------------------------------------


def test_create_equipment(equipment_service):
    equipment = equipment_service.create(
        name="Fishing Rod",
        category="rod",
        brand="Shimano",
        model="Example Model",
        description="A test rod",
        purchase_date=date(2026, 1, 15),
        purchase_price=120.50,
    )

    assert equipment.id is not None
    assert equipment.name == "Fishing Rod"
    assert equipment.category == "rod"
    assert equipment.brand == "Shimano"
    assert equipment.model == "Example Model"
    assert equipment.description == "A test rod"
    assert equipment.purchase_date == date(2026, 1, 15)
    assert equipment.purchase_price == 120.50
    assert equipment.is_active is True


def test_create_inactive_equipment(equipment_service):
    equipment = equipment_service.create(
        name="Old Rod",
        category="rod",
        is_active=False,
    )

    assert equipment.is_active is False


def test_create_equipment_without_optional_fields(equipment_service):
    equipment = equipment_service.create(
        name="Basic Tackle",
        category="tackle",
    )

    assert equipment.id is not None
    assert equipment.brand is None
    assert equipment.model is None
    assert equipment.description is None
    assert equipment.purchase_date is None
    assert equipment.purchase_price is None


# ---------------------------------------------------------------------------
# Retrieve
# ---------------------------------------------------------------------------


def test_get_by_id(equipment_service, rod):
    result = equipment_service.get_by_id(rod.id)

    assert result is not None
    assert result.id == rod.id
    assert result.name == "Test Rod"


def test_get_by_id_nonexistent(equipment_service):
    result = equipment_service.get_by_id(999)

    assert result is None


def test_get_all(equipment_service):
    first = equipment_service.create(name="Rod", category="rod")
    second = equipment_service.create(name="Reel", category="reel")

    results = equipment_service.get_all()

    assert len(results) == 2
    assert {item.id for item in results} == {first.id, second.id}


def test_get_all_includes_inactive_equipment(equipment_service):
    active = equipment_service.create(
        name="Active Rod",
        category="rod",
    )
    inactive = equipment_service.create(
        name="Inactive Rod",
        category="rod",
        is_active=False,
    )

    results = equipment_service.get_all()

    assert {item.id for item in results} == {active.id, inactive.id}


def test_get_by_category(equipment_service):
    rod = equipment_service.create(name="Rod", category="rod")
    equipment_service.create(name="Reel", category="reel")

    results = equipment_service.get_by_category("rod")

    assert len(results) == 1
    assert results[0].id == rod.id


def test_get_by_category_includes_inactive_equipment(equipment_service):
    active = equipment_service.create(
        name="Active Rod",
        category="rod",
    )
    inactive = equipment_service.create(
        name="Inactive Rod",
        category="rod",
        is_active=False,
    )

    results = equipment_service.get_by_category("rod")

    assert {item.id for item in results} == {active.id, inactive.id}


def test_get_by_category_with_no_matches(equipment_service):
    results = equipment_service.get_by_category("unknown")

    assert results == []


# ---------------------------------------------------------------------------
# Update
# ---------------------------------------------------------------------------


def test_update_equipment(equipment_service, rod):
    result = equipment_service.update(
        rod.id,
        name="Updated Rod",
        brand="Updated Brand",
        purchase_price=150.0,
    )

    assert result.name == "Updated Rod"
    assert result.brand == "Updated Brand"
    assert result.purchase_price == 150.0


def test_update_equipment_nonexistent(equipment_service):
    with pytest.raises(ValueError, match="does not exist"):
        equipment_service.update(999, name="Unknown")


def test_update_equipment_unknown_field(equipment_service, rod):
    with pytest.raises(ValueError, match="Invalid equipment fields"):
        equipment_service.update(rod.id, unknown_field="value")


def test_failed_update_rolls_back(equipment_service, rod):
    with pytest.raises(ValueError, match="Invalid equipment fields"):
        equipment_service.update(
            rod.id,
            name="Updated Rod",
            unknown_field="value",
        )

    result = equipment_service.get_by_id(rod.id)

    assert result is not None
    assert result.name == "Test Rod"


# ---------------------------------------------------------------------------
# Delete
# ---------------------------------------------------------------------------


def test_delete_equipment(equipment_service, rod):
    equipment_service.delete(rod.id)

    assert equipment_service.get_by_id(rod.id) is None


def test_delete_equipment_nonexistent(equipment_service):
    with pytest.raises(ValueError, match="does not exist"):
        equipment_service.delete(999)


def test_delete_equipment_with_catch_history(
    db_session_factory,
    equipment_service,
    fishing_catch,
    rod,
):
    catch_service = FishingCatchService(db_session_factory)
    catch_service.add_equipment(fishing_catch.id, rod.id)

    with pytest.raises(ValueError, match="has catch history"):
        equipment_service.delete(rod.id)

    # The failed transaction must leave the equipment intact.
    result = equipment_service.get_by_id(rod.id)

    assert result is not None
    assert result.id == rod.id


# ---------------------------------------------------------------------------
# Rod specifications
# ---------------------------------------------------------------------------


def test_add_rod_specifications(equipment_service, rod):
    result = equipment_service.add_rod_specifications(
        rod.id,
        length_mm=2700,
        power="Medium",
        action="Fast",
        sections=2,
        transport_length_mm=1400,
        weight_g=180,
        casting_weight_min_g=10,
        casting_weight_max_g=30,
    )

    assert result.length_mm == 2700
    assert result.power == "Medium"
    assert result.action == "Fast"
    assert result.sections == 2
    assert result.transport_length_mm == 1400
    assert result.weight_g == 180
    assert result.casting_weight_min_g == 10
    assert result.casting_weight_max_g == 30

    retrieved = equipment_service.get_by_id(rod.id)

    assert retrieved is not None
    assert retrieved.rod_specifications is not None
    assert retrieved.rod_specifications.length_mm == 2700


def test_add_rod_specifications_nonexistent_equipment(equipment_service):
    with pytest.raises(ValueError, match="does not exist"):
        equipment_service.add_rod_specifications(
            999,
            length_mm=2700,
        )


def test_add_rod_specifications_to_non_rod(equipment_service, reel):
    with pytest.raises(ValueError, match="only be added to rod"):
        equipment_service.add_rod_specifications(
            reel.id,
            length_mm=2700,
        )


def test_add_rod_specifications_twice(equipment_service, rod):
    equipment_service.add_rod_specifications(
        rod.id,
        length_mm=2700,
    )

    with pytest.raises(ValueError, match="already has rod specifications"):
        equipment_service.add_rod_specifications(
            rod.id,
            length_mm=3000,
        )


def test_add_rod_specifications_with_unknown_field(equipment_service, rod):
    with pytest.raises(ValueError, match="Invalid rod specification fields"):
        equipment_service.add_rod_specifications(
            rod.id,
            unknown_field="value",
        )


# ---------------------------------------------------------------------------
# Reel specifications
# ---------------------------------------------------------------------------


def test_add_reel_specifications(equipment_service, reel):
    result = equipment_service.add_reel_specifications(
        reel.id,
        gear_ratio="5.2:1",
        weight_g=250,
        bearing_count=6,
        max_drag_g=8000,
        line_capacity_length_m=200,
        line_capacity_diameter_mm=0.30,
    )

    assert result.gear_ratio == "5.2:1"
    assert result.weight_g == 250
    assert result.bearing_count == 6
    assert result.max_drag_g == 8000
    assert result.line_capacity_length_m == 200
    assert result.line_capacity_diameter_mm == 0.30

    retrieved = equipment_service.get_by_id(reel.id)

    assert retrieved is not None
    assert retrieved.reel_specifications is not None
    assert retrieved.reel_specifications.gear_ratio == "5.2:1"


def test_add_reel_specifications_nonexistent_equipment(equipment_service):
    with pytest.raises(ValueError, match="does not exist"):
        equipment_service.add_reel_specifications(
            999,
            gear_ratio="5.2:1",
        )


def test_add_reel_specifications_to_non_reel(equipment_service, rod):
    with pytest.raises(ValueError, match="only be added to reel"):
        equipment_service.add_reel_specifications(
            rod.id,
            gear_ratio="5.2:1",
        )


def test_add_reel_specifications_twice(equipment_service, reel):
    equipment_service.add_reel_specifications(
        reel.id,
        gear_ratio="5.2:1",
    )

    with pytest.raises(ValueError, match="already has reel specifications"):
        equipment_service.add_reel_specifications(
            reel.id,
            gear_ratio="6.2:1",
        )


def test_add_reel_specifications_with_unknown_field(equipment_service, reel):
    with pytest.raises(ValueError, match="Invalid reel specification fields"):
        equipment_service.add_reel_specifications(
            reel.id,
            unknown_field="value",
        )
