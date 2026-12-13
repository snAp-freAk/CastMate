from castmate.database.models.equipment import (
    Equipment,
    ReelSpecifications,
    RodSpecifications,
)
from castmate.database.models.fishing_catch import FishingCatch
from castmate.database.models.fishing_spot import FishingSpot
from castmate.database.models.fishing_trip import (
    FishingTrip,
    FishingTripSpot,
)

__all__ = [
    "FishingCatch",
    "FishingSpot",
    "FishingTrip",
    "FishingTripSpot",
    "Equipment",
    "ReelSpecifications",
    "RodSpecifications",
]
