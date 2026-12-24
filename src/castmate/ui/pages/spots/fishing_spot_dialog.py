from PyQt6.QtWidgets import (
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QHBoxLayout,
    QInputDialog,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from PyQt6.QtCore import QSize

import qtawesome as qta
from castmate.database.models import FishingSpot
from castmate.services.body_of_water import BodyOfWaterService
from castmate.services.fishing_spot import FishingSpotService


class FishingSpotDialog(QDialog):
    WATER_TYPES = ["River", "Lake", "Pond", "Stream", "Canal", "Comercial"]

    def __init__(
        self,
        spot_service: FishingSpotService,
        body_of_water_service: BodyOfWaterService,
        parent=None,
        spot: FishingSpot | None = None,
    ) -> None:
        super().__init__(parent)

        self.setObjectName("FishingSpotDialog")

        self.spot_service = spot_service
        self.body_of_water_service = body_of_water_service
        self.spot = spot
        self.created_spot_id: int | None = None

        self.setWindowTitle("Edit fishing spot" if spot else "Add fishing spot")
        self.setMinimumWidth(460)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(18)
        form = QFormLayout()
        form.setSpacing(12)

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("e.g. North shore")

        self.water_type_input = QComboBox()
        self.water_type_input.addItems(self.WATER_TYPES)
        self.water_type_input.currentTextChanged.connect(self._load_bodies_of_water)

        self.body_of_water_input = QComboBox()
        self.body_of_water_input.addItem("Select body of water", None)

        body_of_water_row = QWidget()
        body_of_water_layout = QHBoxLayout(body_of_water_row)
        body_of_water_layout.setContentsMargins(0, 0, 0, 0)
        body_of_water_layout.setSpacing(8)

        self.add_body_of_water_button = QPushButton()
        self.add_body_of_water_button.setIcon(qta.icon("mdi.water-plus", color="#1786e2"))
        self.add_body_of_water_button.setIconSize(QSize(26, 26))
        self.add_body_of_water_button.setFixedSize(38, 38)
        self.add_body_of_water_button.clicked.connect(self._add_body_of_water)

        self.remove_body_of_water_button = QPushButton()
        self.remove_body_of_water_button.setIcon(qta.icon("mdi.water-remove", color="#f87171"))
        self.remove_body_of_water_button.setIconSize(QSize(26, 26))
        self.remove_body_of_water_button.setFixedSize(38, 38)   
        self.remove_body_of_water_button.clicked.connect(self._remove_body_of_water)

        body_of_water_layout.addWidget(
            self.body_of_water_input,
            stretch=1,
        )
        body_of_water_layout.addWidget(self.add_body_of_water_button)
        body_of_water_layout.addWidget(self.remove_body_of_water_button)

        self.body_of_water_input.currentIndexChanged.connect(
            lambda: self.remove_body_of_water_button.setEnabled(
                self.body_of_water_input.currentData() is not None
            )
        )

        self.coordinates_input = QLineEdit()
        self.coordinates_input.setPlaceholderText("Example: 44.82015, 20.45527")

        self.notes_input = QTextEdit()
        self.notes_input.setPlaceholderText("Additional details...")
        self.notes_input.setMaximumHeight(100)

        form.addRow("Spot name", self.name_input)
        form.addRow("Water type", self.water_type_input)
        form.addRow("Body of water", body_of_water_row)
        form.addRow("Coordinates", self.coordinates_input)
        form.addRow("Notes", self.notes_input)

        layout.addLayout(form)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Cancel
            | QDialogButtonBox.StandardButton.Save
        )
        buttons.accepted.connect(self._save_spot)
        buttons.rejected.connect(self.reject)

        layout.addWidget(buttons)

        self._populate_fields()

    def _populate_fields(self) -> None:
        if self.spot is None:
            self._load_bodies_of_water()
            return

        self.name_input.setText(self.spot.name)

        if self.spot.water_type:
            index = self.water_type_input.findText(self.spot.water_type.capitalize())
            if index >= 0:
                self.water_type_input.setCurrentIndex(index)

        if (self.spot.latitude is not None) and (self.spot.longitude):
            self.coordinates_input.setText(str(self.spot.latitude) + ", " + str(self.spot.longitude))

        if self.spot.description:
            self.notes_input.setPlainText(self.spot.description)

        self._load_bodies_of_water(self.spot.body_of_water_id)

    def _load_bodies_of_water(
        self,
        selected_id: int | None = None,
    ) -> None:
        if selected_id is None:
            selected_id = self.body_of_water_input.currentData()

        self.body_of_water_input.clear()
        self.body_of_water_input.addItem("Select body of water", None)

        water_type = self.water_type_input.currentText().lower()
        bodies = self.body_of_water_service.get_all()

        for body in bodies:
            if body.water_type.lower() == water_type:
                self.body_of_water_input.addItem(body.name, body.id)

        if selected_id is not None:
            index = self.body_of_water_input.findData(selected_id)

            if index >= 0:
                self.body_of_water_input.setCurrentIndex(index)

    def _add_body_of_water(self) -> None:
        water_type = self.water_type_input.currentText().lower()

        name, accepted = QInputDialog.getText(
            self,
            "Add body of water",
            f"Enter the name of the {water_type}:",
        )

        if not accepted:
            return

        name = name.strip()

        if not name:
            QMessageBox.warning(
                self,
                "Missing name",
                "Please enter a name for the body of water.",
            )
            return

        try:
            body = self.body_of_water_service.create(
                name=name,
                water_type=water_type,
            )
        except ValueError as error:
            QMessageBox.warning(
                self,
                "Could not create body of water",
                str(error),
            )
            return

        self._load_bodies_of_water(body.id)

    def _remove_body_of_water(self) -> None:
        body_id = self.body_of_water_input.currentData()

        if body_id is None:
            QMessageBox.warning(
                self,
                "No body of water selected",
                "Please select a body of water to remove.",
            )
            return

        body_name = self.body_of_water_input.currentText()

        answer = QMessageBox.question(
            self,
            "Remove body of water",
            f"Are you sure you want to remove '{body_name}'?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )

        if answer != QMessageBox.StandardButton.Yes:
            return

        try:
            self.body_of_water_service.delete(body_id)
        except ValueError as error:
            QMessageBox.warning(
                self,
                "Could not remove body of water",
                str(error),
            )
            return

        self._load_bodies_of_water()


    def _save_spot(self) -> None:
        name = self.name_input.text().strip()

        if not name:
            QMessageBox.warning(
                self,
                "Missing spot name",
                "Please enter a name for the fishing spot.",
            )
            return

        try:
            latitude_str, longitude_str = tuple(self.coordinates_input.text().strip().split(", "))
            latitude = (
                float(latitude_str)
                if latitude_str
                else None
            )
            longitude = (
                float(longitude_str)
                if longitude_str
                else None
            )
        except ValueError:
            QMessageBox.warning(
                self,
                "Invalid coordinates",
                "Latitude and longitude must be valid numbers.",
            )
            return

        if latitude is not None and not -90 <= latitude <= 90:
            QMessageBox.warning(
                self,
                "Invalid latitude",
                "Latitude must be between -90 and 90.",
            )
            return

        if longitude is not None and not -180 <= longitude <= 180:
            QMessageBox.warning(
                self,
                "Invalid longitude",
                "Longitude must be between -180 and 180.",
            )
            return

        changes = {
            "name": name,
            "description": self.notes_input.toPlainText().strip() or None,
            "latitude": latitude,
            "longitude": longitude,
            "water_type": self.water_type_input.currentText().lower(),
            "body_of_water_id": self.body_of_water_input.currentData(),
        }

        try:
            if self.spot is not None:
                saved_spot = self.spot_service.update(
                    self.spot.id,
                    **changes,
                )
            else:
                saved_spot = self.spot_service.create(**changes)
        except ValueError as error:
            QMessageBox.warning(
                self,
                "Could not save spot",
                str(error),
            )
            return

        self.created_spot_id = saved_spot.id
        self.accept()
