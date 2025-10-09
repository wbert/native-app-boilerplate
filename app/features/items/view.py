from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLineEdit, QSpinBox, QPushButton,
    QTableWidget, QTableWidgetItem, QLabel, QHeaderView, QAbstractItemView, QMessageBox
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QDoubleValidator
from app.core.db import get_conn
from .repository import ItemRepository
from .service import ItemService
from .models import Item


def build_items_view() -> QWidget:
    return ItemsView()


class ItemsView(QWidget):
    def __init__(self):
        super().__init__()
        self.setObjectName("ItemsView")

        # Initialize database and service
        try:
            conn = get_conn()
            # Ensure items table exists with price_pesos
            conn.execute("""
                CREATE TABLE IF NOT EXISTS items (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    price_pesos REAL NOT NULL,  -- CHANGED: price_pesos instead of price_cents
                    stock INTEGER NOT NULL DEFAULT 0
                )
            """)
            conn.commit()

            self.service = ItemService(ItemRepository(conn))
            print("✅ ItemsView initialized")
        except Exception as e:
            print(f"❌ Initialization failed: {e}")
            QMessageBox.critical(self, "Error", f"Failed to initialize: {e}")

        self._editing_id = None
        self._populating_table = False
        self.init_ui()

    def init_ui(self):
        root = QVBoxLayout(self)

        # Title
        title = QLabel("📦 Item Management")
        title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet(
            "color: #1E3A8A; background: #FFD700; padding: 12px; border-radius: 8px; border: 2px solid #1E3A8A;")
        root.addWidget(title)

        # Form
        form = QHBoxLayout()
        self.name = QLineEdit(placeholderText="Item name")
        self.price = QLineEdit(placeholderText="Price (₱)")
        self.price.setValidator(QDoubleValidator(0.0, 999999.99, 2))
        self.stock = QSpinBox()
        self.stock.setRange(0, 10000)
        self.stock.setValue(1)

        self.btn_add = QPushButton("Add Item")
        self.btn_clear = QPushButton("Clear")

        # Style buttons
        self.btn_add.setStyleSheet("background: #16A34A; color: white; padding: 8px; border-radius: 6px;")
        self.btn_clear.setStyleSheet("background: #6B7280; color: white; padding: 8px; border-radius: 6px;")

        # Add widgets to form
        form.addWidget(QLabel("Name:"))
        form.addWidget(self.name)
        form.addWidget(QLabel("Price:"))
        form.addWidget(self.price)
        form.addWidget(QLabel("Stock:"))
        form.addWidget(self.stock)
        form.addWidget(self.btn_add)
        form.addWidget(self.btn_clear)

        root.addLayout(form)

        # Table
        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["ID", "Name", "Price", "Stock"])

        # Column sizes
        self.table.setColumnWidth(0, 50)
        self.table.setColumnWidth(1, 300)
        self.table.setColumnWidth(2, 100)
        self.table.setColumnWidth(3, 80)

        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.table.setAlternatingRowColors(True)
        self.table.setEditTriggers(QTableWidget.EditTrigger.DoubleClicked)
        self.table.cellChanged.connect(self.on_cell_changed)

        root.addWidget(self.table)

        # Action buttons
        actions = QHBoxLayout()
        self.btn_refresh = QPushButton("🔄 Refresh")
        self.btn_delete = QPushButton("🗑️ Delete")
        self.btn_refresh.setStyleSheet("background: #1E90FF; color: white; padding: 8px; border-radius: 6px;")
        self.btn_delete.setStyleSheet("background: #DC2626; color: white; padding: 8px; border-radius: 6px;")

        actions.addWidget(self.btn_refresh)
        actions.addWidget(self.btn_delete)
        root.addLayout(actions)

        # Connect signals
        self.btn_add.clicked.connect(self.on_save)
        self.btn_clear.clicked.connect(self.clear_form)
        self.btn_refresh.clicked.connect(self.refresh)
        self.btn_delete.clicked.connect(self.on_delete)
        self.table.cellDoubleClicked.connect(self.on_cell_double_clicked)

        self.refresh()

    def on_save(self):
        try:
            name = self.name.text().strip()
            price_text = self.price.text().strip()

            # Validate inputs
            if not name:
                msg = QMessageBox(self)
                msg.setWindowTitle("Input Error")
                msg.setText("Please enter an item name!")
                msg.setIcon(QMessageBox.Icon.Warning)
                msg.setStyleSheet("QMessageBox { background-color: white; color: black; }")
                msg.exec()
                self.name.setFocus()
                return

            if not price_text:
                msg = QMessageBox(self)
                msg.setWindowTitle("Input Error")
                msg.setText("Please enter a price!")
                msg.setIcon(QMessageBox.Icon.Warning)
                msg.setStyleSheet("QMessageBox { background-color: white; color: black; }")
                msg.exec()
                self.price.setFocus()
                return

            # Validate price format - USE PESOS DIRECTLY
            try:
                price_pesos = float(price_text)
                if price_pesos <= 0:
                    msg = QMessageBox(self)
                    msg.setWindowTitle("Input Error")
                    msg.setText("Price must be greater than 0!")
                    msg.setIcon(QMessageBox.Icon.Warning)
                    msg.setStyleSheet("QMessageBox { background-color: white; color: black; }")
                    msg.exec()
                    self.price.setFocus()
                    return
                # NO CONVERSION TO CENTS NEEDED - use pesos directly
            except ValueError:
                msg = QMessageBox(self)
                msg.setWindowTitle("Input Error")
                msg.setText("Please enter a valid price!")
                msg.setIcon(QMessageBox.Icon.Warning)
                msg.setStyleSheet("QMessageBox { background-color: white; color: black; }")
                msg.exec()
                self.price.setFocus()
                return

            stock = int(self.stock.value())

            if self._editing_id is None:
                # Create new item - USE PESOS DIRECTLY
                self.service.create(name, price_pesos, stock)  # CHANGED: price_pesos instead of price_cents
                msg = QMessageBox(self)
                msg.setWindowTitle("Success")
                msg.setText(f"Item '{name}' added successfully!")
                msg.setIcon(QMessageBox.Icon.Information)
                msg.setStyleSheet("QMessageBox { background-color: white; color: black; }")
                msg.exec()
            else:
                # Update existing item - USE PESOS DIRECTLY
                it = Item(
                    id=self._editing_id,
                    name=name,
                    price_pesos=price_pesos,  # CHANGED: price_pesos instead of price_cents
                    stock=stock,
                )
                self.service.update(it)
                msg = QMessageBox(self)
                msg.setWindowTitle("Success")
                msg.setText(f"Item '{name}' updated successfully!")
                msg.setIcon(QMessageBox.Icon.Information)
                msg.setStyleSheet("QMessageBox { background-color: white; color: black; }")
                msg.exec()

            self.clear_form()
            self.refresh()

        except Exception as e:
            msg = QMessageBox(self)
            msg.setWindowTitle("Error")
            msg.setText(f"Failed to save item: {str(e)}")
            msg.setIcon(QMessageBox.Icon.Critical)
            msg.setStyleSheet("QMessageBox { background-color: white; color: black; }")
            msg.exec()

    def on_delete(self):
        row = self.table.currentRow()
        if row < 0:
            msg = QMessageBox(self)
            msg.setWindowTitle("Error")
            msg.setText("Select an item to delete!")
            msg.setIcon(QMessageBox.Icon.Warning)
            msg.setStyleSheet("QMessageBox { background-color: white; color: black; }")
            msg.exec()
            return

        item_id = int(self.table.item(row, 0).text())
        item_name = self.table.item(row, 1).text()

        # Confirmation dialog
        confirm_msg = QMessageBox(self)
        confirm_msg.setWindowTitle("Confirm")
        confirm_msg.setText(f"Delete '{item_name}'?")
        confirm_msg.setIcon(QMessageBox.Icon.Question)
        confirm_msg.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        confirm_msg.setStyleSheet("QMessageBox { background-color: white; color: black; }")

        if confirm_msg.exec() == QMessageBox.StandardButton.Yes:
            self.service.delete(item_id)
            if self._editing_id == item_id:
                self.clear_form()
            self.refresh()

    def on_cell_double_clicked(self, row, col):
        self._editing_id = int(self.table.item(row, 0).text())
        self.name.setText(self.table.item(row, 1).text())
        price_text = self.table.item(row, 2).text().replace("₱", "").strip()
        self.price.setText(price_text)
        self.stock.setValue(int(self.table.item(row, 3).text()))
        self.btn_add.setText("💾 Save")

    def on_cell_changed(self, row, col):
        if self._populating_table:
            return

        try:
            item_id = int(self.table.item(row, 0).text())
            current_item = self.service.get(item_id)
            if not current_item:
                return

            new_value = self.table.item(row, col).text().strip()

            if col == 1:  # Name
                current_item.name = new_value
            elif col == 2:  # Price
                # USE PESOS DIRECTLY - no conversion needed
                price_pesos = float(new_value.replace("₱", ""))
                current_item.price_pesos = price_pesos  # CHANGED: price_pesos instead of price_cents
            elif col == 3:  # Stock
                current_item.stock = int(new_value)

            self.service.update(current_item)

        except Exception:
            self.refresh()

    def clear_form(self):
        self._editing_id = None
        self.name.clear()
        self.price.clear()
        self.stock.setValue(1)
        self.btn_add.setText("Add Item")
        self.name.setFocus()

    def refresh(self):
        try:
            self._populating_table = True
            items = self.service.list()
            self.table.setRowCount(len(items))

            for r, item in enumerate(items):
                self.table.setItem(r, 0, QTableWidgetItem(str(item.id)))
                self.table.setItem(r, 1, QTableWidgetItem(item.name))
                self.table.setItem(r, 2, QTableWidgetItem(item.price_display))
                self.table.setItem(r, 3, QTableWidgetItem(str(item.stock)))

            self._populating_table = False
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Refresh failed: {str(e)}")