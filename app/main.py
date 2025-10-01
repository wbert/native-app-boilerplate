# main.py
import sys
from PyQt6.QtWidgets import QApplication
from app.shell.main_window import MainWindow
from app.features.items.view import build_items_view
from app.features.items.Preview import Preview_main
from app.features.items.Sales import SalesView


def main():
    app = QApplication(sys.argv)

    try:
        with open("app/core/styles.qss", "r", encoding="utf-8") as f:
            app.setStyleSheet(f.read())
    except FileNotFoundError:
        pass

    win = MainWindow()

    sales_view = SalesView()

    win.add_feature("Dashboard - admin", build_items_view)
    win.add_feature("Preview - user", lambda: Preview_main(sales_view))
    win.add_feature("Sale - admin",lambda:  sales_view)

    win.resize(900, 560)
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
