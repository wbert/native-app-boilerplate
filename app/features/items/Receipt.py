from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
                             QTextEdit, QMessageBox, QTableWidget, QTableWidgetItem,
                             QHeaderView, QDialog, QSizePolicy)
from PyQt6.QtGui import QFont, QColor
from PyQt6.QtCore import Qt
from datetime import datetime
from app.core.db_manager import db_manager


class Receipt:
    def __init__(self):
        self.items = []
        self.created_at = datetime.now()
        self.receipt_number = f"RCP-{self.created_at.strftime('%Y%m%d-%H%M%S')}"
        self._ensure_tables()

    def _ensure_tables(self):
        db_manager.execute_query("""
            CREATE TABLE IF NOT EXISTS receipt_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                receipt_number TEXT UNIQUE,
                receipt_data TEXT,
                total_amount REAL,
                item_count INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Ensure receipt_id column exists in sales table
        try:
            columns = db_manager.fetch_all("PRAGMA table_info(sales)")
            column_names = [col['name'] for col in columns]

            if 'receipt_id' not in column_names:
                print("🔄 Adding receipt_id column to sales table...")
                db_manager.execute_query("ALTER TABLE sales ADD COLUMN receipt_id TEXT")
                print("✅ Added receipt_id column to sales table")
        except Exception as e:
            print(f"Note: Could not add receipt_id column: {e}")

    def add_item(self, name, price, quantity=1):
        for item in self.items:
            if item["name"] == name and item["price"] == price:
                item["quantity"] += quantity
                item["total"] = item["price"] * item["quantity"]
                return
        self.items.append({"name": name, "price": price, "quantity": quantity, "total": price * quantity})

    def clear(self):
        self.items.clear()
        self.created_at = datetime.now()
        self.receipt_number = f"RCP-{self.created_at.strftime('%Y%m%d-%H%M%S')}"

    @property
    def subtotal(self):
        return sum(item["price"] * item["quantity"] for item in self.items)

    @property
    def tax(self):
        return self.subtotal * 0.12

    @property
    def total(self):
        return self.subtotal + self.tax

    @property
    def item_count(self):
        return sum(item["quantity"] for item in self.items)

    def generate_receipt_text(self):
        try:
            if not self.items:
                return "No items in receipt"

            lines = [
                "=" * 40,
                "        🍕 FOOD SERVICE STORE",
                "=" * 40,
                f"Receipt #: {self.receipt_number}",
                f"Date: {self.created_at.strftime('%Y-%m-%d %H:%M:%S')}",
                "-" * 40,
                f"{'Item':<20} {'Qty':>3} {'Price':>9} {'Total':>9}"
            ]

            # Add items
            for item in self.items:
                name = item["name"][:18] + "..." if len(item["name"]) > 18 else item["name"]
                lines.append(f"{name:<20} {item['quantity']:>3}   ₱{item['price']:>6.2f}  ₱{item['total']:>6.2f}")

            # Add totals
            lines.extend([
                "-" * 40,
                f"{'Subtotal:':<20} ₱{self.subtotal:>9.2f}",
                f"{'Tax (12%):':<20} ₱{self.tax:>9.2f}",
                f"{'TOTAL:':<20} ₱{self.total:>9.2f}",
                "=" * 40,
                "     THANK YOU FOR YOUR PURCHASE!",
                "=" * 40
            ])

            return "\n".join(lines)

        except Exception as e:
            return f"Error generating receipt: {str(e)}"

    def save_to_database(self):
        if not self.items:
            return False, "No items to save"
        try:
            receipt_text = self.generate_receipt_text()
            db_manager.execute_query(
                """INSERT INTO receipt_history (receipt_number, receipt_data, total_amount, item_count) 
                   VALUES (?, ?, ?, ?)""",
                (self.receipt_number, receipt_text, self.total, self.item_count)
            )
            return True, "Receipt saved to database"
        except Exception as e:
            return False, f"Database error: {str(e)}"

    def update_stock_after_purchase(self):
        """Update stock in database after purchase"""
        try:
            print(f"🔄 Updating stock for {len(self.items)} items...")

            for item in self.items:
                item_name = item["name"]
                quantity_sold = item["quantity"]

                # Get current stock for this item
                current_item = db_manager.fetch_one(
                    "SELECT id, stock FROM items WHERE name = ?", (item_name,)
                )

                if current_item:
                    item_id = current_item['id']
                    current_stock = current_item['stock']
                    new_stock = current_stock - quantity_sold

                    # Ensure stock doesn't go below 0
                    if new_stock < 0:
                        new_stock = 0

                    # Update stock in database
                    db_manager.execute_query(
                        "UPDATE items SET stock = ? WHERE id = ?",
                        (new_stock, item_id)
                    )

                    print(f"✅ Updated stock for {item_name}: {current_stock} -> {new_stock} (sold: {quantity_sold})")
                else:
                    print(f"❌ Item {item_name} not found in database")

            print("✅ Stock update complete")
            return True

        except Exception as e:
            print(f"❌ Error updating stock: {e}")
            return False


class ReceiptHistoryDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("📜 Receipt History")
        self.setFixedSize(900, 500)
        self.setStyleSheet("background: white;")
        self.init_ui()
        self.load_history()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(10)
        layout.setContentsMargins(15, 15, 15, 15)

        # Title
        title = QLabel("📜 Receipt History")
        title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet(
            "color: #1E3A8A; background: #FFD700; padding: 12px; border-radius: 8px; border: 2px solid #1E3A8A;")
        layout.addWidget(title)

        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["Receipt #", "Date", "Items", "Total", "Actions"])

        # Column setup
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Interactive)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.Fixed)

        # Set column widths
        self.table.setColumnWidth(0, 250)
        self.table.setColumnWidth(1, 180)
        self.table.setColumnWidth(2, 80)
        self.table.setColumnWidth(3, 120)
        self.table.setColumnWidth(4, 150)

        # Table styling
        table_style = """
            QTableWidget {
                background: white; border: 2px solid #1E90FF; border-radius: 8px;
                font-size: 11px; gridline-color: #e0e0e0; color: black;
                alternate-background-color: #f8f9fa;
            }
            QTableWidget::item { 
                padding: 6px; border-bottom: 1px solid #f0f0f0;
            }
            QTableWidget::item:alternate { background: #f8f9fa; }
            QTableWidget::item:selected { background: #1E90FF; color: white; }
            QHeaderView::section {
                background: #1E90FF; color: white; padding: 10px; border: none;
                font-weight: bold; font-size: 11px; border-right: 1px solid #1C7CD5;
            }
        """
        self.table.setStyleSheet(table_style)

        self.table.verticalHeader().setVisible(False)
        self.table.verticalHeader().setDefaultSectionSize(40)
        self.table.setAlternatingRowColors(True)

        # Set table to expand
        self.table.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        layout.addWidget(self.table)

        # Buttons
        buttons_layout = QHBoxLayout()
        self.btn_refresh = QPushButton("🔄 Refresh")
        self.btn_close = QPushButton("❌ Close")

        button_style = """
            QPushButton { 
                background: #FFD700; color: #1E3A8A; font-weight: bold;
                border: 2px solid #1E3A8A; border-radius: 6px; padding: 8px; font-size: 12px;
            }
            QPushButton:hover { background: #FFEC8B; }
            QPushButton:pressed { background: #FBBF24; }
        """

        for btn in [self.btn_refresh, self.btn_close]:
            btn.setFixedHeight(35)
            btn.setStyleSheet(button_style)
            btn.clicked.connect(self.load_history if btn == self.btn_refresh else self.close)

        buttons_layout.addWidget(self.btn_refresh)
        buttons_layout.addWidget(self.btn_close)
        layout.addLayout(buttons_layout)
        self.setLayout(layout)

    def load_history(self):
        try:
            receipts = db_manager.fetch_all("""
                SELECT id, receipt_number, receipt_data, total_amount, item_count, created_at 
                FROM receipt_history ORDER BY created_at DESC
            """)
            self.table.setRowCount(len(receipts))

            for row, receipt in enumerate(receipts):
                # Receipt data
                receipt_data = [
                    receipt['receipt_number'],
                    receipt['created_at'],
                    str(receipt['item_count']),
                    f"₱{receipt['total_amount']:.2f}"
                ]

                for col, text in enumerate(receipt_data):
                    item = QTableWidgetItem(text)
                    item.setForeground(QColor('black'))
                    item.setFont(QFont("Arial", 10))
                    item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                    self.table.setItem(row, col, item)

                # Action buttons
                self.add_action_buttons(row, receipt)

        except Exception as e:
            msg = QMessageBox(self)
            msg.setWindowTitle("Error")
            msg.setText(f"Failed to load history: {str(e)}")
            msg.setIcon(QMessageBox.Icon.Critical)
            msg.setStyleSheet("QMessageBox { background-color: white; color: black; }")
            msg.exec()

    def add_action_buttons(self, row, receipt):
        actions_widget = QWidget()
        actions_layout = QHBoxLayout(actions_widget)
        actions_layout.setContentsMargins(5, 3, 5, 3)
        actions_layout.setSpacing(8)
        actions_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Button styles
        view_style = "background: #10B981; color: white; border-radius: 4px; font-size: 9px; font-weight: bold; border: none; padding: 4px 6px;"
        delete_style = "background: #EF4444; color: white; border-radius: 4px; font-size: 9px; font-weight: bold; border: none; padding: 4px 6px;"
        hover_effects = "QPushButton:hover { background: %s; } QPushButton:pressed { background: %s; }"

        # View button
        btn_view = QPushButton("View")
        btn_view.setFixedSize(55, 25)
        btn_view.setStyleSheet(view_style + hover_effects % ("#059669", "#047857"))
        btn_view.clicked.connect(lambda: self.view_receipt(receipt['receipt_data']))

        # Delete button
        btn_delete = QPushButton("Delete")
        btn_delete.setFixedSize(55, 25)
        btn_delete.setStyleSheet(delete_style + hover_effects % ("#DC2626", "#B91C1C"))
        btn_delete.clicked.connect(lambda: self.delete_receipt(receipt['id'], receipt['receipt_number']))

        actions_layout.addWidget(btn_view)
        actions_layout.addWidget(btn_delete)

        # Set the widget in the table
        self.table.setCellWidget(row, 4, actions_widget)

    def view_receipt(self, receipt_data):
        dialog = QDialog(self)
        dialog.setWindowTitle("🧾 Receipt Details")
        dialog.setFixedSize(380, 500)

        layout = QVBoxLayout()
        content = QTextEdit()

        # Clean up the receipt formatting properly
        lines = receipt_data.split('\n')
        cleaned_lines = []

        for line in lines:
            line = line.strip()
            # Skip empty lines and remove extra dashes
            if not line:
                continue
            # Remove duplicate separator lines
            if line.startswith('---') and cleaned_lines and cleaned_lines[-1].startswith('---'):
                continue
            cleaned_lines.append(line)

        # Join with single newlines
        cleaned_receipt = '\n'.join(cleaned_lines)
        content.setText(cleaned_receipt)

        content.setReadOnly(True)
        content.setStyleSheet("""
            font-family: 'Courier New', monospace; 
            font-size: 12px;
            background: white; 
            color: black; 
            border: 2px solid #1E90FF; 
            border-radius: 6px; 
            padding: 12px;
            line-height: 1.4;
        """)
        layout.addWidget(content)

        btn_close = QPushButton("Close")
        btn_close.setFixedHeight(35)
        btn_close.setStyleSheet("""
            background: #6B7280; 
            color: white; 
            padding: 8px; 
            border-radius: 6px; 
            font-weight: bold; 
            border: none; 
            font-size: 12px;
        """)
        btn_close.clicked.connect(dialog.close)
        layout.addWidget(btn_close)

        dialog.setLayout(layout)
        dialog.exec()

    def delete_receipt(self, receipt_id, receipt_number):
        msg = QMessageBox(self)
        msg.setWindowTitle("Delete Receipt")
        msg.setText(f"Delete receipt {receipt_number}?")
        msg.setIcon(QMessageBox.Icon.Question)
        msg.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        msg.setStyleSheet("QMessageBox { background-color: white; color: black; }")

        if msg.exec() == QMessageBox.StandardButton.Yes:
            try:
                db_manager.execute_query("DELETE FROM receipt_history WHERE id = ?", (receipt_id,))
                success_msg = QMessageBox(self)
                success_msg.setWindowTitle("Success")
                success_msg.setText("Receipt deleted!")
                success_msg.setIcon(QMessageBox.Icon.Information)
                success_msg.setStyleSheet("QMessageBox { background-color: white; color: black; }")
                success_msg.exec()
                self.load_history()
            except Exception as e:
                error_msg = QMessageBox(self)
                error_msg.setWindowTitle("Error")
                error_msg.setText(f"Failed to delete: {str(e)}")
                error_msg.setIcon(QMessageBox.Icon.Critical)
                error_msg.setStyleSheet("QMessageBox { background-color: white; color: black; }")
                error_msg.exec()


class ReceiptView(QWidget):
    def __init__(self, sales_view):
        super().__init__()
        self.sales_view = sales_view
        self.receipt = Receipt()
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("🧾 Receipt System")
        self.setStyleSheet("background: white;")
        layout = QVBoxLayout()
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(10)

        # Title
        title = QLabel("🧾 Receipt System")
        title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet(
            "color: #1E3A8A; background: #FFD700; padding: 12px; border-radius: 8px; border: 2px solid #1E3A8A;")
        layout.addWidget(title)

        # Receipt Preview
        self.preview = QTextEdit()
        self.preview.setPlaceholderText("Receipt preview will appear here after checkout...")
        self.preview.setMinimumHeight(200)
        self.preview.setStyleSheet(
            "font-family: 'Courier New'; font-size: 11px; background: white; color: black; border: 2px solid #1E90FF; border-radius: 6px; padding: 10px;")
        layout.addWidget(self.preview)

        # Totals
        totals_layout = QHBoxLayout()
        self.subtotal_label = QLabel("Subtotal: ₱0.00")
        self.tax_label = QLabel("Tax: ₱0.00")
        self.total_label = QLabel("TOTAL: ₱0.00")

        label_style = "background: #1E90FF; color: white; padding: 10px; border-radius: 6px; border: none;"
        for label in [self.subtotal_label, self.tax_label, self.total_label]:
            label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
            label.setStyleSheet(label_style)
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            totals_layout.addWidget(label)
        layout.addLayout(totals_layout)

        # Buttons
        buttons_layout = QHBoxLayout()
        button_style = """
            QPushButton { 
                background: #FFD700; color: #1E3A8A; font-weight: bold;
                border: 2px solid #1E3A8A; border-radius: 6px; font-size: 12px;
            }
            QPushButton:hover { background: #FFEC8B; }
            QPushButton:pressed { background: #FBBF24; }
        """

        self.btn_history = QPushButton("📜 History")
        self.btn_clear = QPushButton("🗑️ Clear")

        for btn in [self.btn_history, self.btn_clear]:
            btn.setFixedHeight(40)
            btn.setStyleSheet(button_style)

        self.btn_history.clicked.connect(self.show_history)
        self.btn_clear.clicked.connect(self.clear_receipt)

        buttons_layout.addWidget(self.btn_history)
        buttons_layout.addWidget(self.btn_clear)
        layout.addLayout(buttons_layout)
        self.setLayout(layout)
        self.update_display()

    def show_history(self):
        ReceiptHistoryDialog(self).exec()

    def clear_receipt(self):
        if not self.receipt.items:
            msg = QMessageBox(self)
            msg.setWindowTitle("Empty")
            msg.setText("Receipt is already empty!")
            msg.setIcon(QMessageBox.Icon.Information)
            msg.setStyleSheet("QMessageBox { background-color: white; color: black; }")
            msg.exec()
            return

        msg = QMessageBox(self)
        msg.setWindowTitle("Clear Receipt")
        msg.setText("Clear current receipt?")
        msg.setIcon(QMessageBox.Icon.Question)
        msg.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        msg.setStyleSheet("QMessageBox { background-color: white; color: black; }")

        if msg.exec() == QMessageBox.StandardButton.Yes:
            self.receipt.clear()
            self.update_display()
            success_msg = QMessageBox(self)
            success_msg.setWindowTitle("Cleared")
            success_msg.setText("Receipt cleared!")
            success_msg.setIcon(QMessageBox.Icon.Information)
            success_msg.setStyleSheet("QMessageBox { background-color: white; color: black; }")
            success_msg.exec()

    def update_display(self):
        try:
            receipt_text = self.receipt.generate_receipt_text()
            self.preview.setText(receipt_text)
            self.preview.ensureCursorVisible()  # Ensure text is visible

            # Update totals
            self.subtotal_label.setText(f"Subtotal: ₱{self.receipt.subtotal:.2f}")
            self.tax_label.setText(f"Tax: ₱{self.receipt.tax:.2f}")
            self.total_label.setText(f"TOTAL: ₱{self.receipt.total:.2f}")

        except Exception as e:
            self.preview.setText(f"Error generating receipt: {str(e)}")

    def add_items_from_cart(self, cart_items):
        """Add items from cart and process purchase - FIXED PRICE CONVERSION"""
        try:
            print(f"🛒 Adding {len(cart_items)} items from cart to receipt")

            # Clear the current receipt first
            self.receipt.clear()
            print("✅ Receipt cleared")

            # Add all items from cart to receipt
            for item in cart_items:
                # FIXED: Proper price conversion
                original_price = item['price']

                # Convert to float first
                if isinstance(original_price, str):
                    price = float(original_price)
                else:
                    price = float(original_price)

                # If price is stored in cents (large number), convert to pesos
                # Assuming normal item prices are less than 1000 pesos
                if price >= 100:
                    price = price / 100
                    print(f"💰 Converted {original_price} cents to ₱{price:.2f}")
                else:
                    print(f"💰 Using price as is: ₱{price:.2f}")

                self.receipt.add_item(item["name"], price, item["quantity"])

            print(f"📦 Receipt now has {len(self.receipt.items)} items")
            print(f"💰 Subtotal: ₱{self.receipt.subtotal:.2f}")

            # Update the display
            self.update_display()
            print("✅ Display updated")

            # Save to database FIRST
            success, message = self.receipt.save_to_database()
            if success:
                print("💾 Receipt saved to database")

                # UPDATE STOCK AFTER SUCCESSFUL PURCHASE
                stock_success = self.receipt.update_stock_after_purchase()
                if stock_success:
                    print("✅ Stock updated successfully")

                    # ADD SALES RECORDS with receipt_id - FIXED PRICE CONVERSION
                    if self.sales_view and hasattr(self.sales_view, 'add_bulk_sales'):
                        print("🔄 Calling SalesView to add sales records...")

                        # Create a copy of cart_items with prices converted to cents
                        sales_cart_items = []
                        for item in cart_items:
                            sales_item = item.copy()
                            original_price = sales_item['price']

                            # Convert to float first
                            if isinstance(original_price, str):
                                price_float = float(original_price)
                            else:
                                price_float = float(original_price)

                            # Convert to cents for sales records
                            if price_float <= 1000:  # If it's already in pesos, convert to cents
                                price_cents = int(price_float * 100)
                                print(f"💰 Converting ₱{price_float:.2f} to {price_cents} cents for sales record")
                            else:  # If it's already in cents, use as is
                                price_cents = int(price_float)
                                print(f"💰 Using {price_cents} cents for sales record")

                            sales_item['price'] = price_cents
                            sales_cart_items.append(sales_item)

                        sales_success = self.sales_view.add_bulk_sales(sales_cart_items, self.receipt.receipt_number)
                        if sales_success:
                            print("✅ Sales records added successfully")
                        else:
                            print("❌ Failed to add sales records")
                    else:
                        print("❌ SalesView not connected or missing add_bulk_sales method")
                else:
                    print("❌ Failed to update stock")
            else:
                print(f"❌ Failed to save receipt: {message}")

            # Show success message
            QMessageBox.information(self, "Success",
                                    f"Purchase completed!\n\n"
                                    f"Items: {self.receipt.item_count}\n"
                                    f"Total: ₱{self.receipt.total:.2f}\n\n"
                                    f"Receipt #: {self.receipt.receipt_number}")

            return True

        except Exception as e:
            print(f"❌ Error in add_items_from_cart: {e}")
            import traceback
            traceback.print_exc()

            msg = QMessageBox(self)
            msg.setWindowTitle("Error")
            msg.setText(f"Failed to process receipt: {str(e)}")
            msg.setIcon(QMessageBox.Icon.Critical)
            msg.setStyleSheet("QMessageBox { background-color: white; color: black; }")
            msg.exec()
            return False

    def show_simple_receipt_popup(self, cart_items):
        """Show a simple receipt popup for user preview"""
        try:
            # Create a temporary receipt for the popup
            temp_receipt = Receipt()
            for item in cart_items:
                # FIXED: Proper price conversion
                original_price = item['price']

                # Convert to float first
                if isinstance(original_price, str):
                    price = float(original_price)
                else:
                    price = float(original_price)

                # If price is stored in cents (large number), convert to pesos
                if price >= 100:
                    price = price / 100

                temp_receipt.add_item(item["name"], price, item["quantity"])

            receipt_text = temp_receipt.generate_receipt_text()

            dialog = QDialog(self)
            dialog.setWindowTitle("🎉 Purchase Receipt")
            dialog.setModal(True)
            dialog.setFixedSize(450, 600)
            dialog.setStyleSheet("""
                QDialog {
                    background: #1E90FF;
                    border: 3px solid #FFD700;
                    border-radius: 12px;
                }
            """)

            layout = QVBoxLayout(dialog)
            layout.setSpacing(15)
            layout.setContentsMargins(20, 20, 20, 20)

            # Receipt title
            title = QLabel("✅ Purchase Successful!")
            title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
            title.setAlignment(Qt.AlignmentFlag.AlignCenter)
            title.setStyleSheet("""
                QLabel {
                    color: #FFFFFF;
                    background: #FFD700;
                    padding: 12px;
                    border-radius: 8px;
                    border: 2px solid #1E3A8A;
                }
            """)
            layout.addWidget(title)

            # Receipt content
            receipt_text_edit = QTextEdit()
            receipt_text_edit.setPlainText(receipt_text)
            receipt_text_edit.setReadOnly(True)
            receipt_text_edit.setFont(QFont("Courier New", 10))
            receipt_text_edit.setStyleSheet("""
                QTextEdit {
                    background: #FFFFFF;
                    border: 2px solid #FFD700;
                    border-radius: 8px;
                    padding: 15px;
                    color: #2F4F4F;
                    font-family: "Courier New";
                }
            """)
            layout.addWidget(receipt_text_edit)

            # Button container
            button_container = QWidget()
            button_container.setStyleSheet("background: transparent;")
            button_layout = QHBoxLayout(button_container)
            button_layout.setContentsMargins(0, 10, 0, 0)

            # Close button
            btn_close = QPushButton("🛒 Continue Shopping")
            btn_close.setFont(QFont("Arial", 11, QFont.Weight.Bold))
            btn_close.setFixedHeight(40)
            btn_close.setStyleSheet("""
                QPushButton {
                    background: #FFD700;
                    color: #1E3A8A;
                    border-radius: 6px;
                    border: 2px solid #1E3A8A;
                    font-weight: bold;
                    min-width: 120px;
                }
                QPushButton:hover {
                    background: #FFEC8B;
                }
                QPushButton:pressed {
                    background: #FFA500;
                }
            """)
            btn_close.clicked.connect(dialog.accept)

            button_layout.addWidget(btn_close)
            layout.addWidget(button_container)

            # Show the dialog
            dialog.exec()
            return True

        except Exception as e:
            print(f"❌ Error showing receipt popup: {e}")
            return False