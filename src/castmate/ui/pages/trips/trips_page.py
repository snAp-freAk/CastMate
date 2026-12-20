from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from castmate.services.fishing_spot import FishingSpotService
from castmate.services.fishing_trip import FishingTripService
from castmate.ui.pages.trips.start_trip_dialog import StartTripDialog


class TripsPage(QWidget):
    def __init__(
        self,
        trip_service: FishingTripService,
        spot_service: FishingSpotService,
    ) -> None:
        super().__init__()

        self.trip_service = trip_service
        self.spot_service = spot_service
        self.trips = []

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 12, 0, 0)
        layout.setSpacing(20)

        # Toolbar
        toolbar = QHBoxLayout()
        toolbar.setSpacing(16)

        toolbar.addStretch()

        self.start_trip_button = QPushButton("+ Start fishing trip")
        self.start_trip_button.setObjectName("PrimaryButton")
        self.start_trip_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.start_trip_button.clicked.connect(self.start_trip)

        toolbar.addWidget(self.start_trip_button)

        layout.addLayout(toolbar)

        self.content_layout = QVBoxLayout()
        self.content_layout.setSpacing(20)

        layout.addLayout(self.content_layout)

        self.refresh_trips()

    def start_trip(self) -> None:
        dialog = StartTripDialog(self.spot_service, self)

        if dialog.exec() != QDialog.DialogCode.Accepted:
            return

        try:
            trip = self.trip_service.create(
                started_at=dialog.started_at,
                name=dialog.trip_name,
            )

            self.trip_service.add_spot(
                trip_id=trip.id,
                spot_id=dialog.selected_spot_id,
            )

        except (ValueError, RuntimeError) as error:
            QMessageBox.critical(
                self,
                "Could not start trip",
                str(error),
            )
            return

        self.refresh_trips()

    def refresh_trips(self) -> None:
        self._clear_layout(self.content_layout)

        self.trips = self.trip_service.get_all()

        if not self.trips:
            self._show_empty_state()
            return

    def _show_empty_state(self) -> None:
        empty_state = QFrame()
        empty_state.setObjectName("TripsEmptyState")

        empty_layout = QVBoxLayout(empty_state)
        empty_layout.setContentsMargins(24, 40, 24, 40)
        empty_layout.setSpacing(10)

        title = QLabel("No fishing trips yet")
        title.setObjectName("CardTitle")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        description = QLabel(
            "Start your first fishing trip to keep track "
            "of your fishing sessions, visited spots and catches."
        )
        description.setObjectName("CardDescription")
        description.setWordWrap(True)
        description.setAlignment(Qt.AlignmentFlag.AlignCenter)

        empty_layout.addWidget(title)
        empty_layout.addWidget(description)

        self.content_layout.addStretch()
        self.content_layout.addWidget(empty_state)
        self.content_layout.addStretch()

    @staticmethod
    def _clear_layout(layout) -> None:
        while layout.count():
            item = layout.takeAt(0)

            if widget := item.widget():
                widget.deleteLater()

            elif child_layout := item.layout():
                TripsPage._clear_layout(child_layout)
