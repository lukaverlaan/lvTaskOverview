import sys
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt

from storage import Storage
import ui.theme as theme
from ui.main_window import MainWindow
from assets.icon import make_icon


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("lvTaskOverview")

    # Theme is loaded from storage inside MainWindow, but we need the stylesheet
    # applied before any widgets paint. Load the preference early.
    storage = Storage()
    dark = storage.get_setting("dark_mode", True)
    theme.set_dark(dark)
    app.setStyleSheet(theme.stylesheet())

    icon = make_icon(512)
    app.setWindowIcon(icon)

    window = MainWindow(storage)
    window.setWindowIcon(icon)
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
