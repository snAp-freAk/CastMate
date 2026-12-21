
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QDialog,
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
import qtawesome as qta

from castmate.services.body_of_water import BodyOfWaterService
from castmate.services.fishing_spot import FishingSpotService
from castmate.services.fishing_trip import FishingTripService
from castmate.ui.pages.trips.start_trip_dialog import StartTripDialog


class TripsPage(QWidget):
    MAX_COLUMNS = 4
    MIN_CARD_WIDTH = 210
    GRID_SPACING = 14
    SPOT_ICON_COLOR = "#73a548"

    def __init__(
        self,
        trip_service: FishingTripService,
        spot_service: FishingSpotService,
        body_of_water_service: BodyOfWaterService,
    ) -> None:
        super().__init__()

        self.trip_service = trip_service
        self.spot_service = spot_service
        self.body_of_water_service = body_of_water_service
        self.trips = []
        self.trip_grids = []

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 12, 0, 0)
        layout.setSpacing(20)

        toolbar = QHBoxLayout()
        toolbar.setSpacing(16)
        toolbar.addStretch()

        self.log_trip_button = QPushButton("+ Log a trip")
        self.log_trip_button.setObjectName("PrimaryButton")
        self.log_trip_button.clicked.connect(self.log_trip)

        toolbar.addWidget(self.log_trip_button)
        layout.addLayout(toolbar)

        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setFrameShape(QFrame.Shape.NoFrame)

        self.scroll_area.setVerticalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )
        self.scroll_area.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        self.content_widget = QWidget()
        self.content_widget.setObjectName("TripsContent")

        self.content_layout = QVBoxLayout(self.content_widget)
        self.content_layout.setContentsMargins(0, 4, 8, 12)
        self.content_layout.setSpacing(24)

        self.scroll_area.setWidget(self.content_widget)
        layout.addWidget(self.scroll_area)

        self.refresh_trips()

    def log_trip(self) -> None:
        dialog = StartTripDialog(
            self.spot_service,
            self.body_of_water_service,
            self,
        )

        if dialog.exec() != QDialog.DialogCode.Accepted:
            return

        try:
            trip = self.trip_service.create(
                fishing_date=dialog.fishing_date,
                start_time=dialog.start_time,
                end_time=dialog.end_time,
                name=dialog.trip_name,
            )

            self.trip_service.add_spot(
                trip_id=trip.id,
                spot_id=dialog.selected_spot_id,
            )

        except (ValueError, RuntimeError) as error:
            QMessageBox.critical(
                self,
                "Could not log trip",
                str(error),
            )
            return

        self.refresh_trips()

    def refresh_trips(self) -> None:
        self._clear_layout(self.content_layout)
        self.trip_grids.clear()

        self.trips = self.trip_service.get_all()

        if not self.trips:
            self._show_empty_state()
            return

        groups = {}

        for trip in self.trips:
            body_of_water = self._get_trip_body_of_water(trip)

            if body_of_water is None:
                group_key = None
                group_name = "Unassigned"
            else:
                group_key = body_of_water.id
                group_name = body_of_water.name

            if group_key not in groups:
                groups[group_key] = {
                    "name": group_name,
                    "trips": [],
                }

            groups[group_key]["trips"].append(trip)

        sorted_groups = sorted(
            groups.items(),
            key=lambda item: (
                item[1]["name"].casefold()
                if item[0] is not None
                else "\uffff"
            ),
        )

        for _, group in sorted_groups:
            self._create_body_of_water_section(
                group["name"],
                group["trips"],
            )

        self.content_layout.addStretch()
        self._reflow_trip_grids()

    @staticmethod
    def _get_trip_body_of_water(trip):
        for link in trip.spot_links:
            spot = link.fishing_spot

            if spot is not None and spot.body_of_water is not None:
                return spot.body_of_water

        return None

    def _create_body_of_water_section(
        self,
        body_of_water_name: str,
        trips: list,
    ) -> None:
        section = QWidget()
        section.setObjectName("TripSection")

        section_layout = QVBoxLayout(section)
        section_layout.setContentsMargins(0, 0, 0, 0)
        section_layout.setSpacing(12)

        heading = QLabel(body_of_water_name)
        heading.setObjectName("TripGroupTitle")
        section_layout.addWidget(heading)

        grid = QGridLayout()
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setHorizontalSpacing(self.GRID_SPACING)
        grid.setVerticalSpacing(self.GRID_SPACING)

        sorted_trips = sorted(
            trips,
            key=lambda trip: trip.fishing_date,
            reverse=True,
        )

        cards = []

        for trip in sorted_trips:
            card = self._create_trip_card(trip)
            cards.append(card)

        self.trip_grids.append((grid, cards))

        section_layout.addLayout(grid)
        self.content_layout.addWidget(section)

    def _create_trip_card(self, trip) -> QFrame:
        card = QFrame()
        card.setObjectName("TripCard")
        card.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Preferred,
        )

        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(18, 16, 18, 16)
        card_layout.setSpacing(12)

        date_label = QLabel(
            trip.fishing_date.strftime("%d %b %Y").upper()
        )
        date_label.setObjectName("TripDate")
        card_layout.addWidget(date_label)

        title = QLabel(trip.name or "Fishing trip")
        title.setObjectName("TripTitle")
        title.setWordWrap(True)
        card_layout.addWidget(title)

        separator = QFrame()
        separator.setObjectName("TripSeparator")
        separator.setFrameShape(QFrame.Shape.HLine)
        separator.setFixedHeight(1)
        card_layout.addWidget(separator)

        if trip.start_time is not None or trip.end_time is not None:
            start = (
                trip.start_time.strftime("%H:%M")
                if trip.start_time is not None
                else "—"
            )
            end = (
                trip.end_time.strftime("%H:%M")
                if trip.end_time is not None
                else "—"
            )

            card_layout.addWidget(
                self._create_detail(
                    "TIME",
                    f"{start} – {end}",
                    "TripTime",
                )
            )

        spot_names = [
            link.fishing_spot.name
            for link in trip.spot_links
            if link.fishing_spot is not None
        ]

        spot_text = (
            ", ".join(spot_names)
            if spot_names
            else "No spots assigned"
        )

        spot_detail = self._create_detail(
            "FISHING SPOTS",
            spot_text,
            "TripSpots",
        )

        spot_value_layout = spot_detail.findChild(
            QVBoxLayout
        )

        if spot_names and spot_value_layout is not None:
            value_label = spot_value_layout.itemAt(1).widget()
            spot_value_layout.removeWidget(value_label)

            spot_row = QHBoxLayout()
            spot_row.setContentsMargins(0, 0, 0, 0)
            spot_row.setSpacing(7)

            pin_icon = QLabel()
            pin_icon.setPixmap(
                qta.icon(
                    "fa5s.map-marker-alt",
                    color=self.SPOT_ICON_COLOR,
                ).pixmap(14, 14)
            )
            pin_icon.setFixedSize(14, 14)
            pin_icon.setAlignment(Qt.AlignmentFlag.AlignTop)
            pin_icon.setStyleSheet("background: transparent; border: none;")

            spot_row.addWidget(pin_icon)
            spot_row.addWidget(value_label, stretch=1)

            spot_value_layout.addLayout(spot_row)

        card_layout.addWidget(spot_detail)

        if trip.notes:
            notes_container = QFrame()
            notes_container.setObjectName("TripNotesContainer")

            notes_layout = QVBoxLayout(notes_container)
            notes_layout.setContentsMargins(12, 10, 12, 10)
            notes_layout.setSpacing(5)

            notes_heading = QLabel("NOTES")
            notes_heading.setObjectName("TripNotesHeading")

            notes_label = QLabel(trip.notes)
            notes_label.setObjectName("TripNotes")
            notes_label.setWordWrap(True)

            notes_layout.addWidget(notes_heading)
            notes_layout.addWidget(notes_label)

            card_layout.addWidget(notes_container)

        return card

    @staticmethod
    def _create_detail(
        heading: str,
        value: str,
        value_object_name: str,
    ) -> QWidget:
        container = QWidget()
        container.setObjectName("TripDetail")

        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(5)

        heading_label = QLabel(heading)
        heading_label.setObjectName("TripDetailHeading")

        value_label = QLabel(value)
        value_label.setObjectName(value_object_name)
        value_label.setWordWrap(True)
        value_label.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )

        layout.addWidget(heading_label)
        layout.addWidget(value_label)

        return container

    def _reflow_trip_grids(self) -> None:
        if not hasattr(self, "scroll_area"):
            return

        available_width = self.scroll_area.viewport().width()

        columns = max(
            1,
            min(
                self.MAX_COLUMNS,
                (available_width + self.GRID_SPACING)
                // (self.MIN_CARD_WIDTH + self.GRID_SPACING),
            ),
        )

        for grid, cards in self.trip_grids:
            while grid.count():
                grid.takeAt(0)

            for index, card in enumerate(cards):
                row = index // columns
                column = index % columns
                grid.addWidget(card, row, column)

            for column in range(self.MAX_COLUMNS):
                grid.setColumnStretch(
                    column,
                    1 if column < columns else 0,
                )

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        self._reflow_trip_grids()

    def _show_empty_state(self) -> None:
        empty_state = QFrame()
        empty_state.setObjectName("TripsEmptyState")

        empty_layout = QVBoxLayout(empty_state)
        empty_layout.setContentsMargins(24, 48, 24, 48)
        empty_layout.setSpacing(10)

        title = QLabel("No fishing trips yet")
        title.setObjectName("CardTitle")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        description = QLabel(
            "Log your fishing trips to keep track "
            "of your sessions, visited spots and catches."
        )
        description.setObjectName("CardDescription")
        description.setWordWrap(True)
        description.setAlignment(Qt.AlignmentFlag.AlignCenter)

        empty_layout.addWidget(title)
        empty_layout.addWidget(description)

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
