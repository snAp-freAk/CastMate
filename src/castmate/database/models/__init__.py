from castmate.database.models.body_of_water import BodyOfWater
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
from castmate.database.models.fishing_technique import FishingTechnique
from castmate.database.models.fishing_trip import (
    FishingTrip,
    FishingTripSpot,
)

__all__ = [
    "BodyOfWater",
    "FishingCatchEquipment",
    "FishingCatch",
    "FishingSpot",
    "FishingTrip",
    "FishingTripSpot",
    "FishingTechnique",
    "Equipment",
    "ReelSpecifications",
    "RodSpecifications",
]
