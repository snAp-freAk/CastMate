from PyQt6.QtWidgets import (
    QFrame,
    QLabel,
    QVBoxLayout,
    QWidget,
)


class HomePage(QWidget):
    def __init__(self) -> None:
        super().__init__()

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 12, 0, 0)
        layout.setSpacing(20)

        welcome_card = QFrame()
        welcome_card.setObjectName("WelcomeCard")

        card_layout = QVBoxLayout(welcome_card)
        card_layout.setContentsMargins(24, 24, 24, 24)
        card_layout.setSpacing(10)

        heading = QLabel("Welcome to CastMate")
        heading.setObjectName("CardTitle")

        description = QLabel(
            "Your personal fishing companion. "
            "Track your fishing spots, trips, catches "
            "and equipment in one place."
        )
        description.setObjectName("CardDescription")
        description.setWordWrap(True)

        card_layout.addWidget(heading)
        card_layout.addWidget(description)

        layout.addWidget(welcome_card)
        layout.addStretch()
