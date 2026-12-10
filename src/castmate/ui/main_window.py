from PyQt6.QtWidgets import QLabel, QMainWindow


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()

        self.setWindowTitle("CastMate")
        self.resize(1000, 700)

        label = QLabel("Welcome to CastMate!")
        label.setStyleSheet("font-size: 24px; padding: 20px;")

        self.setCentralWidget(label)