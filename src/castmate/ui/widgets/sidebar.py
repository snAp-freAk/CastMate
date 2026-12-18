
from importlib.resources import files

import qtawesome as qta
from PyQt6.QtCore import Qt, QSize, pyqtSignal
from PyQt6.QtGui import QPixmap, QTransform
from PyQt6.QtWidgets import (
    QWidget,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
)


class Sidebar(QFrame):
    navigation_requested = pyqtSignal(str)

    expanded_width = 200
    compact_width = 76

    def __init__(self) -> None:
        super().__init__()

        self.setObjectName("Sidebar")
        self.setFixedWidth(self.expanded_width)

        self.is_compact = False
        self.buttons: dict[str, QPushButton] = {}
        self.button_labels: dict[str, str] = {}

        self._setup_ui()

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 20, 12, 16)
        layout.setSpacing(8)

        # Brand header
        self.logo_container = QWidget()
        self.logo_container.setObjectName("Logo")
        logo_layout = QHBoxLayout(self.logo_container)
        logo_layout.setContentsMargins(4, 0, 4, 0)
        logo_layout.setSpacing(0)

        icon_path = files("castmate.assets.icons").joinpath(
            "logo2.png"
        )

        self.logo_icon = QLabel()
        self.logo_icon.setObjectName("LogoIcon")

        self.original_logo = QPixmap(str(icon_path)).scaled(
            QSize(50, 50),
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )
        
        self.compact_logo = QPixmap(str(icon_path)).scaled(
            QSize(76, 76),
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )

        self.logo_icon.setPixmap(self.original_logo)

        self.logo_cast_label = QLabel("Cast")
        self.logo_cast_label.setObjectName("Cast-Logo")

        self.logo_mate_label = QLabel("Mate")
        self.logo_mate_label.setObjectName("Mate-Logo")

        logo_layout.addWidget(self.logo_icon)
        logo_layout.addWidget(self.logo_cast_label)
        logo_layout.addWidget(self.logo_mate_label)
        logo_layout.addStretch()

        layout.addWidget(self.logo_container)

        self.subtitle = QLabel("YOUR FISHING COMPANION")
        self.subtitle.setObjectName("SidebarSubtitle")
        self.subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.subtitle)

        layout.addSpacing(24)

        # Navigation
        navigation_items = [
            ("home", " Home", "mdi.home-flood"),
            ("catches", " Catches", "fa6s.fish-fins"),
            ("equipment", " Equipment", "mdi6.pliers"),
            ("spots", " Spots", "fa5s.map-marker-alt"),
            ("trips", " Trips", "fa5s.route"),
            ("journal", " Journal", "mdi.book-open-page-variant"),
            ("weather", " Weather", "fa5s.cloud-moon"),
            ("insights", " Insights", "fa5s.chart-bar"),
        ]

        for page_id, label, icon_name in navigation_items:
            button = QPushButton(label)
            button.setObjectName("NavButton")
            button.setCheckable(True)
            button.setMinimumHeight(44)

            icon_color = "#ffffff"
            selected_icon_color = "#000000"

            button.setIcon(qta.icon(icon_name, color=icon_color))
            button.setIconSize(QSize(20, 20))
            button.setToolTip(label)

            button.toggled.connect(
                lambda checked, btn=button, name=icon_name: btn.setIcon(
                    qta.icon(
                        name,
                        color=selected_icon_color if checked else icon_color,
                    )
                )
            )

            button.clicked.connect(
                lambda checked=False, key=page_id:
                    self.navigation_requested.emit(key)
            )

            self.buttons[page_id] = button
            self.button_labels[page_id] = label

            layout.addWidget(button)

        layout.addStretch()

        # Compact mode toggle
        self.toggle_button = QPushButton("Collapse sidebar")
        self.toggle_button.setObjectName("SidebarToggle")
        self.toggle_button.setIcon(
            qta.icon("fa5s.chevron-left", color="#a1a1aa")
        )
        self.toggle_button.setMinimumHeight(40)
        self.toggle_button.clicked.connect(self.toggle_compact_mode)

        layout.addWidget(self.toggle_button)

        self.version = QLabel("CastMate · Development")
        self.version.setObjectName("SidebarVersion")
        self.version.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )
        layout.addWidget(self.version)

    def toggle_compact_mode(self) -> None:
        self.is_compact = not self.is_compact

        self.setFixedWidth(
            self.compact_width
            if self.is_compact
            else self.expanded_width
        )

        self.logo_cast_label.setVisible(not self.is_compact)
        self.logo_mate_label.setVisible(not self.is_compact)
        self.subtitle.setVisible(not self.is_compact)
        self.version.setVisible(not self.is_compact)

        for page_id, button in self.buttons.items():
            button.setText(
                "" if self.is_compact
                else self.button_labels[page_id]
            )

            button.setStyleSheet(
                "text-align: center; padding: 10px;"
                if self.is_compact
                else ""
            )

        if self.is_compact:
            transform = QTransform().rotate(-90)
            self.logo_icon.setPixmap(self.compact_logo.transformed(transform))

            self.toggle_button.setText("")
            self.toggle_button.setIcon(
                qta.icon("fa5s.chevron-right", color="#a1a1aa")
            )
            self.toggle_button.setToolTip("Expand sidebar")
        else:
            self.logo_icon.setPixmap(self.original_logo)

            self.toggle_button.setText("Collapse sidebar")
            self.toggle_button.setIcon(
                qta.icon("fa5s.chevron-left", color="#a1a1aa")
            )
            self.toggle_button.setToolTip("Collapse sidebar")

    def set_active_page(self, page_id: str) -> None:
        for key, button in self.buttons.items():
            button.setChecked(key == page_id)
