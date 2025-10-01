from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLineEdit,
    QTableWidget,
    QTableWidgetItem,
    QLabel,
    QPushButton,
    QHeaderView,
)
from PyQt6.QtGui import QColor, QFont
from PyQt6.QtCore import Qt
from app.core.db import get_conn
from .repository import ItemRepository
from .service import ItemService
from .Sales import SalesView


def Preview_main(sales_view: SalesView) -> QWidget:
    return ItemsView(sales_view)


class ItemsView(QWidget):
    def __init__(self, sales_view: SalesView):
        super().__init__()
        self.conn = get_conn()
        self.service = ItemService(ItemRepository(self.conn))
        self.sales_view = sales_view

        root = QVBoxLayout(self)

        title = QLabel("Items Preview")
        title.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.addWidget(title)

        form = QHBoxLayout()
        self.name = QLineEdit()
        self.name.setPlaceholderText("Search item name")
        self.name.setStyleSheet("""
            QLineEdit {
                border: 1px solid #cccccc;
                border-radius: 6px;
                padding: 6px;
            }
        """)
        self.name.textChanged.connect(self.search_items)

        label = QLabel("Search:")
        label.setFont(QFont("Arial", 10))
        form.addWidget(label)
        form.addWidget(self.name)
        root.addLayout(form)

        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(["ID", "Name", "Price", "Stock", "Buy Item"])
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
                background-color: #34495e;
                color: white;
                font-weight: bold;
                padding: 4px;
                border: none;
            }
        """)
        root.addWidget(self.table)

        self.btn_refresh = QPushButton("Refresh Items")
        self.btn_refresh.setFont(QFont("Arial", 10, QFont.Weight.Bold))
        self.btn_refresh.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: white;
                padding: 6px;
                border-radius: 6px;
            }
            QPushButton:hover {
                background-color: #1e8449;
            }
        """)
        self.btn_refresh.clicked.connect(self.refresh)
        root.addWidget(self.btn_refresh)

        self.load_data()

    def load_data(self):
        rows = self.conn.execute(
            "SELECT id, name, price_cents, stock FROM items ORDER BY id DESC"
        ).fetchall()
        self.populate_table(rows)

    def populate_table(self, rows):
        self.table.setRowCount(len(rows))
        for i, r in enumerate(rows):
            item_id, name, price, stock = r
            self.table.setItem(i, 0, QTableWidgetItem(str(item_id)))
            self.table.setItem(i, 1, QTableWidgetItem(str(name)))
            self.table.setItem(i, 2, QTableWidgetItem(str(price)))
            stock_item = QTableWidgetItem(str(stock))
            if stock == 0:
                stock_item.setBackground(QColor("#e74c3c"))
            else:
                stock_item.setBackground(QColor("#2ecc71"))
            self.table.setItem(i, 3, stock_item)

            btn = QPushButton("Buy")
            btn.setStyleSheet("""
                QPushButton {
                    background-color: #3498db;
                    color: white;
                    border-radius: 0px;
                    padding: 4px;
                }
                QPushButton:hover {
                    background-color: #2980b9;
                }
            """)
            btn.setEnabled(stock > 0)
            btn.clicked.connect(lambda _, iid=item_id, n=name, p=price, s=stock: self.buy_item(iid, n, p, s))
            self.table.setCellWidget(i, 4, btn)

    def search_items(self, text):
        if text.strip() == "":
            self.load_data()
            return
        rows = self.conn.execute(
            "SELECT id, name, price_cents, stock FROM items WHERE name LIKE ? ORDER BY id DESC",
            (f"%{text}%",),
        ).fetchall()
        self.populate_table(rows)

    def buy_item(self, item_id, name, price, stock):
        if stock > 0:
            new_stock = stock - 1
            self.conn.execute("UPDATE items SET stock = ? WHERE id = ?", (new_stock, item_id))
            self.conn.commit()
            self.load_data()
            self.sales_view.add_sale(item_id, name, price)

    def refresh(self):
        self.load_data()
