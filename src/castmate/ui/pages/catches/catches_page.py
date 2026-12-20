from collections import defaultdict
from datetime import datetime
from pathlib import Path

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import (
    QComboBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from castmate.services.fishing_catch import FishingCatchService


class CatchCard(QFrame):
    def __init__(self, fishing_catch) -> None:
        super().__init__()

        self.setObjectName("CatchCard")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Fixed,
        )

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 14)
        layout.setSpacing(8)

        # Photo
        photo = QLabel()
        photo.setObjectName("CatchPhoto")
        photo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        photo.setFixedHeight(150)

        photo_path = fishing_catch.photo_path

        if photo_path and Path(photo_path).is_file():
            pixmap = QPixmap(photo_path)
            photo.setPixmap(
                pixmap.scaled(
                    300,
                    150,
                    Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                    Qt.TransformationMode.SmoothTransformation,
                )
            )
        else:
            photo.setText("No photo")
            photo.setObjectName("CatchPhotoPlaceholder")

        layout.addWidget(photo)

        # Species
        species = QLabel(fishing_catch.species)
        species.setObjectName("CatchSpecies")
        species.setWordWrap(True)
        layout.addWidget(species)

        # Measurements
        measurements = QHBoxLayout()
        measurements.setSpacing(12)

        length = (
            f"{fishing_catch.length:g} cm" if fishing_catch.length is not None else "—"
        )
        weight = (
            f"{fishing_catch.weight:g} kg" if fishing_catch.weight is not None else "—"
        )

        length_label = QLabel(f"Length  {length}")
        weight_label = QLabel(f"Weight  {weight}")

        length_label.setObjectName("CatchMeasurement")
        weight_label.setObjectName("CatchMeasurement")

        measurements.addWidget(length_label)
        measurements.addWidget(weight_label)

        layout.addLayout(measurements)

        # Fishing spot
        spot_name = fishing_catch.trip_spot.fishing_spot.name

        spot = QLabel(spot_name)
        spot.setObjectName("CatchSpot")
        spot.setWordWrap(True)
        layout.addWidget(spot)

        # Date
        caught_at = fishing_catch.caught_at

        date_label = QLabel(caught_at.strftime("%d %b %Y · %H:%M"))
        date_label.setObjectName("CatchDate")
        layout.addWidget(date_label)


class CatchesPage(QWidget):
    def __init__(self, catch_service: FishingCatchService) -> None:
        super().__init__()

        self.catch_service = catch_service
        self.catches = []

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
        self.log_catch_button.setCursor(Qt.CursorShape.PointingHandCursor)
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
    def _sort_catches(catches, sort_by: str) -> list:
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
    def _group_catches(catches, group_by: str) -> list:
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

    @staticmethod
    def _add_catch_grid(parent_layout, catches) -> None:
        grid = QGridLayout()
        grid.setSpacing(16)

        for index, fishing_catch in enumerate(catches):
            card = CatchCard(fishing_catch)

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
