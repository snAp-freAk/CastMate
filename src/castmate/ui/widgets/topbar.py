from PyQt6.QtWidgets import QFrame, QLabel, QVBoxLayout


class Topbar(QFrame):
    def __init__(self) -> None:
        super().__init__()

        self.setObjectName("Topbar")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 20)
        layout.setSpacing(4)

        self.description_label = QLabel()
        self.description_label.setObjectName("PageDescription")

        self.title_label = QLabel()
        self.title_label.setObjectName("PageTitle")

        self.subtitle_label = QLabel()
        self.subtitle_label.setObjectName("PageSubtitle")

        layout.addWidget(self.description_label)
        layout.addWidget(self.title_label)
        layout.addWidget(self.subtitle_label)

    def set_page(self, description: str, title: str, subtitle: str) -> None:
        self.description_label.setText(description)
        self.title_label.setText(title)
        self.subtitle_label.setText(subtitle)
