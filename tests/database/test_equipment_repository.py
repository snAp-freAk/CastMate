from datetime import UTC, date, datetime, time

import pytest
from sqlalchemy.orm import Session

from castmate.database.models import Equipment
from castmate.database.repositories import (
    EquipmentRepository,
    FishingCatchRepository,
    FishingSpotRepository,
    FishingTripRepository,
)


@pytest.fixture
def repository(db_session: Session) -> EquipmentRepository:
    return EquipmentRepository(db_session)


def create_rod(repository: EquipmentRepository) -> Equipment:
    return repository.create(
        name="Test Fishing Rod",
        category="rod",
        brand="Test Brand",
        model="Test Model",
    )


def create_reel(repository: EquipmentRepository) -> Equipment:
    return repository.create(
        name="Test Fishing Reel",
        category="reel",
        brand="Test Brand",
        model="Test Model",
    )


def test_create_equipment(repository: EquipmentRepository) -> None:
    equipment = repository.create(
        name="Fishing Rod",
        category="rod",
        brand="Shimano",
        model="Expride",
        description="A test fishing rod.",
        purchase_date=date(2026, 5, 10),
        purchase_price=150.0,
    )

    assert equipment.id is not None
    assert equipment.name == "Fishing Rod"
    assert equipment.category == "rod"
    assert equipment.brand == "Shimano"
    assert equipment.model == "Expride"
    assert equipment.description == "A test fishing rod."
    assert equipment.purchase_date == date(2026, 5, 10)
    assert equipment.purchase_price == 150.0
    assert equipment.is_active is True


def test_create_equipment_with_defaults(
    repository: EquipmentRepository,
) -> None:
    equipment = repository.create(
        name="Fishing Hook",
        category="hook",
    )

    assert equipment.id is not None
    assert equipment.brand is None
    assert equipment.model is None
    assert equipment.description is None
    assert equipment.purchase_date is None
    assert equipment.purchase_price is None
    assert equipment.is_active is True


def test_get_equipment_by_id(repository: EquipmentRepository) -> None:
    created = create_rod(repository)

    equipment = repository.get_by_id(created.id)

    assert equipment is not None
    assert equipment.id == created.id
    assert equipment.name == "Test Fishing Rod"


def test_get_equipment_by_id_returns_none_for_missing_id(
    repository: EquipmentRepository,
) -> None:
    equipment = repository.get_by_id(999)

    assert equipment is None


def test_get_all_equipment(repository: EquipmentRepository) -> None:
    first = repository.create(name="Rod A", category="rod")
    second = repository.create(name="Reel A", category="reel")
    third = repository.create(name="Rod B", category="rod")

    equipment = repository.get_all()

    assert len(equipment) == 3
    assert {item.id for item in equipment} == {
        first.id,
        second.id,
        third.id,
    }


def test_get_by_category(repository: EquipmentRepository) -> None:
    repository.create(name="Rod A", category="rod")
    repository.create(name="Rod B", category="rod")
    repository.create(name="Reel A", category="reel")

    equipment = repository.get_by_category("rod")

    assert len(equipment) == 2
    assert all(item.category == "rod" for item in equipment)
    assert [item.name for item in equipment] == ["Rod A", "Rod B"]


def test_get_by_category_returns_empty_list_when_no_matches(
    repository: EquipmentRepository,
) -> None:
    create_rod(repository)

    equipment = repository.get_by_category("lure")

    assert equipment == []


def test_update_equipment(repository: EquipmentRepository) -> None:
    equipment = create_rod(repository)

    updated = repository.update(
        equipment,
        name="Updated Fishing Rod",
        brand="Shimano",
        purchase_price=200.0,
        is_active=False,
    )

    assert updated.name == "Updated Fishing Rod"
    assert updated.brand == "Shimano"
    assert updated.purchase_price == 200.0
    assert updated.is_active is False


def test_update_rejects_unknown_fields(
    repository: EquipmentRepository,
) -> None:
    equipment = create_rod(repository)

    with pytest.raises(ValueError, match="Invalid equipment fields"):
        repository.update(equipment, unknown_field="value")


def test_delete_equipment(repository: EquipmentRepository) -> None:
    equipment = create_rod(repository)
    equipment_id = equipment.id

    repository.delete(equipment)

    assert repository.get_by_id(equipment_id) is None


def test_add_rod_specifications(
    repository: EquipmentRepository,
) -> None:
    equipment = create_rod(repository)

    specifications = repository.add_rod_specifications(
        equipment.id,
        length_mm=2400,
        power="Medium",
        action="Fast",
        sections=2,
        transport_length_mm=1250,
        weight_g=130.0,
        casting_weight_min_g=7.0,
        casting_weight_max_g=21.0,
    )

    assert specifications.equipment_id == equipment.id
    assert specifications.length_mm == 2400
    assert specifications.power == "Medium"
    assert specifications.action == "Fast"
    assert specifications.sections == 2
    assert specifications.transport_length_mm == 1250
    assert specifications.weight_g == 130.0
    assert specifications.casting_weight_min_g == 7.0
    assert specifications.casting_weight_max_g == 21.0

    retrieved = repository.get_by_id(equipment.id)

    assert retrieved is not None
    assert retrieved.rod_specifications is not None
    assert retrieved.rod_specifications.length_mm == 2400


