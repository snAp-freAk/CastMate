import sys
from importlib.resources import files
from string import Template

from PyQt6.QtGui import QFont, QIcon
from PyQt6.QtWidgets import QApplication

from castmate.styles.palette import COLORS
from castmate.ui.main_window import MainWindow


def load_stylesheet(theme: str = "dark") -> str:
    path = files("castmate.styles.themes").joinpath(f"{theme}.qss")

    stylesheet = path.read_text(encoding="utf-8")

    return Template(stylesheet).substitute(COLORS)


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("CastMate")
    app.setFont(QFont("Consolas"))

    icon_path = files("castmate.assets.icons").joinpath("taskbar_logo.png")
    app_icon = QIcon(str(icon_path))
    app.setWindowIcon(app_icon)

    app.setStyleSheet(load_stylesheet("dark"))

    window = MainWindow()
    window.setWindowIcon(app_icon)
    window.show()

    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
