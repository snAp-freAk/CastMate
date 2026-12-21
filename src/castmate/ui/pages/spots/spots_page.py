from PyQt6.QtCore import Qt
from PyQt6.QtGui import QShowEvent
from PyQt6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from castmate.services.body_of_water import BodyOfWaterService
from castmate.services.fishing_spot import FishingSpotService
from castmate.ui.pages.spots.fishing_spot_dialog import FishingSpotDialog


class SpotsPage(QWidget):
    def __init__(
        self,
        spot_service: FishingSpotService,
        body_of_water_service: BodyOfWaterService,
        parent=None,
    ) -> None:
        super().__init__(parent)

        self.spot_service = spot_service
        self.body_of_water_service = body_of_water_service

        self._setup_ui()

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 20, 0, 0)
        layout.setSpacing(16)

        header = QHBoxLayout()

        title = QLabel("Your fishing spots")
        title.setObjectName("sectionTitle")

        self.add_spot_button = QPushButton("+ Add a spot")
        self.add_spot_button.setObjectName("PrimaryButton")
        self.add_spot_button.clicked.connect(self._open_add_spot_dialog)

        header.addWidget(title)
        header.addStretch()
        header.addWidget(self.add_spot_button)

        layout.addLayout(header)

        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setFrameShape(QFrame.Shape.NoFrame)

        self.spots_container = QWidget()
        self.spots_layout = QVBoxLayout(self.spots_container)
        self.spots_layout.setContentsMargins(0, 8, 0, 8)
        self.spots_layout.setSpacing(12)

        self.scroll_area.setWidget(self.spots_container)
        layout.addWidget(self.scroll_area)

    def showEvent(self, event: QShowEvent) -> None:
        super().showEvent(event)
        self._load_spots()

    def _load_spots(self) -> None:
        while self.spots_layout.count():
            item = self.spots_layout.takeAt(0)
            widget = item.widget()

            if widget is not None:
                widget.deleteLater()

        spots = self.spot_service.get_all()

        if not spots:
            empty_label = QLabel(
                "You haven't added any fishing spots yet.\n"
                "Add your first spot to get started."
            )
            empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            empty_label.setObjectName("emptyState")
            self.spots_layout.addWidget(empty_label)
            self.spots_layout.addStretch()
            return

        for spot in spots:
            self.spots_layout.addWidget(self._create_spot_card(spot))

        self.spots_layout.addStretch()

    def _create_spot_card(self, spot) -> QFrame:
        card = QFrame()
        card.setObjectName("spotCard")

        layout = QVBoxLayout(card)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(8)

        name = QLabel(spot.name)
        name.setObjectName("spotName")
        layout.addWidget(name)

        details = []

        if spot.water_type:
            details.append(spot.water_type.capitalize())

        if spot.body_of_water:
            details.append(spot.body_of_water.name)

        if details:
            type_label = QLabel(" · ".join(details))
            type_label.setObjectName("spotDetails")
            layout.addWidget(type_label)

        if spot.latitude is not None and spot.longitude is not None:
            coordinates = QLabel(f"{spot.latitude:.6f}, {spot.longitude:.6f}")
            coordinates.setObjectName("spotCoordinates")
            layout.addWidget(coordinates)

        if spot.description:
            description = QLabel(spot.description)
            description.setWordWrap(True)
            description.setObjectName("spotDescription")
            layout.addWidget(description)

        return card

    def _open_add_spot_dialog(self) -> None:
        dialog = FishingSpotDialog(
            self.spot_service,
            self.body_of_water_service,
            self,
        )

        if dialog.exec():
            self._load_spots()
