from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import (
    QFrame,
    QLabel,
    QPushButton,
    QVBoxLayout,
)


class Sidebar(QFrame):
    navigation_requested = pyqtSignal(str)

    def __init__(self) -> None:
        super().__init__()

        self.setObjectName("Sidebar")
        self.setFixedWidth(220)

        self.buttons: dict[str, QPushButton] = {}

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 24, 16, 20)
        layout.setSpacing(8)

        logo = QLabel("CastMate")
        logo.setObjectName("Logo")

        subtitle = QLabel("FISHING COMPANION")
        subtitle.setObjectName("SidebarSubtitle")

        layout.addWidget(logo)
        layout.addWidget(subtitle)
        layout.addSpacing(32)

        navigation_items = [
            ("home", "Home"),
            ("spots", "Fishing Spots"),
            ("trips", "Fishing Trips"),
            ("catches", "Catches"),
            ("equipment", "Equipment"),
            ("dashboard", "Dashboard"),
        ]

        for page_id, label in navigation_items:
            button = QPushButton(label)
            button.setObjectName("NavButton")
            button.setCheckable(True)
            button.setMinimumHeight(42)

            button.clicked.connect(
                lambda checked=False, key=page_id: self.navigation_requested.emit(key)
            )

            self.buttons[page_id] = button
            layout.addWidget(button)

        layout.addStretch()

        version = QLabel("CastMate · Development")
        version.setObjectName("SidebarVersion")
        layout.addWidget(version)

    def set_active_page(self, page_id: str) -> None:
        for key, button in self.buttons.items():
            button.setChecked(key == page_id)
