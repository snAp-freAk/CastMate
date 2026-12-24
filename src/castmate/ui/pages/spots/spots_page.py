
import json

import qtawesome as qta
from PyQt6.QtCore import Qt, QUrl
from PyQt6.QtGui import QShowEvent
from PyQt6.QtWebEngineCore import QWebEnginePage
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtWidgets import (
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

from castmate.services.body_of_water import BodyOfWaterService
from castmate.services.fishing_spot import FishingSpotService
from castmate.ui.pages.spots.fishing_spot_dialog import FishingSpotDialog


class SpotCard(QFrame):
    def __init__(self, spot_id: int, on_select, parent=None) -> None:
        super().__init__(parent)

        self.spot_id = spot_id
        self.on_select = on_select

        self.setObjectName("SpotCard")
        self.setProperty("selected", False)

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self.on_select(self.spot_id)

        super().mousePressEvent(event)


class SpotMapPage(QWebEnginePage):
    def __init__(self, on_spot_selected, parent=None) -> None:
        super().__init__(parent)
        self.on_spot_selected = on_spot_selected

    def acceptNavigationRequest(
        self,
        url: QUrl,
        navigation_type: QWebEnginePage.NavigationType,
        is_main_frame: bool,
    ) -> bool:
        if url.scheme() == "castmate" and url.host() == "select":
            try:
                spot_id = int(url.path().strip("/"))
            except ValueError:
                return False

            self.on_spot_selected(spot_id)
            return False

        return super().acceptNavigationRequest(
            url,
            navigation_type,
            is_main_frame,
        )


class SpotsPage(QWidget):
    MAX_COLUMNS = 3
    MIN_CARD_WIDTH = 210
    GRID_SPACING = 14

    MAX_CARD_WIDTH = 360
    MAX_CARD_HEIGHT = 170

    ACCENT = "#73a548"
    ACCENT_LIGHT = "#a3be78"
    DARK_7 = "#3f3f46"
    DARK_8 = "#27272a"
    DARK_9 = "#18181b"

    WATER_TYPE_ICONS = {
        "lake": "mdi6.liquid-spot",
        "pond": "fa5s.frog",
        "river": "fa5s.water",
        "stream": "mdi.approximately-equal",
        "canal": "fa5s.bacon",
        "comercial": "fa5s.hand-holding-water",
    }

    def __init__(
        self,
        spot_service: FishingSpotService,
        body_of_water_service: BodyOfWaterService,
        parent=None,
    ) -> None:
        super().__init__(parent)

        self.spot_service = spot_service
        self.body_of_water_service = body_of_water_service

        self.spots = []
        self.spot_cards: dict[int, SpotCard] = {}
        self.selected_spot_id: int | None = None
        self.map_ready = False
        self.empty_state: QFrame | None = None

        self._setup_ui()

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 20, 0, 0)
        layout.setSpacing(16)

        header = QHBoxLayout()
        header.setSpacing(12)

        title = QLabel("Your fishing spots")
        title.setObjectName("sectionTitle")

        self.add_spot_button = QPushButton("+ Add a spot")
        self.add_spot_button.setObjectName("PrimaryButton")
        self.add_spot_button.clicked.connect(self._open_add_spot_dialog)

        header.addWidget(title)
        header.addStretch()
        header.addWidget(self.add_spot_button)

        layout.addLayout(header)

        content = QHBoxLayout()
        content.setContentsMargins(0, 0, 0, 0)
        content.setSpacing(16)

        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setFrameShape(QFrame.Shape.NoFrame)
        self.scroll_area.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )
        self.scroll_area.setVerticalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        self.spots_container = QWidget()
        self.spots_container.setObjectName("SpotsContent")

        self.spots_layout = QGridLayout(self.spots_container)
        self.spots_layout.setContentsMargins(2, 2, 8, 8)
        self.spots_layout.setHorizontalSpacing(self.GRID_SPACING)
        self.spots_layout.setVerticalSpacing(self.GRID_SPACING)

        self.scroll_area.setWidget(self.spots_container)
        self.scroll_area.setMinimumWidth(420)

        content.addWidget(self.scroll_area, stretch=3)

        self.map_panel = QFrame()
        self.map_panel.setObjectName("SpotMapPanel")
        self.map_panel.setMinimumWidth(340)
        self.map_panel.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding,
        )
        self.map_panel.setStyleSheet(
            """
            QFrame#SpotMapPanel {
                background-color: #27272a;
                border: 1px solid #3f3f46;
                border-radius: 12px;
            }
            QLabel {
                background-color: transparent;
            }
            """
        )

        map_layout = QVBoxLayout(self.map_panel)
        map_layout.setContentsMargins(14, 14, 14, 14)
        map_layout.setSpacing(12)

        map_header = QHBoxLayout()

        map_title = QLabel("SPOT MAP")
        map_title.setStyleSheet(
            """
            color: #a1a1aa;
            font-size: 10px;
            font-weight: bold;
            letter-spacing: 1.5px;
            """
        )

        map_icon = QLabel()
        map_icon.setPixmap(
            qta.icon(
                "fa5s.map-marked-alt",
                color="#1786e2",
            ).pixmap(16, 16)
        )
        map_header.addWidget(map_icon)
        map_header.addWidget(map_title)
        map_header.addStretch()

        map_layout.addLayout(map_header)

        self.map_view = QWebEngineView()
        self.map_view.setMinimumHeight(400)
        self.map_view.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding,
        )

        self.map_page = SpotMapPage(
            self._on_map_spot_selected,
            self.map_view,
        )
        self.map_view.setPage(self.map_page)
        self.map_page.loadFinished.connect(self._on_map_loaded)

        map_layout.addWidget(self.map_view, stretch=1)

        map_hint = QLabel("Select a spot to highlight its location on the map.")
        map_hint.setWordWrap(True)
        map_hint.setStyleSheet("color: #a1a1aa; font-size: 11px; border: none;")
        map_layout.addWidget(map_hint)

        content.addWidget(self.map_panel, stretch=2)

        layout.addLayout(content, stretch=1)

    def showEvent(self, event: QShowEvent) -> None:
        super().showEvent(event)
        self._load_spots()

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        self._reflow_spot_grid()

    def _load_spots(self) -> None:
        self._clear_spot_grid()

        self.spots = self.spot_service.get_all()
        self.spot_cards.clear()

        available_ids = {spot.id for spot in self.spots}

        if self.selected_spot_id not in available_ids:
            self.selected_spot_id = None

        if not self.spots:
            self._show_empty_state()
        else:
            for spot in self.spots:
                card = self._create_spot_card(spot)
                self.spot_cards[spot.id] = card

            self._reflow_spot_grid()

        self._load_map()

    def _create_spot_card(self, spot) -> SpotCard:
        card = SpotCard(spot.id, self._select_spot)
        # card.setMinimumWidth(self.MIN_CARD_WIDTH)
        card.setFixedWidth(300)
        card.setFixedHeight(170)
        # card.setMaximumWidth(self.MAX_CARD_WIDTH)
        # card.setMaximumHeight(self.MAX_CARD_HEIGHT)

        layout = QVBoxLayout(card)
        layout.setContentsMargins(14, 13, 14, 12)
        layout.setSpacing(9)

        top_row = QHBoxLayout()
        top_row.setSpacing(10)

        water_type = (spot.water_type or "").lower()
        icon_name = self.WATER_TYPE_ICONS.get(
            water_type,
            "fa5s.water",
        )

        water_icon = QLabel()
        water_icon.setFixedSize(34, 34)
        water_icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        water_icon.setPixmap(
            qta.icon(
                icon_name,
                color="#1786e2",
            ).pixmap(19, 19)
        )
        water_icon.setStyleSheet(
            """
            background-color: #3f3f46;
            border-radius: 8px;
            """
        )

        title_layout = QVBoxLayout()
        title_layout.setSpacing(2)

        body_name = (
            spot.body_of_water.name
            if spot.body_of_water
            else "No body of water selected"
        )

        body_label = QLabel(body_name)
        body_label.setWordWrap(True)
        body_label.setStyleSheet(
            "color: #1786e2; font-size: 12px; font-weight: bold;"
        )

        spot_name = QLabel(spot.name)
        spot_name.setWordWrap(True)
        spot_name.setStyleSheet("color: white; font-size: 15px; font-weight: bold;")

        title_layout.addWidget(spot_name)
        title_layout.addWidget(body_label)

        top_row.addWidget(water_icon, alignment=Qt.AlignmentFlag.AlignTop)
        top_row.addLayout(title_layout, stretch=1)

        layout.addLayout(top_row)

        details = QHBoxLayout()
        details.setSpacing(6)

        type_label = QLabel(
            spot.water_type.capitalize() if spot.water_type else "Water type not set"
        )
        type_label.setStyleSheet(
            """
            color: #a1a1aa;
            font-size: 11px;
            background-color: #3f3f46;
            border-radius: 5px;
            padding: 4px 7px;
            """
        )
        details.addWidget(type_label)
        details.addStretch()

        layout.addLayout(details)

        if spot.latitude is not None and spot.longitude is not None:
            coordinates_row = QHBoxLayout()
            coordinates_row.setSpacing(6)

            pin_icon = QLabel()
            pin_icon.setPixmap(
                qta.icon(
                    "fa5s.map-marker-alt",
                    color=self.ACCENT,
                ).pixmap(13, 13)
            )

            coordinates = QLabel(f"{spot.latitude:.6f}, {spot.longitude:.6f}")
            coordinates.setStyleSheet("color: #a1a1aa; font-size: 11px;")

            coordinates_row.addWidget(pin_icon)
            coordinates_row.addWidget(coordinates)
            coordinates_row.addStretch()

            layout.addLayout(coordinates_row)

        if spot.description:
            description = QLabel(spot.description)
            description.setWordWrap(True)
            description.setMaximumHeight(54)
            description.setStyleSheet("color: #d4d4d8; font-size: 11px;")
            layout.addWidget(description)

        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.HLine)
        separator.setStyleSheet(
            "background-color: #3f3f46; border: none; max-height: 1px;"
        )
        layout.addWidget(separator)

        actions = QHBoxLayout()
        actions.setSpacing(5)

        edit_button = QPushButton("")
        edit_button.setObjectName("SpotActionButton")
        edit_button.setIcon(qta.icon("ri.edit-2-fill", color="#1786e2"))
        edit_button.clicked.connect(
            lambda checked=False, current_spot=spot: (
                self._open_edit_spot_dialog(current_spot)
            )
        )

        delete_button = QPushButton()
        delete_button.setObjectName("SpotDeleteButton")
        delete_button.setIcon(qta.icon("mdi6.map-marker-remove", color="#f87171"))
        delete_button.clicked.connect(
            lambda checked=False, spot_id=spot.id: self._delete_spot(spot_id)
        )

        actions.addWidget(edit_button)
        actions.addWidget(delete_button)
        actions.addStretch()

        layout.addLayout(actions)

        card.setProperty(
            "selected",
            spot.id == self.selected_spot_id,
        )

        return card

    def _clear_spot_grid(self) -> None:
        """
        Remove all existing widgets from the grid.

        Widgets are hidden and detached immediately before being scheduled
        for deletion. This prevents an old empty-state frame from remaining
        visible while the grid is repopulated.
        """
        while self.spots_layout.count():
            item = self.spots_layout.takeAt(0)
            widget = item.widget()

            if widget is None:
                continue

            widget.hide()
            widget.setParent(None)
            widget.deleteLater()

        self.empty_state = None

    def _reflow_spot_grid(self) -> None:
        if not hasattr(self, "scroll_area"):
            return

        # Don't touch the layout while the empty state is displayed.
        if not self.spot_cards:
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

        # Clear existing layout items.
        while self.spots_layout.count():
            item = self.spots_layout.takeAt(0)
            widget = item.widget()

            if widget is not None:
                widget.hide()

        # Reset stretch factors.
        for column in range(self.MAX_COLUMNS + 1):
            self.spots_layout.setColumnStretch(column, 0)

        for row in range(self.spots_layout.rowCount() + 1):
            self.spots_layout.setRowStretch(row, 0)

        # Reinsert cards.
        for index, card in enumerate(self.spot_cards.values()):
            row = index // columns
            column = index % columns

            self.spots_layout.addWidget(
                card,
                row,
                column,
                alignment=Qt.AlignmentFlag.AlignLeft
            )
            card.show()

        # Keep card columns grouped to the left.
        self.spots_layout.setColumnStretch(columns, 1)

        # Push cards toward the top.
        rows = (len(self.spot_cards) + columns - 1) // columns
        self.spots_layout.setRowStretch(rows, 1)

    def _show_empty_state(self) -> None:
        if self.empty_state is not None:
            return

        empty_state = QFrame(self.spots_container)
        empty_state.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding,
        )
        empty_state.setObjectName("SpotsEmptyState")
        empty_state.setStyleSheet(
            """
            QFrame#SpotsEmptyState {
                background-color: #27272a;
                border: 1px solid #3f3f46;
                border-radius: 12px;
            }
            QLabel {
                background-color: transparent;
                border: none;
            }
            """
        )

        self.empty_state = empty_state

        empty_layout = QVBoxLayout(empty_state)
        empty_layout.setContentsMargins(20, 40, 20, 40)
        empty_layout.setSpacing(10)

        icon = QLabel()
        icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon.setPixmap(
            qta.icon(
                "fa5s.map-marked-alt",
                color=self.ACCENT,
            ).pixmap(32, 32)
        )

        title = QLabel("No fishing spots yet")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("color: white; font-size: 17px; font-weight: bold;")

        description = QLabel(
            "Add your first fishing spot to keep track "
            "of your favourite fishing locations."
        )
        description.setWordWrap(True)
        description.setAlignment(Qt.AlignmentFlag.AlignCenter)
        description.setStyleSheet("color: #a1a1aa; font-size: 12px;")

        empty_layout.addStretch()
        empty_layout.addWidget(icon)
        empty_layout.addWidget(title)
        empty_layout.addWidget(description)
        empty_layout.addStretch()

        for column in range(self.MAX_COLUMNS):
            self.spots_layout.setColumnStretch(column, 1)

        self.spots_layout.setRowStretch(0, 1)

        self.spots_layout.addWidget(empty_state, 0, 0, 2, self.MAX_COLUMNS + 1)
        empty_state.show()

    def _remove_empty_state(self) -> None:
        if self.empty_state is None:
            return

        empty_state = self.empty_state
        self.empty_state = None

        self.spots_layout.removeWidget(empty_state)
        empty_state.hide()
        empty_state.setParent(None)
        empty_state.deleteLater()

    def _select_spot(self, spot_id: int) -> None:
        self.selected_spot_id = spot_id

        for current_id, card in self.spot_cards.items():
            card.setProperty(
                "selected",
                current_id == spot_id,
            )
            card.style().unpolish(card)
            card.style().polish(card)
            card.update()

        self._sync_map_selection()

    def _on_map_spot_selected(self, spot_id: int) -> None:
        card = self.spot_cards.get(spot_id)

        if card is None:
            return

        self._select_spot(spot_id)
        self.scroll_area.ensureWidgetVisible(card)

    def _load_map(self) -> None:
        map_spots = [
            {
                "id": spot.id,
                "lat": spot.latitude,
                "lng": spot.longitude,
                "name": spot.name,
                "body": (
                    spot.body_of_water.name
                    if spot.body_of_water
                    else spot.name
                ),
            }
            for spot in self.spots
            if spot.latitude is not None and spot.longitude is not None
        ]

        spots_json = json.dumps(map_spots)

        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <meta name="viewport"
                  content="width=device-width, initial-scale=1.0">

            <link
                rel="stylesheet"
                href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css"
            >

            <style>
                html, body, #map {{
                    width: 100%;
                    height: 100%;
                    margin: 0;
                    padding: 0;
                    background: #27272a;
                }}

                .leaflet-container {{
                    background: #27272a;
                    font-family: Arial, sans-serif;
                }}

                .leaflet-control-attribution {{
                    font-size: 9px !important;
                }}
            </style>
        </head>

        <body>
            <div id="map"></div>

            <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js">
            </script>

            <script>
                const spots = {spots_json};
                const markers = {{}};
                let selectedSpotId = null;

                const map = L.map("map", {{
                        zoomControl: true,
                        scrollWheelZoom: true,
                        wheelDebounceTime: 1,
                        wheelPxPerZoomLevel: 540,
                        debounceMoveend: false
                    }}).setView([20, 0], 2);

                L.tileLayer(
                    "https://{{s}}.tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png",
                    {{
                        maxZoom: 19,
                        attribution: '&copy; OpenStreetMap contributors'
                    }}
                ).addTo(map);

                function updateMarker(marker, selected) {{
                    marker.setStyle({{
                        radius: selected ? 10 : 7,
                        color: selected ? "#ffffff" : "#d1e7a3",
                        weight: selected ? 3 : 2,
                        fillColor: selected ? "#1786e2" : "#8caf59",
                        fillOpacity: 1
                    }});
                }}

                spots.forEach(function(spot) {{
                    const marker = L.circleMarker(
                        [spot.lat, spot.lng],
                        {{
                            radius: 7,
                            color: "#d1e7a3",
                            weight: 2,
                            fillColor: "#8caf59",
                            fillOpacity: 1
                        }}
                    ).addTo(map);

                    marker.bindPopup(
                        "<strong>" +
                        escapeHtml(spot.body) +
                        "</strong><br>" +
                        escapeHtml(spot.name)
                    );

                    marker.on("click", function() {{
                        window.location.href =
                            "castmate://select/" + spot.id;
                    }});

                    markers[spot.id] = marker;
                }});

                function escapeHtml(value) {{
                    return String(value).replace(/[&<>"']/g, function(char) {{
                        return {{
                            "&": "&amp;",
                            "<": "&lt;",
                            ">": "&gt;",
                            '"': "&quot;",
                            "'": "&#039;"
                        }}[char];
                    }});
                }}

                window.selectSpot = function(spotId) {{
                    selectedSpotId = spotId;

                    Object.keys(markers).forEach(function(id) {{
                        updateMarker(
                            markers[id],
                            Number(id) === Number(spotId)
                        );
                    }});

                    if (spotId !== null && markers[spotId]) {{
                        map.panTo(markers[spotId].getLatLng());
                        markers[spotId].openPopup();
                    }}
                }};

                if (spots.length > 0) {{
                    const bounds = L.latLngBounds(
                        spots.map(function(spot) {{
                            return [spot.lat, spot.lng];
                        }})
                    );

                    map.fitBounds(bounds, {{
                        padding: [30, 30],
                        maxZoom: 12
                    }});
                }}
            </script>
        </body>
        </html>
        """

        self.map_ready = False
        self.map_view.setHtml(
            html,
            QUrl("https://unpkg.com/"),
        )

    def _on_map_loaded(self, success: bool) -> None:
        self.map_ready = success

        if success:
            self._sync_map_selection()

    def _sync_map_selection(self) -> None:
        if not self.map_ready:
            return

        selected_id = json.dumps(self.selected_spot_id)

        self.map_page.runJavaScript(f"window.selectSpot({selected_id});")

    def _open_add_spot_dialog(self) -> None:
        dialog = FishingSpotDialog(
            self.spot_service,
            self.body_of_water_service,
            self,
        )

        if dialog.exec():
            self._load_spots()

    def _open_edit_spot_dialog(self, spot) -> None:
        dialog = FishingSpotDialog(
            self.spot_service,
            self.body_of_water_service,
            self,
            spot=spot,
        )

        if dialog.exec():
            self._load_spots()

    def _delete_spot(self, spot_id: int) -> None:
        answer = QMessageBox.question(
            self,
            "Delete fishing spot",
            "Are you sure you want to delete this fishing spot?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )

        if answer != QMessageBox.StandardButton.Yes:
            return

        try:
            self.spot_service.delete(spot_id)
        except ValueError as error:
            QMessageBox.warning(
                self,
                "Could not delete fishing spot",
                str(error),
            )
            return

        if self.selected_spot_id == spot_id:
            self.selected_spot_id = None

        self._load_spots()
