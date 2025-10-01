from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QTableWidget,
    QTableWidgetItem,
    QPushButton,
    QLabel,
    QHeaderView,
)
from PyQt6.QtGui import QFont, QColor
from PyQt6.QtCore import Qt


class SalesView(QWidget):
    def __init__(self):
        super().__init__()
        self.setObjectName("SalesView")

        root = QVBoxLayout(self)

        title = QLabel("Sales")
        title.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.addWidget(title)

        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["ID", "Name", "Price", "Qty"])
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setAlternatingRowColors(True)
        self.table.setStyleSheet("""
            QTableWidget {
                background-color: #ffffff;
                alternate-background-color: #f9f9f9;
                gridline-color: #dddddd;
                border: 1px solid #cccccc;
            }
            QHeaderView::section {
                background-color: #2c3e50;
                color: white;
                font-weight: bold;
                padding: 4px;
                border: none;
            }
        """)
        root.addWidget(self.table)

        self.total_label = QLabel("Total: 0")
        self.total_label.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        self.total_label.setAlignment(Qt.AlignmentFlag.AlignRight)
        self.total_label.setStyleSheet("color: #e74c3c; padding: 6px;")
        root.addWidget(self.total_label)

        self.btn_refresh = QPushButton("Clear Sales")
        self.btn_refresh.setFont(QFont("Arial", 10, QFont.Weight.Bold))
        self.btn_refresh.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                padding: 6px;
                border-radius: 6px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        self.btn_refresh.clicked.connect(self.refresh)
        root.addWidget(self.btn_refresh)

    def add_sale(self, item_id, name, price):
        existing_row = None
        for row in range(self.table.rowCount()):
            if self.table.item(row, 0).text() == str(item_id):
                existing_row = row
                break

        if existing_row is not None:
            qty_item = self.table.item(existing_row, 3)
            qty = int(qty_item.text()) + 1
            qty_item.setText(str(qty))
        else:
            rows = self.table.rowCount()
            self.table.insertRow(rows)
            self.table.setItem(rows, 0, QTableWidgetItem(str(item_id)))
            self.table.setItem(rows, 1, QTableWidgetItem(str(name)))
            self.table.setItem(rows, 2, QTableWidgetItem(str(price)))
            self.table.setItem(rows, 3, QTableWidgetItem("1"))

        self.update_total()

    def update_total(self):
        total = 0
        for row in range(self.table.rowCount()):
            price = float(self.table.item(row, 2).text())
            qty = float(self.table.item(row, 3).text())
            total += price * qty
        self.total_label.setText(f"Total: {total}")

    def refresh(self):
        self.table.clearContents()
        self.table.setRowCount(0)
        self.total_label.setText("Total: 0")
