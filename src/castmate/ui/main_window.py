from PyQt6.QtWidgets import (
    QHBoxLayout,
    QMainWindow,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from castmate.ui.pages.home.home_page import HomePage
from castmate.ui.pages.placeholder_page import PlaceholderPage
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
                "Home",
                "Your fishing overview and current conditions.",
            ),
            "spots": (
                "Fishing Spots",
                "Manage your favorite fishing locations.",
            ),
            "trips": (
                "Fishing Trips",
                "Plan and review your fishing trips.",
            ),
            "catches": (
                "Catches",
                "Keep track of your fishing catches.",
            ),
            "equipment": (
                "Equipment",
                "Manage your fishing equipment.",
            ),
            "dashboard": (
                "Dashboard",
                "Explore your fishing statistics and history.",
            ),
        }

        self._setup_ui()
        self._setup_pages()

        self.sidebar.navigation_requested.connect(self.navigate_to)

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
            "spots": PlaceholderPage(
                "Fishing Spots",
                "Your saved fishing locations will appear here.",
            ),
            "trips": PlaceholderPage(
                "Fishing Trips",
                "Your fishing trips will appear here.",
            ),
            "catches": PlaceholderPage(
                "Catches",
                "Your catch records will appear here.",
            ),
            "equipment": PlaceholderPage(
                "Equipment",
                "Your fishing equipment will appear here.",
            ),
            "dashboard": PlaceholderPage(
                "Dashboard",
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

        title, subtitle = self.page_metadata[page_id]
        self.topbar.set_page(title, subtitle)

        self.sidebar.set_active_page(page_id)
