from castmate.database.repositories.equipment import EquipmentRepository
from castmate.database.repositories.fishing_catch import (
    FishingCatchRepository,
)
from castmate.database.repositories.fishing_spot import (
    FishingSpotRepository,
)
from castmate.database.repositories.fishing_trip import (
    FishingTripRepository,
)

__all__ = [
    "FishingCatchRepository",
    "FishingSpotRepository",
    "FishingTripRepository",
    "EquipmentRepository",
]
