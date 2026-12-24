from PyQt6.QtCore import QDate, QTime, QSize
from PyQt6.QtWidgets import (
    QComboBox,
    QDateEdit,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QHBoxLayout,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTimeEdit,
    QVBoxLayout,
    QWidget,
)

import qtawesome as qta
from castmate.services.body_of_water import BodyOfWaterService
from castmate.services.fishing_spot import FishingSpotService
from castmate.ui.pages.spots.fishing_spot_dialog import FishingSpotDialog


class StartTripDialog(QDialog):
    def __init__(
        self,
        spot_service: FishingSpotService,
        body_of_water_service: BodyOfWaterService,
        parent=None,
    ) -> None:
        super().__init__(parent)

        self.setObjectName("FishingSpotDialog")

        self.spot_service = spot_service
        self.body_of_water_service = body_of_water_service
        self.selected_spot_id: int | None = None

        self.setWindowTitle("Log fishing trip")
        self.setMinimumWidth(440)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(18)
        form = QFormLayout()
        form.setSpacing(12)

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("e.g. Morning at the lake")

        self.fishing_date_input = QDateEdit()
        self.fishing_date_input.setDate(QDate.currentDate())
        self.fishing_date_input.setCalendarPopup(True)
        self.fishing_date_input.setDisplayFormat("dd.MM.yyyy")

        self.start_time_input = QTimeEdit()
        self.start_time_input.setDisplayFormat("HH:mm")
        self.start_time_input.setTime(QTime(0, 0))

        self.end_time_input = QTimeEdit()
        self.end_time_input.setDisplayFormat("HH:mm")
        self.end_time_input.setTime(QTime(23, 59))

        self.spot_input = QComboBox()
        self._load_spots()

        spot_row = QWidget()
        spot_layout = QHBoxLayout(spot_row)
        spot_layout.setContentsMargins(0, 0, 0, 0)
        spot_layout.setSpacing(8)

        self.add_spot_button = QPushButton()
        self.add_spot_button.setIcon(qta.icon("mdi.map-marker-plus", color="#1786e2"))
        self.add_spot_button.setIconSize(QSize(26, 26))
        self.add_spot_button.setFixedSize(38, 38)
        self.add_spot_button.clicked.connect(self._open_add_spot_dialog)

        spot_layout.addWidget(self.spot_input, stretch=1)
        spot_layout.addWidget(self.add_spot_button)

        form.addRow("Trip name", self.name_input)
        form.addRow("Fishing date", self.fishing_date_input)
        form.addRow("Start time", self.start_time_input)
        form.addRow("End time", self.end_time_input)
        form.addRow("Fishing spot", spot_row)

        layout.addLayout(form)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Cancel
            | QDialogButtonBox.StandardButton.Save
        )
        buttons.accepted.connect(self._validate_and_accept)
        buttons.rejected.connect(self.reject)

        layout.addWidget(buttons)

    def _load_spots(self, selected_spot_id: int | None = None) -> None:
        self.spot_input.clear()

        spots = self.spot_service.get_all()

        for spot in spots:
            self.spot_input.addItem(spot.name, spot.id)

        if selected_spot_id is not None:
            index = self.spot_input.findData(selected_spot_id)

            if index >= 0:
                self.spot_input.setCurrentIndex(index)

    def _open_add_spot_dialog(self) -> None:
        dialog = FishingSpotDialog(
            self.spot_service,
            self.body_of_water_service,
            self,
        )

        if dialog.exec() == QDialog.DialogCode.Accepted:
            self._load_spots(dialog.created_spot_id)

    def _validate_and_accept(self) -> None:
        if self.spot_input.count() == 0:
            QMessageBox.warning(
                self,
                "No fishing spots",
                "Create a fishing spot before logging a trip.",
            )
            return

        self.selected_spot_id = self.spot_input.currentData()

        if self.selected_spot_id is None:
            QMessageBox.warning(
                self,
                "No fishing spot selected",
                "Please select a fishing spot for this trip.",
            )
            return

        self.accept()

    @property
    def trip_name(self) -> str | None:
        return self.name_input.text().strip() or None

    @property
    def fishing_date(self):
        return self.fishing_date_input.date().toPyDate()

    @property
    def start_time(self):
        return self.start_time_input.time().toPyTime()

    @property
    def end_time(self):
        return self.end_time_input.time().toPyTime()
