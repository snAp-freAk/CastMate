from collections import defaultdict
from collections.abc import Callable
from datetime import datetime
from pathlib import Path

import qtawesome as qta
from PyQt6.QtCore import QRect, Qt
from PyQt6.QtGui import QPainter, QPainterPath, QPixmap
from PyQt6.QtWidgets import (
    QComboBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from castmate.database.models import FishingCatch
from castmate.services.equipment import EquipmentService
from castmate.services.fishing_catch import FishingCatchService
from castmate.services.fishing_trip import FishingTripService
from castmate.ui.pages.catches.catch_dialog import CatchDialog


class CatchCard(QFrame):
    def __init__(
        self,
        fishing_catch: FishingCatch,
        on_edit: Callable[[], None],
        on_delete: Callable[[], None],
    ) -> None:
        super().__init__()

        self.setObjectName("CatchCard")
        self.setSizePolicy(
            QSizePolicy.Policy.Fixed,
            QSizePolicy.Policy.Fixed,
        )
        
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(10, 10, 10, 14)
        main_layout.setSpacing(8)

        layout = QVBoxLayout()
        layout.setContentsMargins(14, 13, 14, 12)
        layout.setSpacing(8)

        # Photo
        photo = QLabel()
        photo.setObjectName("CatchPhoto")
        photo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        photo.setFixedHeight(150)

        photo_path = fishing_catch.photo_path

        if photo_path and Path(photo_path).is_file():
            pixmap = QPixmap(photo_path)

            if not pixmap.isNull():
                photo.setPixmap(self._create_rounded_photo(pixmap))
            else:
                photo.setText("No photo")
                photo.setObjectName("CatchPhotoPlaceholder")
        else:
            photo.setText("No photo")
            photo.setObjectName("CatchPhotoPlaceholder")

        main_layout.addWidget(photo)

        # Species
        species = QLabel(fishing_catch.species)
        species.setObjectName("CatchSpecies")
        species.setWordWrap(True)
        layout.addWidget(species)

        # Separator line
        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.HLine)
        separator.setStyleSheet(
            "background-color: #3f3f46; border: none; max-height: 1px;"
        )
        layout.addWidget(separator)

        # Measurements
        measurements = QHBoxLayout()
        measurements.setSpacing(6)

        length_row = QHBoxLayout()
        length_row.setSpacing(6)

        weight_row = QHBoxLayout()
        weight_row.setSpacing(6)

        length = (
            f"{fishing_catch.length:g} cm" if fishing_catch.length is not None else "—"
        )
        weight = (
            f"{fishing_catch.weight:g} kg" if fishing_catch.weight is not None else "—"
        )

        length_icon = QLabel()
        length_icon.setPixmap(
            qta.icon(
                "fa6s.ruler",
                color="#1786e2",
            ).pixmap(15, 15)
        )
        length_icon.setStyleSheet("background: transparent; border: none;")
        length_label = QLabel(f"{length}")

        weight_icon = QLabel()
        weight_icon.setPixmap(
            qta.icon(
                "ri.scales-3-line",
                color="#1786e2",
            ).pixmap(15, 15)
        )
        weight_icon.setStyleSheet("background: transparent; border: none;")
        weight_label = QLabel(f"{weight}")

        length_label.setObjectName("CatchMeasurement")
        weight_label.setObjectName("CatchMeasurement")

        length_row.addWidget(length_icon)
        length_row.addWidget(length_label)

        weight_row.addWidget(weight_icon)
        weight_row.addWidget(weight_label)

        measurements.addLayout(length_row)
        measurements.addLayout(weight_row)
        measurements.addStretch()

        layout.addLayout(measurements)

        main_layout.addLayout(layout)

        # Fishing spot
        spot_name = fishing_catch.trip_spot.fishing_spot.name

        spot_row = QHBoxLayout()
        spot_row.setSpacing(6)

        pin_icon = QLabel()
        pin_icon.setPixmap(
            qta.icon(
                "fa5s.map-marker-alt",
                color="#73a548",
            ).pixmap(15, 15)
        )
        pin_icon.setStyleSheet("background: transparent; border: none;")

        spot = QLabel(spot_name)
        spot.setStyleSheet("background: transparent; color: #73a548")
        spot.setWordWrap(True)

        spot_row.addWidget(pin_icon)
        spot_row.addWidget(spot)
        spot_row.addStretch()

        layout.addLayout(spot_row)

        # Date
        date_label = QLabel(fishing_catch.caught_at.strftime("%d %b %Y · %H:%M"))
        date_label.setObjectName("CatchDate")
        layout.addWidget(date_label)

        # Separator line
        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.HLine)
        separator.setStyleSheet(
            "background-color: #3f3f46; border: none; max-height: 1px;"
        )
        layout.addWidget(separator)

        # Actions
        actions = QHBoxLayout()
        actions.setSpacing(8)

        edit_button = QPushButton("Edit")
        edit_button.setObjectName("SecondaryButton")
        edit_button.clicked.connect(on_edit)

        delete_button = QPushButton("Delete")
        delete_button.setObjectName("DangerButton")
        delete_button.clicked.connect(on_delete)

        actions.addWidget(edit_button)
        actions.addWidget(delete_button)
        actions.addStretch()

        layout.addLayout(actions)

    @staticmethod
    def _create_rounded_photo(pixmap: QPixmap) -> QPixmap:
        width = 300
        height = 150
        radius = 12

        scaled_pixmap = pixmap.scaled(
            width,
            height,
            Qt.AspectRatioMode.KeepAspectRatioByExpanding,
            Qt.TransformationMode.SmoothTransformation,
        )

        source_rect = QRect(
            (scaled_pixmap.width() - width) // 2,
            (scaled_pixmap.height() - height) // 2,
            width,
            height,
        )

        rounded_pixmap = QPixmap(width, height)
        rounded_pixmap.fill(Qt.GlobalColor.transparent)

        painter = QPainter(rounded_pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)

        path = QPainterPath()
        path.moveTo(0, height)
        path.lineTo(0, radius)
        path.quadTo(0, 0, radius, 0)
        path.lineTo(width - radius, 0)
        path.quadTo(width, 0, width, radius)
        path.lineTo(width, height)
        path.closeSubpath()

        painter.setClipPath(path)
        painter.drawPixmap(
            QRect(0, 0, width, height),
            scaled_pixmap,
            source_rect,
        )
        painter.end()

        return rounded_pixmap