def test_add_reel_specifications(
    repository: EquipmentRepository,
) -> None:
    equipment = create_reel(repository)

    specifications = repository.add_reel_specifications(
        equipment.id,
        gear_ratio="6.2:1",
        weight_g=210.0,
        bearing_count=7,
        max_drag_g=5000.0,
        line_capacity_length_m=150.0,
        line_capacity_diameter_mm=0.25,
    )

    assert specifications.equipment_id == equipment.id
    assert specifications.gear_ratio == "6.2:1"
    assert specifications.weight_g == 210.0
    assert specifications.bearing_count == 7
    assert specifications.max_drag_g == 5000.0
    assert specifications.line_capacity_length_m == 150.0
    assert specifications.line_capacity_diameter_mm == 0.25

    retrieved = repository.get_by_id(equipment.id)

    assert retrieved is not None
    assert retrieved.reel_specifications is not None
    assert retrieved.reel_specifications.gear_ratio == "6.2:1"


def test_add_rod_specifications_rejects_missing_equipment(
    repository: EquipmentRepository,
) -> None:
    with pytest.raises(ValueError, match="does not exist"):
        repository.add_rod_specifications(999, length_mm=2400)


def test_add_reel_specifications_rejects_missing_equipment(
    repository: EquipmentRepository,
) -> None:
    with pytest.raises(ValueError, match="does not exist"):
        repository.add_reel_specifications(999, gear_ratio="6.2:1")


def test_rod_specifications_reject_wrong_category(
    repository: EquipmentRepository,
) -> None:
    equipment = create_reel(repository)

    with pytest.raises(ValueError, match="only be added to rod"):
        repository.add_rod_specifications(
            equipment.id,
            length_mm=2400,
        )


def test_reel_specifications_reject_wrong_category(
    repository: EquipmentRepository,
) -> None:
    equipment = create_rod(repository)

    with pytest.raises(ValueError, match="only be added to reel"):
        repository.add_reel_specifications(
            equipment.id,
            gear_ratio="6.2:1",
        )


def test_rod_specifications_reject_duplicates(
    repository: EquipmentRepository,
) -> None:
    equipment = create_rod(repository)

    repository.add_rod_specifications(equipment.id, length_mm=2400)

    with pytest.raises(ValueError, match="already has rod specifications"):
        repository.add_rod_specifications(equipment.id, length_mm=2700)


def test_reel_specifications_reject_duplicates(
    repository: EquipmentRepository,
) -> None:
    equipment = create_reel(repository)

    repository.add_reel_specifications(equipment.id, gear_ratio="6.2:1")

    with pytest.raises(ValueError, match="already has reel specifications"):
        repository.add_reel_specifications(
            equipment.id,
            gear_ratio="5.2:1",
        )


def test_rod_specifications_reject_unknown_fields(
    repository: EquipmentRepository,
) -> None:
    equipment = create_rod(repository)

    with pytest.raises(ValueError, match="Invalid rod specification fields"):
        repository.add_rod_specifications(
            equipment.id,
            invalid_field="value",
        )


def test_reel_specifications_reject_unknown_fields(
    repository: EquipmentRepository,
) -> None:
    equipment = create_reel(repository)

    with pytest.raises(ValueError, match="Invalid reel specification fields"):
        repository.add_reel_specifications(
            equipment.id,
            invalid_field="value",
        )


def test_rollback_equipment_creation(
    db_session: Session,
    repository: EquipmentRepository,
) -> None:
    equipment = create_rod(repository)
    equipment_id = equipment.id

    db_session.rollback()

    assert db_session.get(Equipment, equipment_id) is None


def test_delete_equipment_with_catch_history_is_rejected(
    db_session: Session,
    repository: EquipmentRepository,
) -> None:
    # Create equipment and a catch associated with it.
    equipment = repository.create(
        name="Fishing Rod",
        category="rod",
    )

    trip_repository = FishingTripRepository(db_session)
    spot_repository = FishingSpotRepository(db_session)

    trip = trip_repository.create(
        fishing_date=date(2026, 6, 15),
        start_time=time(6, 0),
    )
    spot = spot_repository.create(name="Test Lake")
    trip_repository.add_spot(trip.id, spot.id)

    catch_repository = FishingCatchRepository(db_session)
    fishing_catch = catch_repository.create(
        fishing_trip_id=trip.id,
        fishing_spot_id=spot.id,
        species="Carp",
        caught_at=datetime(2026, 6, 15, 8, 30, tzinfo=UTC),
    )

    catch_repository.add_equipment(fishing_catch.id, equipment.id)

    with pytest.raises(ValueError, match="has catch history"):
        repository.delete(equipment)

    assert db_session.get(Equipment, equipment.id) is not None


def test_delete_equipment_without_catch_history(
    repository: EquipmentRepository,
    db_session: Session,
) -> None:
    equipment = repository.create(
        name="Unused Fishing Rod",
        category="rod",
    )
    equipment_id = equipment.id

    repository.delete(equipment)

    assert db_session.get(Equipment, equipment_id) is None
