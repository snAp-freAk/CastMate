from PyQt6.QtWidgets import (
    QHBoxLayout,
    QMainWindow,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from castmate.database.connection import SessionLocal
from castmate.services.body_of_water import BodyOfWaterService
from castmate.services.equipment import EquipmentService
from castmate.services.fishing_catch import FishingCatchService
from castmate.services.fishing_spot import FishingSpotService
from castmate.services.fishing_trip import FishingTripService
from castmate.ui.pages.catches.catches_page import CatchesPage
from castmate.ui.pages.home.home_page import HomePage
from castmate.ui.pages.placeholder_page import PlaceholderPage
from castmate.ui.pages.spots.spots_page import SpotsPage
from castmate.ui.pages.trips.trips_page import TripsPage
from castmate.ui.widgets.sidebar import Sidebar
from castmate.ui.widgets.topbar import Topbar


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()

        self.setWindowTitle("CastMate")
        self.resize(1200, 800)
        self.setMinimumSize(900, 600)

        self.pages = {}
        self.page_metadata = {
            "home": (
                "FRIDAY, 18. DECEMBER",
                "Tight lines tonight,",
                (
                    "A quiet moment to look back at what you caught "
                    "and plan the next cast."
                ),
            ),
            "spots": (
                "FISHING SPOTS",
                "Places you know,",
                (
                    "The lakes, ponds and rivers you return to — "
                    "with the little details that make them yours."
                ),
            ),
            "trips": (
                "FISHING TRIPS",
                "Fishing Trips",
                "Plan and review your fishing trips.",
            ),
            "catches": (
                "CATCH TRACKING",
                "Your trophies,",
                "Every fish worth remembering, with the water it came from.",
            ),
            "equipment": (
                "EQUIPMENT",
                "Link between fish and you",
                (
                    "Rods, reels, lines and the lures you trust — "
                    "all in one place before you head out."
                ),
            ),
            "insights": (
                "STATISTICS & INSIGHTS",
                "Your season so far",
                "A quiet look at the numbers behind all those early mornings.",
            ),
            "journal": (
                "FISHING JOURNAL",
                "Your season so far",
                (
                    "The light, the quiet, the one that got away — "
                    "keep the memories alongside the records."
                ),
            ),
            "weather": (
                "WEATHER",
                "Conditions on the water",
                (
                    "A seven-day outlook for the spots you've saved, "
                    "so you can pick your moment."
                ),
            ),
        }

        self.catch_service = FishingCatchService(SessionLocal)
        self.trip_service = FishingTripService(SessionLocal)
        self.spot_service = FishingSpotService(SessionLocal)
        self.body_of_water_service = BodyOfWaterService(SessionLocal)
        self.equipment_service = EquipmentService(SessionLocal)

        self._setup_ui()
        self._setup_pages()

        self.sidebar.navigation_requested.connect(self.navigate_to)
        
        self.navigate_to("spots")
        self.navigate_to("home")

    def _setup_ui(self) -> None:
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        self.sidebar = Sidebar()
        main_layout.addWidget(self.sidebar)

        content_widget = QWidget()
        content_layout = QVBoxLayout(content_widget)
        content_layout.setContentsMargins(32, 28, 32, 24)
        content_layout.setSpacing(0)

        self.topbar = Topbar()
        content_layout.addWidget(self.topbar)

        self.page_stack = QStackedWidget()
        content_layout.addWidget(self.page_stack)

        main_layout.addWidget(content_widget, stretch=1)

    def _setup_pages(self) -> None:
        page_widgets = {
            "home": HomePage(),
            "spots": SpotsPage(
                self.spot_service,
                self.body_of_water_service,
            ),
            "trips": TripsPage(
                self.trip_service,
                self.spot_service,
                self.body_of_water_service,
            ),
            "catches": CatchesPage(
                self.catch_service,
                self.trip_service,
                self.equipment_service,
            ),
            "equipment": PlaceholderPage(
                "Equipment",
                "Your fishing equipment will appear here.",
            ),
            "insights": PlaceholderPage(
                "Insights",
                "Your fishing statistics will appear here.",
            ),
            "journal": PlaceholderPage(
                "Journal",
                "Your fishing statistics will appear here.",
            ),
            "weather": PlaceholderPage(
                "Weather",
                "Your fishing statistics will appear here.",
            ),
        }

        for page_id, page in page_widgets.items():
            self.pages[page_id] = page
            self.page_stack.addWidget(page)

    def navigate_to(self, page_id: str) -> None:
        if page_id not in self.pages:
            return

        self.page_stack.setCurrentWidget(self.pages[page_id])

        description, title, subtitle = self.page_metadata[page_id]
        self.topbar.set_page(description, title, subtitle)

        self.sidebar.set_active_page(page_id)
