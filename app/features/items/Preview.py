from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLineEdit, QTableWidget,
    QTableWidgetItem, QLabel, QPushButton, QHeaderView, QSizePolicy, QMessageBox,
    QDialog, QTextEdit
)
from PyQt6.QtGui import QColor, QFont
from PyQt6.QtCore import Qt, QTimer
from app.core.db_manager import db_manager
from .Sales import SalesView
from ..Cart import CartView


def Preview_main(sales_view: SalesView) -> QWidget:
    """Main factory function for Preview module"""
    return ItemsView(sales_view)


class ItemsView(QWidget):
    """FIXED Items View with proper database handling"""

    # Constants for styling
    STYLES = {
        'background': "#1E90FF",
        'title_background': "#FFD700",
        'title_text': "#1E3A8A",
        'success_green': "#16A34A",
        'warning_orange': "#EA580C",
        'error_red': "#DC2626",
        'disabled_gray': "#6B7280",
        'refresh_blue': "#1E90FF",
        'cart_blue': "#4A90E2"
    }

    def __init__(self, sales_view: SalesView):
        super().__init__()
        self.sales_view = sales_view
        self.cart_view = None
        self.receipt_view = None
        self.auto_refresh_timer = None
        self.init_ui()
        self.initialize_cart()

        # Test database connection and content
        self.debug_database_state()

        self.start_auto_refresh()

    def debug_database_state(self):
        """Debug method to see database state"""
        try:
            print("\n🔍 DEBUGGING DATABASE STATE...")

            # Check what tables exist
            tables = db_manager.fetch_all("SELECT name FROM sqlite_master WHERE type='table'")
            print(f"📋 Tables in database: {[table['name'] for table in tables]}")

            # Check items table structure
            items_schema = db_manager.fetch_all("PRAGMA table_info(items)")
            print("📊 Items table columns:")
            for col in items_schema:
                print(f"   - {col['name']} ({col['type']})")

            # Check actual data in items table
            all_items = db_manager.fetch_all("SELECT * FROM items")
            print(f"📦 Actual data in items table ({len(all_items)} rows):")
            for item in all_items:
                item_dict = dict(item)
                print(f"   {item_dict}")

            return len(all_items) > 0

        except Exception as e:
            print(f"❌ Debug error: {e}")
            return False

    def set_receipt_view(self, receipt_view):
        """Set the receipt view and propagate to cart"""
        self.receipt_view = receipt_view
        print("✅ ReceiptView connected to ItemsView")

        # Propagate to cart if available
        if self.cart_view:
            self._connect_receipt_to_cart()

    def init_ui(self):
        """Initialize the user interface"""
        self.setStyleSheet(f"QWidget {{ background: {self.STYLES['background']}; }}")

        root = QVBoxLayout(self)
        root.setSpacing(15)
        root.setContentsMargins(20, 20, 20, 20)

        self._create_title(root)
        self._create_search_section(root)
        self._create_table(root)
        self._create_simple_cart_section(root)

        self.load_data()

    def _create_title(self, parent_layout):
        """Create the title section"""
        title = QLabel("🍕 Food Service Menu")
        title.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet(f"""
                QLabel {{
                    color: {self.STYLES['title_text']};
                    background: {self.STYLES['title_background']};
                    padding: 15px;
                    border-radius: 10px;
                    border: 2px solid {self.STYLES['title_text']};
                }}
            """)
        parent_layout.addWidget(title)

    def _create_search_section(self, parent_layout):
        """Create the search section"""
        search_container = QWidget()
        search_container.setStyleSheet("""
                QWidget {
                    background: #FFFFFF;
                    border-radius: 8px;
                    padding: 10px;
                    border: 2px solid #1E90FF;
                }
            """)

        search_layout = QHBoxLayout(search_container)
        search_layout.setContentsMargins(10, 5, 10, 5)

        search_label = QLabel("🔍 Search:")
        search_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        search_label.setStyleSheet(f"color: {self.STYLES['title_text']};")

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Enter item name to search...")
        self.search_input.setStyleSheet("""
                QLineEdit {
                    border: 2px solid #1E90FF;
                    border-radius: 6px;
                    padding: 8px;
                    font-size: 11px;
                    background: #FFFFFF;
                    font-family: "Arial";
                }
                QLineEdit:focus {
                    border-color: #FFD700;
                    background: #FFFFFF;
                }
            """)
        self.search_input.textChanged.connect(self.search_items)

        search_layout.addWidget(search_label)
        search_layout.addWidget(self.search_input)
        parent_layout.addWidget(search_container)

    def _create_table(self, parent_layout):
        """Create the items table - FIXED VERSION"""
        try:
            self.table = QTableWidget(0, 5)
            self.table.setHorizontalHeaderLabels(["ID", "Name", "Price", "Stock", "Add to Cart"])
            self.table.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

            # Configure header
            header = self.table.horizontalHeader()
            header.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
            header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
            header.setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
            header.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)
            header.setSectionResizeMode(4, QHeaderView.ResizeMode.Fixed)

            # Set column widths
            self.table.setColumnWidth(0, 60)
            self.table.setColumnWidth(1, 300)
            self.table.setColumnWidth(2, 120)
            self.table.setColumnWidth(3, 100)
            self.table.setColumnWidth(4, 120)

            # Table styling
            self.table.verticalHeader().setDefaultSectionSize(45)
            self.table.verticalHeader().setVisible(False)
            self.table.setAlternatingRowColors(True)
            self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
            self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
            self.table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)

            self.table.setStyleSheet("""
                    QTableWidget {
                        background-color: #FFFFFF;
                        alternate-background-color: #F8FAFC;
                        gridline-color: #1E90FF;
                        border: 2px solid #1E90FF;
                        border-radius: 8px;
                        font-size: 11px;
                        font-family: "Arial";
                    }
                    QTableWidget::item {
                        padding: 8px;
                        border-bottom: 1px solid #E2E8F0;
                        color: #2F4F4F;
                    }
                    QTableWidget::item:selected {
                        background-color: #FFD700;
                        color: #1E3A8A;
                    }
                    QHeaderView::section {
                        background: #1E90FF;
                        color: #FFFFFF;
                        font-weight: bold;
                        padding: 10px;
                        border: none;
                        font-size: 12px;
                        font-family: "Arial";
                    }
                """)

            print("✅ Table created successfully")
            parent_layout.addWidget(self.table)

        except Exception as e:
            print(f"❌ Table creation error: {e}")
            # Create fallback table
            self.table = QTableWidget(0, 5)
            parent_layout.addWidget(self.table)

    def _create_simple_cart_section(self, parent_layout):
        """Create simple blue cart section without gradients or borders"""
        cart_container = QWidget()
        cart_container.setFixedHeight(40)
        cart_container.setStyleSheet(f"""
                QWidget {{
                    background: {self.STYLES['cart_blue']};
                    border-radius: 0px;
                    padding: 8px;
                    border: none;
                }}
            """)

        cart_layout = QHBoxLayout(cart_container)
        cart_layout.setContentsMargins(10, 5, 10, 5)
        cart_layout.setSpacing(15)

        # Simple cart info
        cart_info_widget = QWidget()
        cart_info_widget.setStyleSheet("background: transparent;")
        info_layout = QHBoxLayout(cart_info_widget)
        info_layout.setContentsMargins(0, 0, 0, 0)
        info_layout.setSpacing(8)

        # Simple cart text
        cart_title = QLabel("Cart:")
        cart_title.setFont(QFont("Arial", 10, QFont.Weight.Bold))
        cart_title.setStyleSheet("color: #FFFFFF;")

        self.cart_info = QLabel("0 Items | ₱0.00")
        self.cart_info.setFont(QFont("Arial", 10, QFont.Weight.Normal))
        self.cart_info.setStyleSheet("color: #FFFFFF;")

        info_layout.addWidget(cart_title)
        info_layout.addWidget(self.cart_info)

        # Simple buttons without borders
        buttons_widget = QWidget()
        buttons_widget.setStyleSheet("background: transparent;")
        buttons_layout = QHBoxLayout(buttons_widget)
        buttons_layout.setContentsMargins(0, 0, 0, 0)
        buttons_layout.setSpacing(8)

        self.btn_view_cart = self._create_simple_green_button("View Cart", self.view_cart)
        self.btn_refresh = self._create_simple_blue_button("Refresh", self.refresh)

        buttons_layout.addWidget(self.btn_view_cart)
        buttons_layout.addWidget(self.btn_refresh)

        # Add to main layout
        cart_layout.addWidget(cart_info_widget)
        cart_layout.addStretch()
        cart_layout.addWidget(buttons_widget)

        parent_layout.addWidget(cart_container)

    def _create_simple_green_button(self, text, callback):
        """Create a simple green button without borders"""
        button = QPushButton(text)
        button.setFont(QFont("Arial", 9, QFont.Weight.Bold))
        button.setFixedHeight(28)
        button.setMinimumWidth(80)
        button.setStyleSheet(f"""
                QPushButton {{
                    background: {self.STYLES['success_green']};
                    color: #FFFFFF;
                    padding: 6px 12px;
                    border-radius: 4px;
                    border: none;
                }}
                QPushButton:hover {{
                    background: #22C55E;
                }}
                QPushButton:pressed {{
                    background: #15803D;
                }}
            """)
        button.clicked.connect(callback)
        return button

    def _create_simple_blue_button(self, text, callback):
        """Create a simple blue button without borders"""
        button = QPushButton(text)
        button.setFont(QFont("Arial", 9, QFont.Weight.Bold))
        button.setFixedHeight(28)
        button.setMinimumWidth(70)
        button.setStyleSheet(f"""
                QPushButton {{
                    background: #FFFFFF;
                    color: {self.STYLES['cart_blue']};
                    padding: 6px 12px;
                    border-radius: 4px;
                    border: none;
                }}
                QPushButton:hover {{
                    background: #F0F8FF;
                }}
                QPushButton:pressed {{
                    background: #E6F3FF;
                }}
            """)
        button.clicked.connect(callback)
        return button

    def initialize_cart(self):
        """Initialize cart view with proper connections"""
        try:
            # Get or create cart view
            if hasattr(self.sales_view, 'cart_view') and self.sales_view.cart_view:
                self.cart_view = self.sales_view.cart_view
            else:
                self.cart_view = CartView(self.sales_view)
                self.sales_view.cart_view = self.cart_view

            # Connect receipt view if available
            if self.receipt_view:
                self._connect_receipt_to_cart()

            # Connect sales view
            if hasattr(self.cart_view, 'sales_view'):
                self.cart_view.sales_view = self.sales_view
                print("✅ SalesView connected to CartView")

            self.update_cart_summary()

        except Exception as e:
            print(f"❌ Cart initialization error: {e}")
            self.cart_view = None
            self.cart_info.setText("Cart unavailable")

    def _connect_receipt_to_cart(self):
        """Connect receipt view to cart view"""
        if hasattr(self.cart_view, 'set_receipt_view'):
            self.cart_view.set_receipt_view(self.receipt_view)
        elif hasattr(self.cart_view, 'receipt_view'):
            self.cart_view.receipt_view = self.receipt_view
        print("✅ ReceiptView connected to CartView")

    def start_auto_refresh(self):
        """Start auto-refresh timer"""
        self.auto_refresh_timer = QTimer()
        self.auto_refresh_timer.timeout.connect(self.auto_refresh)
        self.auto_refresh_timer.start(10000)  # 10 seconds
        print("🔄 Auto-refresh started (10s interval)")

    def auto_refresh(self):
        """Auto-refresh data without showing message"""
        try:
            self.load_data()
            print("🔄 Auto-refresh completed")
        except Exception as e:
            print(f"❌ Auto-refresh error: {e}")

    def load_data(self):
        """LOAD DATA - FIXED VERSION"""
        try:
            search_text = self.search_input.text().strip()

            print(f"🔍 Loading data with search: '{search_text}'")

            # Simple, direct query with price_pesos
            if search_text:
                rows = db_manager.fetch_all(
                    "SELECT id, name, price_pesos, stock FROM items WHERE name LIKE ? ORDER BY id DESC",
                    (f"%{search_text}%",)
                )
            else:
                rows = db_manager.fetch_all(
                    "SELECT id, name, price_pesos, stock FROM items ORDER BY id DESC"
                )

            print(f"✅ Loaded {len(rows)} items from database")

            # Show what we actually got
            if rows:
                for i, row in enumerate(rows):
                    print(
                        f"   📦 Item {i + 1}: ID={row['id']}, Name='{row['name']}', Price=₱{row['price_pesos']}, Stock={row['stock']}")
            else:
                print("   ⚠️ No items found in database")

            self.populate_table(rows)
            self.update_cart_summary()

        except Exception as e:
            print(f"❌ Database load error: {e}")
            self.table.setRowCount(0)

    def populate_table(self, rows):
        """Populate table with items data - FIXED VERSION"""
        try:
            print(f"🔄 Populating table with {len(rows)} rows...")

            # Clear the table first
            self.table.setRowCount(0)

            if len(rows) == 0:
                print("⚠️ No rows to display")
                return

            # Set the row count
            self.table.setRowCount(len(rows))

            for i, row in enumerate(rows):
                success = self._add_table_row(i, row)
                if not success:
                    print(f"❌ Failed to add row {i}")

            print(f"✅ Table population completed - {len(rows)} rows displayed")

            # Force refresh
            self.table.viewport().update()

        except Exception as e:
            print(f"❌ Table population error: {e}")
            import traceback
            traceback.print_exc()

    def _add_table_row(self, index, row):
        """Add a single row to the table - FIXED VERSION"""
        try:
            # Convert row to dict for safe access
            row_dict = dict(row)

            item_id = row_dict.get('id', 0)
            name = row_dict.get('name', 'Unknown')
            stock = row_dict.get('stock', 0)

            # Simple, direct price handling
            price_pesos = row_dict.get('price_pesos', 0.0)
            if price_pesos is None:
                price_pesos = 0.0

            # Convert to float to ensure proper formatting
            try:
                price_pesos = float(price_pesos)
            except (ValueError, TypeError):
                price_pesos = 0.0

            price_display = f"₱{price_pesos:.2f}"

            print(f"💰 Row {index}: {name} - Price: {price_pesos} -> Display: {price_display}")

            # Create basic items - ensure all data is valid
            items_data = [
                (str(item_id), Qt.AlignmentFlag.AlignCenter),
                (str(name), Qt.AlignmentFlag.AlignLeft),
                (price_display, Qt.AlignmentFlag.AlignCenter),
                (self._get_stock_display(stock), Qt.AlignmentFlag.AlignCenter)
            ]

            for col, (text, alignment) in enumerate(items_data):
                item = QTableWidgetItem(text)
                item.setTextAlignment(alignment)
                item.setFont(QFont("Arial", 10))

                # Style stock column
                if col == 3:
                    self._style_stock_item(item, stock)

                self.table.setItem(index, col, item)

            # Add cart button - pass the actual price_pesos value
            cart_button = self._create_cart_button(item_id, name, price_pesos, stock)
            self.table.setCellWidget(index, 4, cart_button)
            self.table.setRowHeight(index, 45)

            return True

        except Exception as e:
            print(f"❌ Error adding row {index}: {e}")
            print(f"   Problematic row data: {dict(row)}")
            return False

    def _get_stock_display(self, stock):
        """Get stock display text"""
        return "Out of Stock" if stock == 0 else str(stock)

    def _style_stock_item(self, item, stock):
        """Style stock item based on stock level"""
        font = QFont()
        font.setBold(True)
        font.setPointSize(9)
        font.setFamily("Arial")
        item.setFont(font)

        if stock == 0:
            item.setBackground(QColor(self.STYLES['error_red']))
            item.setForeground(QColor("#FFFFFF"))
        elif stock <= 5:
            item.setBackground(QColor(self.STYLES['warning_orange']))
            item.setForeground(QColor("#FFFFFF"))
        else:
            item.setBackground(QColor(self.STYLES['success_green']))
            item.setForeground(QColor("#FFFFFF"))

    def _create_cart_button(self, item_id, name, price_pesos, stock):
        """Create add to cart button - uses price_pesos directly"""
        if stock == 0:
            btn = QPushButton("UNAVAILABLE")
            btn.setFixedSize(100, 32)
            btn.setStyleSheet(f"""
                    QPushButton {{
                        background: {self.STYLES['disabled_gray']};
                        color: #FFFFFF;
                        border-radius: 6px;
                        font-weight: bold;
                        font-size: 9px;
                        border: 1px solid #4B5563;
                    }}
                """)
            btn.setEnabled(False)
        else:
            btn = QPushButton("ADD TO CART")
            btn.setFixedSize(100, 32)
            btn.setStyleSheet(f"""
                    QPushButton {{
                        background: {self.STYLES['success_green']};
                        color: #FFFFFF;
                        border-radius: 6px;
                        font-weight: bold;
                        font-size: 9px;
                        border: 1px solid #15803D;
                    }}
                    QPushButton:hover {{
                        background: #22C55E;
                    }}
                    QPushButton:pressed {{
                        background: #15803D;
                    }}
                """)
            # Pass price_pesos directly (already in correct format)
            btn.clicked.connect(lambda: self.add_to_cart(item_id, name, price_pesos, stock))

        return btn

    def add_to_cart(self, item_id, name, price_pesos, stock):
        """Add item to cart with error handling"""
        try:
            if not self.cart_view:
                self.initialize_cart()

            if not self.cart_view:
                self._show_error("Cart System Error",
                                 "Cart system is not available.\n\n"
                                 "1. Restart the application\n"
                                 "2. Check if database is running\n"
                                 "3. Contact support if problem persists")
                return False

            print(f"🛒 Adding to cart: {name} - ₱{price_pesos:.2f}")

            # Use clean add_sale method - FIXED: Don't update stock here, only in checkout
            if db_manager.add_sale(item_id, name, price_pesos, 1, "preview_cart"):
                if hasattr(self.cart_view, 'add_item'):
                    self.cart_view.add_item(item_id, name, price_pesos, stock)

                self.update_cart_summary()
                self._show_success("Success", f"✅ {name} added to cart!\nPrice: ₱{price_pesos:.2f}")
                self.trigger_immediate_refresh()
                return True
            else:
                self._show_error("Error", f"Failed to add {name} to cart")
                return False

        except Exception as e:
            error_msg = f"Failed to add item to cart: {str(e)}"
            print(f"❌ Cart Error: {error_msg}")
            self._show_error("Cart Error", error_msg)
            return False

    def update_cart_summary(self):
        """Update cart summary display - FIXED VERSION"""
        try:
            if self.cart_view and hasattr(self.cart_view, 'cart_items'):
                # Calculate directly from cart items
                total_items = sum(item['quantity'] for item in self.cart_view.cart_items)
                total_amount = sum(item['price'] * item['quantity'] for item in self.cart_view.cart_items)

                print(f"🛒 Cart summary calculated: {total_items} items, ₱{total_amount:.2f}")
                self.cart_info.setText(f"{total_items} Items | ₱{total_amount:.2f}")
            else:
                # Fallback: count items in sales table
                try:
                    cart_items = db_manager.fetch_all(
                        "SELECT COUNT(*) as count, SUM(price_pesos) as total FROM sales WHERE receipt_id = 'preview_cart'"
                    )
                    if cart_items and cart_items[0]['count'] > 0:
                        count = cart_items[0]['count']
                        total = cart_items[0]['total'] or 0
                        self.cart_info.setText(f"{count} Items | ₱{total:.2f}")
                    else:
                        self.cart_info.setText("0 Items | ₱0.00")
                except Exception as e:
                    print(f"❌ Cart summary fallback error: {e}")
                    self.cart_info.setText("0 Items | ₱0.00")

        except Exception as e:
            print(f"❌ Cart summary error: {e}")
            self.cart_info.setText("0 Items | ₱0.00")

    def view_cart(self):
        """Show cart dialog"""
        try:
            if not self.cart_view:
                self.initialize_cart()

            if self.cart_view:
                if hasattr(self.cart_view, 'update_cart_display'):
                    self.cart_view.update_cart_display()
                self.cart_view.show()
                self.cart_view.raise_()
                self.cart_view.activateWindow()
            else:
                self._show_warning("Cart Unavailable",
                                   "Cart system is not available.\n\n"
                                   "• Restarting the application\n"
                                   "• Checking the database connection\n"
                                   "• Contacting technical support")

        except Exception as e:
            error_msg = f"Failed to open cart: {str(e)}"
            print(f"❌ View Cart Error: {error_msg}")
            self._show_error("Error", error_msg)

    def search_items(self, text):
        """Search items with debouncing"""
        if hasattr(self, '_search_timer'):
            self._search_timer.stop()

        self._search_timer = QTimer()
        self._search_timer.setSingleShot(True)
        self._search_timer.timeout.connect(lambda: self.load_data())
        self._search_timer.start(300)

    def refresh(self):
        """Manual refresh with user feedback"""
        try:
            self.load_data()
            if not self.cart_view:
                self.initialize_cart()
            self._show_info("Refreshed", "Menu has been refreshed!")
        except Exception as e:
            self._show_error("Refresh Error", f"Failed to refresh: {str(e)}")

    def trigger_immediate_refresh(self):
        """Trigger immediate refresh without user feedback"""
        try:
            self.load_data()
        except Exception as e:
            print(f"❌ Immediate refresh error: {e}")

    # Helper methods for message boxes
    def _show_error(self, title, message):
        QMessageBox.critical(self, title, message)

    def _show_warning(self, title, message):
        QMessageBox.warning(self, title, message)

    def _show_info(self, title, message):
        QMessageBox.information(self, title, message)

    def _show_success(self, title, message):
        QMessageBox.information(self, title, message)

    def show_simple_receipt(self, receipt_data):
        """Show receipt popup and refresh afterwards"""
        try:
            dialog = QDialog(self)
            dialog.setWindowTitle("🎉 Purchase Receipt")
            dialog.setModal(True)
            dialog.setFixedSize(500, 600)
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

            # Title
            title = QLabel("✅ Purchase Successful!")
            title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
            title.setAlignment(Qt.AlignmentFlag.AlignCenter)
            title.setStyleSheet(f"""
                    QLabel {{
                        color: #FFFFFF;
                        background: {self.STYLES['title_background']};
                        padding: 12px;
                        border-radius: 8px;
                        border: 2px solid {self.STYLES['title_text']};
                    }}
                """)
            layout.addWidget(title)

            # Receipt content
            receipt_text = QTextEdit()
            receipt_text.setPlainText(receipt_data)
            receipt_text.setReadOnly(True)
            receipt_text.setFont(QFont("Courier New", 10))
            receipt_text.setStyleSheet("""
                    QTextEdit {
                        background: #FFFFFF;
                        border: 2px solid #FFD700;
                        border-radius: 8px;
                        padding: 15px;
                        color: #2F4F4F;
                        font-family: "Courier New";
                    }
                """)
            layout.addWidget(receipt_text)

            # Close button
            btn_close = self._create_simple_green_button("🛒 Continue Shopping", dialog.accept)
            layout.addWidget(btn_close)

            dialog.exec()
            # Enhanced refresh after purchase
            self.trigger_immediate_refresh()

        except Exception as e:
            print(f"❌ Receipt error: {e}")

    def cleanup(self):
        """Cleanup resources"""
        if self.auto_refresh_timer:
            self.auto_refresh_timer.stop()

    # NEW METHOD: Update stock after successful checkout
    def update_stock_after_checkout(self, cart_items):
        """Update stock after successful checkout - FIXED VERSION"""
        try:
            print("🔄 Updating stock after checkout...")

            for item in cart_items:
                item_id = item['item_id']
                quantity = item['quantity']

                # Get current stock
                current_stock = db_manager.fetch_one("SELECT stock FROM items WHERE id = ?", (item_id,))
                if current_stock:
                    new_stock = current_stock['stock'] - quantity

                    # Ensure stock doesn't go negative
                    if new_stock < 0:
                        new_stock = 0
                        print(f"⚠️ Warning: Stock for item {item_id} would go negative, setting to 0")

                    # Update stock
                    success = db_manager.execute(
                        "UPDATE items SET stock = ? WHERE id = ?",
                        (new_stock, item_id)
                    )

                    if success:
                        print(f"✅ Updated stock for item {item_id}: {current_stock['stock']} -> {new_stock}")
                    else:
                        print(f"❌ Failed to update stock for item {item_id}")
                else:
                    print(f"❌ Item {item_id} not found in database")

            # Refresh the display
            self.trigger_immediate_refresh()

        except Exception as e:
            print(f"❌ Error updating stock after checkout: {e}")