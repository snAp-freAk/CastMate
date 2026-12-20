from datetime import datetime

from PyQt6.QtCore import QDateTime
from PyQt6.QtWidgets import (
    QComboBox,
    QDateTimeEdit,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QLineEdit,
    QMessageBox,
    QVBoxLayout,
)

from castmate.services.fishing_spot import FishingSpotService


class StartTripDialog(QDialog):
    def __init__(
        self,
        spot_service: FishingSpotService,
        parent=None,
    ) -> None:
        super().__init__(parent)

        self.spot_service = spot_service
        self.selected_spot_id: int | None = None

        self.setWindowTitle("Start fishing trip")
        self.setMinimumWidth(400)

        layout = QVBoxLayout(self)
        form = QFormLayout()
        form.setSpacing(12)

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("e.g. Morning at the lake")

        self.started_at_input = QDateTimeEdit()
        self.started_at_input.setDateTime(QDateTime.currentDateTime())
        self.started_at_input.setCalendarPopup(True)

        self.spot_input = QComboBox()
        self._load_spots()

        form.addRow("Trip name", self.name_input)
        form.addRow("Start date and time", self.started_at_input)
        form.addRow("Fishing spot", self.spot_input)

        layout.addLayout(form)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Cancel | QDialogButtonBox.StandardButton.Ok
        )
        buttons.button(QDialogButtonBox.StandardButton.Ok).setText("Start trip")

        buttons.accepted.connect(self._validate_and_accept)
        buttons.rejected.connect(self.reject)

        layout.addWidget(buttons)

    def _load_spots(self) -> None:
        spots = self.spot_service.get_all()

        for spot in spots:
            self.spot_input.addItem(spot.name, spot.id)

    def _validate_and_accept(self) -> None:
        if self.spot_input.count() == 0:
            QMessageBox.warning(
                self,
                "No fishing spots",
                "Create a fishing spot before starting a trip.",
            )
            return

        self.selected_spot_id = self.spot_input.currentData()
        self.accept()

    @property
    def trip_name(self) -> str | None:
        return self.name_input.text().strip() or None

    @property
    def started_at(self) -> datetime:
        return self.started_at_input.dateTime().toPyDateTime()
