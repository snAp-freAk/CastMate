import pytest
from sqlalchemy.orm import Session, sessionmaker

from castmate.database.models import FishingSpot
from castmate.services.fishing_spot import FishingSpotService


@pytest.fixture
def fishing_spot_service(
    db_session_factory: sessionmaker[Session],
) -> FishingSpotService:
    """Provide a fishing spot service."""

    return FishingSpotService(db_session_factory)


def test_create_fishing_spot(
    fishing_spot_service: FishingSpotService,
    db_session_factory: sessionmaker[Session],
):
    spot = fishing_spot_service.create(
        name="Lake Superior",
        description="Large freshwater lake",
        latitude=47.7,
        longitude=-87.5,
        water_type="lake",
    )

    assert spot.id is not None
    assert spot.name == "Lake Superior"
    assert spot.description == "Large freshwater lake"
    assert spot.latitude == 47.7
    assert spot.longitude == -87.5
    assert spot.water_type == "lake"

    with db_session_factory() as session:
        saved_spot = session.get(FishingSpot, spot.id)

        assert saved_spot is not None
        assert saved_spot.name == "Lake Superior"


def test_get_fishing_spot_by_id(
    fishing_spot_service: FishingSpotService,
):
    created_spot = fishing_spot_service.create(name="Lake Superior")

    spot = fishing_spot_service.get_by_id(created_spot.id)

    assert spot is not None
    assert spot.id == created_spot.id
    assert spot.name == "Lake Superior"


def test_get_nonexistent_fishing_spot(
    fishing_spot_service: FishingSpotService,
):
    spot = fishing_spot_service.get_by_id(999)

    assert spot is None


def test_get_all_fishing_spots(
    fishing_spot_service: FishingSpotService,
):
    fishing_spot_service.create(name="Lake Superior")
    fishing_spot_service.create(name="Lake Michigan")

    spots = fishing_spot_service.get_all()

    assert len(spots) == 2
    assert {spot.name for spot in spots} == {
        "Lake Superior",
        "Lake Michigan",
    }


def test_update_fishing_spot(
    fishing_spot_service: FishingSpotService,
):
    spot = fishing_spot_service.create(name="Old Name")

    updated_spot = fishing_spot_service.update(
        spot.id,
        name="New Name",
        description="Updated description",
    )

    assert updated_spot.id == spot.id
    assert updated_spot.name == "New Name"
    assert updated_spot.description == "Updated description"


def test_update_nonexistent_fishing_spot(
    fishing_spot_service: FishingSpotService,
):
    with pytest.raises(ValueError, match="Fishing spot 999 does not exist"):
        fishing_spot_service.update(999, name="New Name")


def test_delete_fishing_spot(
    fishing_spot_service: FishingSpotService,
):
    spot = fishing_spot_service.create(name="Lake Superior")

    fishing_spot_service.delete(spot.id)

    assert fishing_spot_service.get_by_id(spot.id) is None


def test_delete_nonexistent_fishing_spot(
    fishing_spot_service: FishingSpotService,
):
    with pytest.raises(ValueError, match="Fishing spot 999 does not exist"):
        fishing_spot_service.delete(999)


def test_failed_update_does_not_persist_changes(
    fishing_spot_service: FishingSpotService,
):
    spot = fishing_spot_service.create(name="Original Name")

    with pytest.raises(ValueError):
        fishing_spot_service.update(
            spot.id,
            invalid_field="Invalid value",
        )

    saved_spot = fishing_spot_service.get_by_id(spot.id)

    assert saved_spot is not None
    assert saved_spot.name == "Original Name"