class CatchesPage(QWidget):
    def __init__(
        self,
        catch_service: FishingCatchService,
        trip_service: FishingTripService,
        equipment_service: EquipmentService,
    ) -> None:
        super().__init__()

        self.catch_service = catch_service
        self.trip_service = trip_service
        self.equipment_service = equipment_service

        self.catches: list[FishingCatch] = []

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 12, 0, 0)
        layout.setSpacing(20)

        # Toolbar
        toolbar = QHBoxLayout()
        toolbar.setSpacing(16)

        group_container, self.group_filter = self._create_dropdown(
            "GROUP BY",
            ["None", "Species", "Fishing spot", "Month", "Year"],
        )

        sort_container, self.sort_filter = self._create_dropdown(
            "SORT BY",
            [
                "Newest first",
                "Oldest first",
                "Highest length",
                "Lowest length",
                "Highest weight",
                "Lowest weight",
            ],
        )

        toolbar.addWidget(group_container)
        toolbar.addWidget(sort_container)
        toolbar.addStretch()

        self.log_catch_button = QPushButton("+ Log catch")
        self.log_catch_button.setObjectName("PrimaryButton")
        self.log_catch_button.clicked.connect(self._open_add_dialog)

        toolbar.addWidget(
            self.log_catch_button,
            alignment=Qt.AlignmentFlag.AlignBottom,
        )

        layout.addLayout(toolbar)

        # Catch content
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setFrameShape(QFrame.Shape.NoFrame)
        self.scroll_area.setObjectName("CatchesScrollArea")

        self.content_widget = QWidget()
        self.content_layout = QVBoxLayout(self.content_widget)
        self.content_layout.setContentsMargins(0, 0, 0, 0)
        self.content_layout.setSpacing(20)

        self.scroll_area.setWidget(self.content_widget)
        layout.addWidget(self.scroll_area)

        self.group_filter.currentTextChanged.connect(self.refresh_catches)
        self.sort_filter.currentTextChanged.connect(self.refresh_catches)

        self.load_catches()

    def _create_dropdown(
        self,
        label_text: str,
        options: list[str],
    ) -> tuple[QWidget, QComboBox]:
        container = QWidget()
        layout = QHBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        label = QLabel(label_text)
        label.setObjectName("FilterLabel")

        dropdown = QComboBox()
        dropdown.setObjectName("FilterDropdown")
        dropdown.addItems(options)

        layout.addWidget(label)
        layout.addWidget(dropdown)

        return container, dropdown

    def load_catches(self) -> None:
        self.catches = self.catch_service.get_all()
        self.refresh_catches()

    def _open_add_dialog(self) -> None:
        dialog = CatchDialog(
            catch_service=self.catch_service,
            trip_service=self.trip_service,
            equipment_service=self.equipment_service,
            parent=self,
        )

        if dialog.exec() == dialog.DialogCode.Accepted:
            self.load_catches()

    def _open_edit_dialog(
        self,
        fishing_catch: FishingCatch,
    ) -> None:
        dialog = CatchDialog(
            catch_service=self.catch_service,
            trip_service=self.trip_service,
            equipment_service=self.equipment_service,
            parent=self,
            fishing_catch=fishing_catch,
        )

        if dialog.exec() == dialog.DialogCode.Accepted:
            self.load_catches()

    def _delete_catch(
        self,
        fishing_catch: FishingCatch,
    ) -> None:
        result = QMessageBox.question(
            self,
            "Delete catch",
            f"Are you sure you want to delete the {fishing_catch.species} catch?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )

        if result != QMessageBox.StandardButton.Yes:
            return

        try:
            self.catch_service.delete(fishing_catch.id)
        except ValueError as error:
            QMessageBox.warning(
                self,
                "Could not delete catch",
                str(error),
            )
            return

        self.load_catches()

    def refresh_catches(self) -> None:
        self._clear_layout(self.content_layout)

        if not self.catches:
            self._show_empty_state()
            return

        sort_by = self.sort_filter.currentText()
        group_by = self.group_filter.currentText()

        sorted_catches = self._sort_catches(
            self.catches,
            sort_by,
        )

        if group_by == "None":
            self._add_catch_grid(
                self.content_layout,
                sorted_catches,
            )
            self.content_layout.addStretch()
            return

        groups = self._group_catches(
            sorted_catches,
            group_by,
        )

        for group_name, group_catches in groups:
            heading = QLabel(group_name)
            heading.setObjectName("CatchGroupHeading")
            self.content_layout.addWidget(heading)

            self._add_catch_grid(
                self.content_layout,
                group_catches,
            )

        self.content_layout.addStretch()

    @staticmethod
    def _sort_catches(
        catches: list[FishingCatch],
        sort_by: str,
    ) -> list[FishingCatch]:
        if sort_by == "Newest first":
            return sorted(
                catches,
                key=lambda catch: catch.caught_at,
                reverse=True,
            )

        if sort_by == "Oldest first":
            return sorted(
                catches,
                key=lambda catch: catch.caught_at,
            )

        if sort_by == "Highest length":
            return sorted(
                catches,
                key=lambda catch: (
                    catch.length is None,
                    -(catch.length or 0),
                ),
            )

        if sort_by == "Lowest length":
            return sorted(
                catches,
                key=lambda catch: (
                    catch.length is None,
                    catch.length or 0,
                ),
            )

        if sort_by == "Highest weight":
            return sorted(
                catches,
                key=lambda catch: (
                    catch.weight is None,
                    -(catch.weight or 0),
                ),
            )

        if sort_by == "Lowest weight":
            return sorted(
                catches,
                key=lambda catch: (
                    catch.weight is None,
                    catch.weight or 0,
                ),
            )

        return list(catches)

    @staticmethod
    def _group_catches(
        catches: list[FishingCatch],
        group_by: str,
    ) -> list:
        groups = defaultdict(list)

        for fishing_catch in catches:
            if group_by == "Species":
                key = fishing_catch.species

            elif group_by == "Fishing spot":
                key = fishing_catch.trip_spot.fishing_spot.name

            elif group_by == "Month":
                key = fishing_catch.caught_at.month

            elif group_by == "Year":
                key = fishing_catch.caught_at.year

            else:
                key = "Other"

            groups[key].append(fishing_catch)

        if group_by in ("Species", "Fishing spot"):
            ordered_keys = sorted(
                groups,
                key=lambda key: key.casefold(),
            )

        elif group_by == "Month":
            ordered_keys = sorted(groups)

        else:
            ordered_keys = sorted(groups, reverse=True)

        if group_by == "Month":
            return [
                (
                    datetime(2000, month, 1).strftime("%B"),
                    groups[month],
                )
                for month in ordered_keys
            ]

        return [(str(key), groups[key]) for key in ordered_keys]

    def _add_catch_grid(
        self,
        parent_layout: QVBoxLayout,
        catches: list[FishingCatch],
    ) -> None:
        grid = QGridLayout()
        grid.setSpacing(16)

        for index, fishing_catch in enumerate(catches):
            card = CatchCard(
                fishing_catch,
                on_edit=lambda checked=False, catch=fishing_catch: (
                    self._open_edit_dialog(catch)
                ),
                on_delete=lambda checked=False, catch=fishing_catch: (
                    self._delete_catch(catch)
                ),
            )

            row = index // 4
            column = index % 4

            grid.addWidget(card, row, column)

        parent_layout.addLayout(grid)

    def _show_empty_state(self) -> None:
        empty_state = QFrame()
        empty_state.setObjectName("CatchesEmptyState")

        empty_layout = QVBoxLayout(empty_state)
        empty_layout.setContentsMargins(24, 40, 24, 40)

        title = QLabel("No catches yet")
        title.setObjectName("CardTitle")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        description = QLabel(
            "Your fishing catches will appear here. "
            "Log your first catch to start building your collection."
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
                CatchesPage._clear_layout(child_layout)
