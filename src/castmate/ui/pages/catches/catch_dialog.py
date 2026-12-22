from pathlib import Path

from PyQt6.QtCore import QDate, QDateTime, QTime
from PyQt6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDateTimeEdit,
    QDialog,
    QDialogButtonBox,
    QDoubleSpinBox,
    QFileDialog,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from castmate.database.models import Equipment, FishingCatch, FishingTrip
from castmate.services.equipment import EquipmentService
from castmate.services.fishing_catch import FishingCatchService
from castmate.services.fishing_trip import FishingTripService


class CatchDialog(QDialog):
    def __init__(
        self,
        catch_service: FishingCatchService,
        trip_service: FishingTripService,
        equipment_service: EquipmentService,
        parent=None,
        fishing_catch: FishingCatch | None = None,
    ) -> None:
        super().__init__(parent)

        self.catch_service = catch_service
        self.trip_service = trip_service
        self.equipment_service = equipment_service
        self.fishing_catch = fishing_catch

        self.saved_catch_id: int | None = None
        self._trips: list[FishingTrip] = []
        self._equipment: list[Equipment] = []

        self.setWindowTitle("Edit catch" if fishing_catch else "Log catch")
        self.setMinimumWidth(480)

        layout = QVBoxLayout(self)
        form = QFormLayout()
        form.setSpacing(12)

        # Fishing trip
        self.trip_input = QComboBox()
        self.trip_input.currentIndexChanged.connect(self._on_trip_changed)

        # Fishing spot
        self.spot_input = QComboBox()

        # Species
        self.species_input = QLineEdit()
        self.species_input.setPlaceholderText("e.g. Common carp")

        # Weight
        self.weight_input = QDoubleSpinBox()
        self.weight_input.setRange(0, 1000)
        self.weight_input.setDecimals(3)
        self.weight_input.setSuffix(" kg")
        self.weight_input.setSpecialValueText("Not specified")
        self.weight_input.setValue(0)

        # Length
        self.length_input = QDoubleSpinBox()
        self.length_input.setRange(0, 1000)
        self.length_input.setDecimals(1)
        self.length_input.setSuffix(" cm")
        self.length_input.setSpecialValueText("Not specified")
        self.length_input.setValue(0)

        # Date and time
        self.caught_at_input = QDateTimeEdit()
        self.caught_at_input.setCalendarPopup(True)
        self.caught_at_input.setDisplayFormat("dd.MM.yyyy HH:mm")
        self.caught_at_input.setDateTime(QDateTime.currentDateTime())

        # Bait
        self.bait_input = QLineEdit()
        self.bait_input.setPlaceholderText("e.g. Sweet corn")

        # Equipment
        self.equipment_checkboxes: list[tuple[int, QCheckBox]] = []

        self.equipment_container = QWidget()
        self.equipment_layout = QVBoxLayout(self.equipment_container)
        self.equipment_layout.setContentsMargins(0, 0, 0, 0)
        self.equipment_layout.setSpacing(6)

        self.equipment_placeholder = QLabel("No equipment available.")
        self.equipment_layout.addWidget(self.equipment_placeholder)

        # Photo
        self.photo_path: str | None = None

        self.photo_path_label = QLabel("No photo selected")
        self.photo_path_label.setWordWrap(True)

        self.select_photo_button = QPushButton("Choose photo")
        self.select_photo_button.clicked.connect(self._select_photo)

        self.remove_photo_button = QPushButton("Remove")
        self.remove_photo_button.clicked.connect(self._remove_photo)

        photo_row = QWidget()
        photo_layout = QHBoxLayout(photo_row)
        photo_layout.setContentsMargins(0, 0, 0, 0)
        photo_layout.setSpacing(8)

        photo_layout.addWidget(self.select_photo_button)
        photo_layout.addWidget(self.remove_photo_button)

        # Notes
        self.notes_input = QTextEdit()
        self.notes_input.setPlaceholderText("Additional details about this catch...")
        self.notes_input.setMaximumHeight(100)

        form.addRow("Fishing trip", self.trip_input)
        form.addRow("Fishing spot", self.spot_input)
        form.addRow("Species", self.species_input)
        form.addRow("Weight", self.weight_input)
        form.addRow("Length", self.length_input)
        form.addRow("Date and time", self.caught_at_input)
        form.addRow("Bait", self.bait_input)
        form.addRow("Equipment", self.equipment_container)
        form.addRow("Photo", photo_row)
        form.addRow("Photo file", self.photo_path_label)
        form.addRow("Notes", self.notes_input)

        layout.addLayout(form)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Cancel
            | QDialogButtonBox.StandardButton.Save
        )
        buttons.accepted.connect(self._save_catch)
        buttons.rejected.connect(self.reject)

        layout.addWidget(buttons)

        self._load_trips()
        self._load_equipment()
        self._populate_fields()

    def _load_trips(
        self,
        selected_trip_id: int | None = None,
    ) -> None:
        self._trips = self.trip_service.get_all()

        self.trip_input.blockSignals(True)
        self.trip_input.clear()

        for trip in self._trips:
            trip_name = trip.name or f"Fishing trip — {trip.fishing_date:%d.%m.%Y}"

            self.trip_input.addItem(
                f"{trip_name} ({trip.fishing_date:%d.%m.%Y})",
                trip.id,
            )

        if selected_trip_id is not None:
            index = self.trip_input.findData(selected_trip_id)

            if index >= 0:
                self.trip_input.setCurrentIndex(index)

        self.trip_input.blockSignals(False)
        self._load_spots()

    def _on_trip_changed(self) -> None:
        self._load_spots()

    def _load_spots(
        self,
        selected_spot_id: int | None = None,
    ) -> None:
        if selected_spot_id is None:
            selected_spot_id = self.spot_input.currentData()

        self.spot_input.clear()

        trip_id = self.trip_input.currentData()

        if trip_id is None:
            self.spot_input.addItem(
                "Select a fishing trip first",
                None,
            )
            self.spot_input.setEnabled(False)
            return

        trip = next(
            (item for item in self._trips if item.id == trip_id),
            None,
        )

        if trip is None:
            self.spot_input.addItem(
                "No fishing spots available",
                None,
            )
            self.spot_input.setEnabled(False)
            return

        self.spot_input.setEnabled(True)

        self.spot_input.addItem(
            "Select fishing spot",
            None,
        )

        for link in trip.spot_links:
            spot = link.fishing_spot

            body_name = spot.body_of_water.name if spot.body_of_water else None

            label = f"{spot.name} — {body_name}" if body_name else spot.name

            self.spot_input.addItem(
                label,
                spot.id,
            )

        if selected_spot_id is not None:
            index = self.spot_input.findData(selected_spot_id)

            if index >= 0:
                self.spot_input.setCurrentIndex(index)

    def _load_equipment(self) -> None:
        self._equipment = self.equipment_service.get_all()

        self._clear_equipment_layout()
        self.equipment_checkboxes.clear()

        if not self._equipment:
            self.equipment_placeholder = QLabel("No equipment available.")
            self.equipment_layout.addWidget(self.equipment_placeholder)
            return

        for equipment in self._equipment:
            checkbox = QCheckBox(self._equipment_label(equipment))

            self.equipment_layout.addWidget(checkbox)

            self.equipment_checkboxes.append((equipment.id, checkbox))

    @staticmethod
    def _equipment_label(
        equipment: Equipment,
    ) -> str:
        details = [
            equipment.brand,
            equipment.model,
        ]

        description = " ".join(item for item in details if item)

        if description:
            return f"{equipment.name} ({description})"

        return equipment.name

    def _clear_equipment_layout(self) -> None:
        while self.equipment_layout.count():
            item = self.equipment_layout.takeAt(0)

            widget = item.widget()

            if widget is not None:
                widget.deleteLater()

    def _populate_fields(self) -> None:
        if self.fishing_catch is None:
            return

        catch = self.fishing_catch

        trip_id = catch.fishing_trip_id
        spot_id = catch.fishing_spot_id

        self._load_trips(trip_id)
        self._load_spots(spot_id)

        self.species_input.setText(catch.species)

        if catch.weight is not None:
            self.weight_input.setValue(catch.weight)

        if catch.length is not None:
            self.length_input.setValue(catch.length)

        self.caught_at_input.setDateTime(
            QDateTime(
                QDate(
                    catch.caught_at.year,
                    catch.caught_at.month,
                    catch.caught_at.day,
                ),
                QTime(
                    catch.caught_at.hour,
                    catch.caught_at.minute,
                    catch.caught_at.second,
                ),
            )
        )

        self.bait_input.setText(catch.bait or "")

        self.notes_input.setPlainText(catch.notes or "")

        self.photo_path = catch.photo_path
        self._update_photo_label()

        selected_equipment_ids = {link.equipment_id for link in catch.equipment_links}

        for equipment_id, checkbox in self.equipment_checkboxes:
            checkbox.setChecked(equipment_id in selected_equipment_ids)

    def _select_photo(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self,
            "Select catch photo",
            "",
            ("Images (*.png *.jpg *.jpeg *.webp *.bmp);;All files (*)"),
        )

        if not path:
            return

        self.photo_path = path
        self._update_photo_label()

    def _remove_photo(self) -> None:
        self.photo_path = None
        self._update_photo_label()

    def _update_photo_label(self) -> None:
        if self.photo_path:
            self.photo_path_label.setText(Path(self.photo_path).name)
        else:
            self.photo_path_label.setText("No photo selected")

    def _save_catch(self) -> None:
        trip_id = self.trip_input.currentData()
        spot_id = self.spot_input.currentData()

        species = self.species_input.text().strip()

        if trip_id is None:
            QMessageBox.warning(
                self,
                "Missing fishing trip",
                "Please select a fishing trip.",
            )
            return

        if spot_id is None:
            QMessageBox.warning(
                self,
                "Missing fishing spot",
                "Please select a fishing spot assigned to this trip.",
            )
            return

        if not species:
            QMessageBox.warning(
                self,
                "Missing species",
                "Please enter the fish species.",
            )
            return

        caught_at = self.caught_at_input.dateTime().toPyDateTime()

        changes = {
            "species": species,
            "weight": (
                self.weight_input.value() if self.weight_input.value() > 0 else None
            ),
            "length": (
                self.length_input.value() if self.length_input.value() > 0 else None
            ),
            "caught_at": caught_at,
            "bait": self.bait_input.text().strip() or None,
            "notes": (self.notes_input.toPlainText().strip() or None),
            "photo_path": self.photo_path,
        }

        selected_equipment_ids = {
            equipment_id
            for equipment_id, checkbox in self.equipment_checkboxes
            if checkbox.isChecked()
        }

        try:
            if self.fishing_catch is None:
                saved_catch = self.catch_service.create(
                    fishing_trip_id=trip_id,
                    fishing_spot_id=spot_id,
                    **changes,
                )

                self.saved_catch_id = saved_catch.id

                for equipment_id in selected_equipment_ids:
                    self.catch_service.add_equipment(
                        saved_catch.id,
                        equipment_id,
                    )

            else:
                saved_catch = self.catch_service.update(
                    self.fishing_catch.id,
                    **changes,
                )

                self.saved_catch_id = saved_catch.id

                existing_equipment_ids = {
                    link.equipment_id for link in self.fishing_catch.equipment_links
                }

                for equipment_id in existing_equipment_ids - selected_equipment_ids:
                    self.catch_service.remove_equipment(
                        self.fishing_catch.id,
                        equipment_id,
                    )

                for equipment_id in selected_equipment_ids - existing_equipment_ids:
                    self.catch_service.add_equipment(
                        self.fishing_catch.id,
                        equipment_id,
                    )

        except ValueError as error:
            QMessageBox.warning(
                self,
                "Could not save catch",
                str(error),
            )
            return

        self.accept()
