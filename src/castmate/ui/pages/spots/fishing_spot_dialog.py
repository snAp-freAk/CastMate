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

from castmate.database.models import FishingSpot
from castmate.services.body_of_water import BodyOfWaterService
from castmate.services.fishing_spot import FishingSpotService


class FishingSpotDialog(QDialog):
    WATER_TYPES = ["Lake", "Pond", "River", "Stream", "Canal", "Comercial"]

    def __init__(
        self,
        spot_service: FishingSpotService,
        body_of_water_service: BodyOfWaterService,
        parent=None,
        spot: FishingSpot | None = None,
    ) -> None:
        super().__init__(parent)

        self.spot_service = spot_service
        self.body_of_water_service = body_of_water_service
        self.spot = spot
        self.created_spot_id: int | None = None

        self.setWindowTitle("Edit fishing spot" if spot else "Add fishing spot")
        self.setMinimumWidth(460)

        layout = QVBoxLayout(self)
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

        self.add_body_of_water_button = QPushButton("+ Add body of water")
        self.add_body_of_water_button.clicked.connect(self._add_body_of_water)

        body_of_water_layout.addWidget(
            self.body_of_water_input,
            stretch=1,
        )
        body_of_water_layout.addWidget(self.add_body_of_water_button)

        self.latitude_input = QLineEdit()
        self.latitude_input.setPlaceholderText("Optional (-90 to 90)")

        self.longitude_input = QLineEdit()
        self.longitude_input.setPlaceholderText("Optional (-180 to 180)")

        self.notes_input = QTextEdit()
        self.notes_input.setPlaceholderText("Additional details...")
        self.notes_input.setMaximumHeight(100)

        form.addRow("Spot name", self.name_input)
        form.addRow("Water type", self.water_type_input)
        form.addRow("Body of water", body_of_water_row)
        form.addRow("Latitude", self.latitude_input)
        form.addRow("Longitude", self.longitude_input)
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

        if self.spot.latitude is not None:
            self.latitude_input.setText(str(self.spot.latitude))

        if self.spot.longitude is not None:
            self.longitude_input.setText(str(self.spot.longitude))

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
            latitude = (
                float(self.latitude_input.text())
                if self.latitude_input.text().strip()
                else None
            )
            longitude = (
                float(self.longitude_input.text())
                if self.longitude_input.text().strip()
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
