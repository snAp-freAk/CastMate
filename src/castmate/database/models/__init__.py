from castmate.database.models.equipment import (
    Equipment,
    ReelSpecifications,
    RodSpecifications,
)
from castmate.database.models.fishing_catch import (
    FishingCatch,
    FishingCatchEquipment,
)
from castmate.database.models.fishing_spot import FishingSpot
from castmate.database.models.fishing_trip import (
    FishingTrip,
    FishingTripSpot,
)

__all__ = [
    "FishingCatchEquipment",
    "FishingCatch",
    "FishingSpot",
    "FishingTrip",
    "FishingTripSpot",
    "Equipment",
    "ReelSpecifications",
    "RodSpecifications",
]
