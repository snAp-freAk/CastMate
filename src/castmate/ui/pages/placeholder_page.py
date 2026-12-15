from PyQt6.QtWidgets import QLabel, QVBoxLayout, QWidget


class PlaceholderPage(QWidget):
    def __init__(
        self,
        title: str,
        description: str,
    ) -> None:
        super().__init__()

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 12, 0, 0)
        layout.setSpacing(12)

        heading = QLabel(title)
        heading.setObjectName("CardTitle")

        message = QLabel(description)
        message.setObjectName("CardDescription")
        message.setWordWrap(True)

        layout.addWidget(heading)
        layout.addWidget(message)
        layout.addStretch()
