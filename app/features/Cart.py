from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QTableWidget, QTableWidgetItem,
    QLabel, QPushButton, QHeaderView, QMessageBox, QSpinBox, QWidget
)
from PyQt6.QtGui import QFont, QColor
from PyQt6.QtCore import Qt
from app.core.db_manager import db_manager


class CartView(QDialog):
    def __init__(self, sales_view):
        super().__init__(sales_view)
        self.sales_view = sales_view
        self.receipt_view = None  # ADD THIS LINE - Missing receipt_view attribute
        self.cart_items = []
        self.setWindowTitle("🛒 Your Cart")
        self.setFixedSize(600, 500)
        self.setStyleSheet("background: white;")
        self.init_ui()

    def set_receipt_view(self, receipt_view):
        """Set the receipt view for processing purchases"""
        self.receipt_view = receipt_view
        print("✅ ReceiptView connected to CartView")

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)

        # Title
        title = QLabel("🛒 Your Cart")
        title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("""
            QLabel {
                color: #1E3A8A;
                background: #FFD700;
                padding: 12px;
                border-radius: 8px;
                border: 2px solid #1E3A8A;
            }
        """)
        layout.addWidget(title)

        # Cart table
        self.cart_table = QTableWidget()
        self.cart_table.setColumnCount(4)
        self.cart_table.setHorizontalHeaderLabels(["Item", "Price", "Quantity", "Actions"])

        # Set proper column widths
        header = self.cart_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)  # Item
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)  # Price
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)  # Quantity
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)  # Actions

        # Set reasonable column widths
        self.cart_table.setColumnWidth(1, 100)  # Price
        self.cart_table.setColumnWidth(2, 80)  # Quantity
        self.cart_table.setColumnWidth(3, 100)  # Actions

        # Proper row spacing
        self.cart_table.verticalHeader().setVisible(False)
        self.cart_table.verticalHeader().setDefaultSectionSize(50)

        # Clean table styling
        self.cart_table.setStyleSheet("""
            QTableWidget {
                background: white;
                border: 2px solid #1E90FF;
                border-radius: 8px;
                font-size: 11px;
                gridline-color: #e0e0e0;
            }
            QTableWidget::item {
                padding: 10px;
                border-bottom: 1px solid #f0f0f0;
                color: black;
            }
            QTableWidget::item:selected {
                background: #1E90FF;
                color: white;
            }
            QHeaderView::section {
                background: #1E90FF;
                color: white;
                padding: 12px;
                border: none;
                font-weight: bold;
                font-size: 11px;
            }
        """)
        layout.addWidget(self.cart_table)

        # Cart summary - REMOVED YELLOW BORDER
        summary_container = QWidget()
        summary_container.setStyleSheet("""
            QWidget {
                background: #1E90FF;  /* Changed to blue */
                border-radius: 8px;
                padding: 12px;
                border: none;  /* Removed border */
            }
        """)
        summary_layout = QHBoxLayout(summary_container)

        self.summary_label = QLabel("Items: 0 | Total: ₱0.00")
        self.summary_label.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        self.summary_label.setStyleSheet("color: #FFFFFF;")

        summary_layout.addWidget(self.summary_label)
        summary_layout.addStretch()
        layout.addWidget(summary_container)

        # Buttons - FIXED COLORS
        button_layout = QHBoxLayout()

        self.btn_checkout = QPushButton("✅ Checkout")
        self.btn_clear = QPushButton("🗑️ Clear")
        self.btn_close = QPushButton("❌ Close")

        # Checkout Button - GREEN
        self.btn_checkout.setFixedHeight(40)
        self.btn_checkout.setStyleSheet("""
            QPushButton {
                background: #16A34A;
                color: #FFFFFF;
                font-weight: bold;
                border: 2px solid #15803D;
                border-radius: 6px;
                padding: 8px 16px;
                font-size: 12px;
                min-width: 100px;
            }
            QPushButton:hover {
                background: #22C55E;
            }
            QPushButton:pressed {
                background: #15803D;
            }
        """)

        # Clear Button - GRAY
        self.btn_clear.setFixedHeight(40)
        self.btn_clear.setStyleSheet("""
            QPushButton {
                background: #6B7280;
                color: #FFFFFF;
                font-weight: bold;
                border: 2px solid #4B5563;
                border-radius: 6px;
                padding: 8px 16px;
                font-size: 12px;
                min-width: 100px;
            }
            QPushButton:hover {
                background: #9CA3AF;
            }
            QPushButton:pressed {
                background: #4B5563;
            }
        """)

        # Close Button - RED
        self.btn_close.setFixedHeight(40)
        self.btn_close.setStyleSheet("""
            QPushButton {
                background: #DC2626;
                color: #FFFFFF;
                font-weight: bold;
                border: 2px solid #B91C1C;
                border-radius: 6px;
                padding: 8px 16px;
                font-size: 12px;
                min-width: 100px;
            }
            QPushButton:hover {
                background: #EF4444;
            }
            QPushButton:pressed {
                background: #B91C1C;
            }
        """)

        self.btn_checkout.clicked.connect(self.checkout)
        self.btn_clear.clicked.connect(self.clear_cart)
        self.btn_close.clicked.connect(self.close)

        button_layout.addWidget(self.btn_checkout)
        button_layout.addWidget(self.btn_clear)
        button_layout.addWidget(self.btn_close)
        layout.addLayout(button_layout)

        self.setLayout(layout)
        self.update_cart_display()

    def add_item(self, item_id, name, price, stock):
        """Add item to cart"""
        try:
            for item in self.cart_items:
                if item['id'] == item_id:
                    if item['quantity'] < stock:
                        item['quantity'] += 1
                        self.update_cart_display()
                        return True
                    else:
                        QMessageBox.warning(self, "Stock Limit", f"Cannot add more {name}. Stock limit reached!")
                        return False

            self.cart_items.append({
                'id': item_id,
                'name': name,
                'price': price,
                'quantity': 1,
                'stock': stock
            })
            self.update_cart_display()
            return True

        except Exception as e:
            print(f"Error adding item to cart: {e}")
            return False

    def update_cart_display(self):
        """Update the cart table display with proper layout"""
        try:
            self.cart_table.setRowCount(len(self.cart_items))

            for row, item in enumerate(self.cart_items):
                # Item name
                name_item = QTableWidgetItem(item['name'])
                name_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignVCenter)
                name_item.setFont(QFont("Arial", 10))
                self.cart_table.setItem(row, 0, name_item)

                # Price
                price_display = f"₱{item['price'] / 100:.2f}"
                price_item = QTableWidgetItem(price_display)
                price_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignVCenter)
                price_item.setFont(QFont("Arial", 10))
                self.cart_table.setItem(row, 1, price_item)

                # Quantity
                quantity_item = QTableWidgetItem(str(item['quantity']))
                quantity_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignVCenter)
                quantity_item.setFont(QFont("Arial", 10, QFont.Weight.Bold))
                self.cart_table.setItem(row, 2, quantity_item)

                # Remove button
                remove_btn = QPushButton("Remove")
                remove_btn.setFixedSize(80, 30)
                remove_btn.setStyleSheet("""
                    QPushButton {
                        background: #EF4444;
                        color: white;
                        border-radius: 4px;
                        font-weight: bold;
                        font-size: 9px;
                        border: 1px solid #DC2626;
                    }
                    QPushButton:hover {
                        background: #DC2626;
                    }
                    QPushButton:pressed {
                        background: #B91C1C;
                    }
                """)
                remove_btn.clicked.connect(lambda checked, r=row: self.remove_item(r))
                self.cart_table.setCellWidget(row, 3, remove_btn)

                # Set row height
                self.cart_table.setRowHeight(row, 50)

            self.update_summary()

        except Exception as e:
            print(f"Error updating cart display: {e}")

    def remove_item(self, row):
        """Remove item from cart"""
        if 0 <= row < len(self.cart_items):
            item_name = self.cart_items[row]['name']
            self.cart_items.pop(row)
            self.update_cart_display()
            QMessageBox.information(self, "Removed", f"{item_name} removed from cart!")

    def update_summary(self):
        """Update cart summary"""
        total_items = sum(item['quantity'] for item in self.cart_items)
        total_amount = sum(item['price'] * item['quantity'] for item in self.cart_items) / 100

        self.summary_label.setText(f"Items: {total_items} | Total: ₱{total_amount:.2f}")

    def get_cart_summary(self):
        """Get cart summary for external display"""
        total_items = sum(item['quantity'] for item in self.cart_items)
        total_amount = sum(item['price'] * item['quantity'] for item in self.cart_items) / 100
        return f"{total_items} items | ₱{total_amount:.2f}"

    def checkout(self):
        """Process checkout and record sales - FIXED ORDER"""
        try:
            # Debug connection status
            print(f"🔍 DEBUG CartView.checkout():")
            print(f"   - receipt_view: {self.receipt_view}")
            print(f"   - sales_view: {self.sales_view}")
            print(f"   - cart_items count: {len(self.cart_items)}")

            if not self.cart_items:
                QMessageBox.warning(self, "Empty Cart", "Cannot checkout with empty cart!")
                return False

            print(f"🛒 Starting checkout with {len(self.cart_items)} items...")

            # Process receipt FIRST (this will handle sales recording internally)
            if self.receipt_view:
                print("🔄 Calling receipt_view.add_items_from_cart()...")
                receipt_success = self.receipt_view.add_items_from_cart(self.cart_items)
                if receipt_success:
                    print("✅ Receipt processed successfully")
                    # Clear cart after successful checkout
                    self.clear_cart()
                    QMessageBox.information(self, "Success", "Checkout completed successfully! ✅")
                    self.close()
                    return True
                else:
                    print("❌ Receipt processing failed")
                    QMessageBox.warning(self, "Checkout Error", "Failed to process receipt")
                    return False
            else:
                print("❌ Receipt view not available")
                QMessageBox.warning(self, "Checkout Error", "Receipt system not available")
                return False

        except Exception as e:
            print(f"❌ Checkout error: {e}")
            import traceback
            traceback.print_exc()
            QMessageBox.critical(self, "Checkout Error", f"Failed to process checkout: {str(e)}")
            return False

    def clear_cart(self):
        """Clear all items from cart"""
        if not self.cart_items:
            QMessageBox.information(self, "Empty", "Cart is already empty!")
            return

        reply = QMessageBox.question(self, "Clear Cart", "Clear all items from cart?",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            self.cart_items.clear()
            self.update_cart_display()
            QMessageBox.information(self, "Cleared", "Cart cleared!")