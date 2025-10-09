from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, QTableWidgetItem,
    QPushButton, QLabel, QHeaderView, QMessageBox, QProgressBar, QMenu
)
from PyQt6.QtGui import QFont, QAction
from PyQt6.QtCore import Qt, QTimer
from app.core.db_manager import db_manager
import os


class SalesView(QWidget):
    def __init__(self):
        super().__init__()
        self.setObjectName("SalesView")
        self.receipt_view = None
        self.cart_view = None
        self.sales_data = []
        self.showing_item_analytics = False  # Track visibility state
        self.init_ui()
        QTimer.singleShot(100, self.load_data)

    def init_ui(self):
        self.setStyleSheet("background: #1E90FF;")
        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        layout.setContentsMargins(15, 15, 15, 15)

        # Title
        title = QLabel("📊 Sales Analytics")
        title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("""
            color: #1E3A8A; background: #FFD700; padding: 12px; 
            border-radius: 8px; border: 2px solid #1E3A8A;
        """)
        layout.addWidget(title)

        # Stats Cards
        stats_container = QWidget()
        stats_container.setStyleSheet("background: transparent;")
        stats_layout = QHBoxLayout(stats_container)
        stats_layout.setContentsMargins(0, 0, 0, 0)
        stats_layout.setSpacing(10)

        # Total Sales Card
        total_card = self._create_stat_card("💰 Total Sales", "₱0.00", "#10B981")
        # Transactions Card
        transactions_card = self._create_stat_card("📦 Transactions", "0", "#3B82F6")
        # Average Sale Card
        avg_card = self._create_stat_card("📈 Avg Sale", "₱0.00", "#8B5CF6")

        stats_layout.addWidget(total_card)
        stats_layout.addWidget(transactions_card)
        stats_layout.addWidget(avg_card)
        layout.addWidget(stats_container)

        # Analytics Toggle Button
        toggle_container = QWidget()
        toggle_container.setStyleSheet("background: transparent;")
        toggle_layout = QHBoxLayout(toggle_container)
        toggle_layout.setContentsMargins(0, 5, 0, 5)

        self.btn_toggle_analytics = QPushButton("📈 Show Item Analytics")
        self.btn_toggle_analytics.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        self.btn_toggle_analytics.setFixedHeight(35)
        self.btn_toggle_analytics.setStyleSheet("""
            QPushButton {
                background: #FFD700; 
                color: #1E3A8A; 
                padding: 8px 16px;
                border-radius: 6px; 
                border: 2px solid #1E3A8A;
            }
            QPushButton:hover { 
                background: #FFEC8B; 
            }
            QPushButton:pressed { 
                background: #FBBF24; 
            }
        """)
        self.btn_toggle_analytics.clicked.connect(self.toggle_item_analytics)
        toggle_layout.addWidget(self.btn_toggle_analytics)
        toggle_layout.addStretch()
        layout.addWidget(toggle_container)

        # Sales Progress Section (Hidden by default)
        self.progress_container = QWidget()
        self.progress_container.setStyleSheet("""
            QWidget {
                background: #FFFFFF;
                border-radius: 8px;
                padding: 12px;
                border: 2px solid #FFD700;
            }
        """)
        self.progress_layout = QVBoxLayout(self.progress_container)
        self.progress_layout.setContentsMargins(10, 10, 10, 10)
        self.progress_layout.setSpacing(8)

        progress_title = QLabel("📈 Top Selling Items")
        progress_title.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        progress_title.setStyleSheet("color: #1E3A8A;")
        self.progress_layout.addWidget(progress_title)

        # Progress bars for top items
        self.progress_bars_layout = QVBoxLayout()
        self.progress_bars_layout.setSpacing(6)
        self.progress_layout.addLayout(self.progress_bars_layout)

        # Initially hidden
        self.progress_container.setVisible(False)
        layout.addWidget(self.progress_container)

        # Table
        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["Item", "Price", "Qty", "Subtotal"])

        # Column setup
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)

        self.table.setStyleSheet("""
            QTableWidget {
                background: white; border: 2px solid #1E90FF; border-radius: 6px;
                font-size: 11px; gridline-color: #E2E8F0;
            }
            QHeaderView::section { 
                background: #1E90FF; color: white; padding: 8px; border: none;
                font-weight: bold;
            }
            QTableWidget::item {
                padding: 6px;
                border-bottom: 1px solid #F1F5F9;
            }
        """)
        layout.addWidget(self.table)

        # Buttons - REMOVED Debug and Emergency Reset from main UI
        buttons_container = QWidget()
        buttons_container.setStyleSheet("background: transparent;")
        buttons_layout = QHBoxLayout(buttons_container)
        buttons_layout.setContentsMargins(0, 5, 0, 0)
        buttons_layout.setSpacing(10)

        # Settings dropdown button
        self.btn_settings = QPushButton("⚙️ Settings")
        self.btn_settings.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        self.btn_settings.setFixedHeight(40)
        self.btn_settings.setStyleSheet("""
            QPushButton {
                background: #6B7280; 
                color: white; 
                padding: 8px 16px;
                border-radius: 6px; 
                border: 2px solid #4B5563;
            }
            QPushButton:hover { 
                background: #9CA3AF; 
            }
            QPushButton:pressed { 
                background: #4B5563; 
            }
        """)
        self.btn_settings.clicked.connect(self.show_settings_menu)

        self.btn_refresh = QPushButton("🔄 Refresh")
        self.btn_clear = QPushButton("🗑️ Clear Sales")

        for btn in [self.btn_refresh, self.btn_clear]:
            btn.setFont(QFont("Arial", 11, QFont.Weight.Bold))
            btn.setFixedHeight(40)
            btn.setStyleSheet("""
                QPushButton {
                    background: #FFD700; color: #1E3A8A; padding: 8px 16px;
                    border-radius: 6px; border: 2px solid #1E3A8A;
                }
                QPushButton:hover { background: #FFEC8B; }
                QPushButton:pressed { background: #FBBF24; }
            """)

        self.btn_refresh.clicked.connect(self.load_data)
        self.btn_clear.clicked.connect(self.clear_all)

        buttons_layout.addWidget(self.btn_settings)
        buttons_layout.addWidget(self.btn_refresh)
        buttons_layout.addStretch()
        buttons_layout.addWidget(self.btn_clear)
        layout.addWidget(buttons_container)

    def show_settings_menu(self):
        """Show settings dropdown menu"""
        menu = QMenu(self)
        menu.setStyleSheet("""
            QMenu {
                background: white;
                border: 2px solid #1E90FF;
                border-radius: 6px;
                padding: 5px;
            }
            QMenu::item {
                padding: 8px 16px;
                border-radius: 4px;
                color: #1E3A8A;
            }
            QMenu::item:selected {
                background: #1E90FF;
                color: white;
            }
        """)

        # Debug Database action
        debug_action = QAction("🐛 Debug Database", self)
        debug_action.triggered.connect(self.debug_database)
        menu.addAction(debug_action)

        # Emergency Reset action
        reset_action = QAction("🚨 Emergency Reset", self)
        reset_action.triggered.connect(self.emergency_reset)
        menu.addAction(reset_action)

        # Add Sample Data action
        sample_action = QAction("📊 Add Sample Data", self)
        sample_action.triggered.connect(self.add_sample_data)
        menu.addAction(sample_action)

        # Clean Duplicates action
        clean_action = QAction("🧹 Clean Duplicates", self)
        clean_action.triggered.connect(self.clean_duplicates)
        menu.addAction(clean_action)

        # Show menu below the button
        menu.exec(self.btn_settings.mapToGlobal(self.btn_settings.rect().bottomLeft()))

    def _create_stat_card(self, title, value, color):
        """Create a statistic card with graph-style design"""
        card = QWidget()
        card.setFixedHeight(80)
        card.setStyleSheet(f"""
            QWidget {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 {color}80, stop:1 {color}40);
                border-radius: 8px;
                border: 1px solid {color}60;
            }}
        """)

        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(12, 8, 12, 8)
        card_layout.setSpacing(4)

        title_label = QLabel(title)
        title_label.setFont(QFont("Arial", 9, QFont.Weight.Medium))
        title_label.setStyleSheet("color: #1E3A8A;")

        value_label = QLabel(value)
        value_label.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        value_label.setStyleSheet("color: #1E3A8A;")

        # Progress bar for visual indicator
        progress = QProgressBar()
        progress.setFixedHeight(6)
        progress.setTextVisible(False)
        progress.setStyleSheet(f"""
            QProgressBar {{
                background: {color}30;
                border-radius: 3px;
                border: none;
            }}
            QProgressBar::chunk {{
                background: {color};
                border-radius: 3px;
            }}
        """)
        progress.setValue(75)  # Default value, will be updated

        card_layout.addWidget(title_label)
        card_layout.addWidget(value_label)
        card_layout.addWidget(progress)

        # Store references for updates
        if title == "💰 Total Sales":
            self.total_sales_label = value_label
            self.total_progress = progress
        elif title == "📦 Transactions":
            self.items_sold_label = value_label
            self.items_progress = progress
        elif title == "📈 Avg Sale":
            self.avg_sale_label = value_label
            self.avg_progress = progress

        return card

    def toggle_item_analytics(self):
        """Toggle the visibility of item analytics section"""
        self.showing_item_analytics = not self.showing_item_analytics

        if self.showing_item_analytics:
            self.btn_toggle_analytics.setText("📊 Hide Item Analytics")
            self.progress_container.setVisible(True)
            # Load and update the analytics data
            self._update_progress_bars_from_data()
        else:
            self.btn_toggle_analytics.setText("📈 Show Item Analytics")
            self.progress_container.setVisible(False)

    def load_data(self):
        """Load sales data - COMPLETELY FIXED VERSION (No Duplication)"""
        try:
            # Use the fixed method from db_manager to get proper summary
            summary = db_manager.get_sales_summary()

            total_sales = summary['total_sales']
            transaction_count = summary['transaction_count']
            all_sales = summary['all_sales']

            print(f"📊 Loaded {len(all_sales)} sales records, {transaction_count} transactions")

            self.sales_data.clear()
            self.table.setRowCount(len(all_sales))

            total_items_sold = 0
            self.item_quantities = {}  # Store for analytics

            for i, row in enumerate(all_sales):
                row_dict = dict(row)
                name = row_dict.get('item_name', 'Unknown')
                price_pesos = row_dict.get('price_pesos', 0)
                qty = row_dict.get('quantity', 0)
                receipt_id = row_dict.get('receipt_id')

                # Convert to proper types
                try:
                    price_pesos = float(price_pesos)
                    qty = int(qty)
                except (ValueError, TypeError):
                    price_pesos = 0
                    qty = 0

                subtotal = price_pesos * qty
                total_items_sold += qty

                self.sales_data.append({
                    'name': name,
                    'price': price_pesos,
                    'qty': qty,
                    'subtotal': subtotal,
                    'receipt_id': receipt_id
                })

                # Track item quantities for analytics
                if name not in self.item_quantities:
                    self.item_quantities[name] = 0
                self.item_quantities[name] += qty

                # Set table items
                self.table.setItem(i, 0, QTableWidgetItem(str(name)))
                self.table.setItem(i, 1, QTableWidgetItem(f"₱{price_pesos:.2f}"))
                self.table.setItem(i, 2, QTableWidgetItem(str(qty)))
                self.table.setItem(i, 3, QTableWidgetItem(f"₱{subtotal:.2f}"))

            print(f"💰 Total Sales: ₱{total_sales:.2f}")
            print(f"📦 Transactions: {transaction_count}")
            print(f"🛍️ Total Items Sold: {total_items_sold}")

            # Update stats cards
            self._update_stat_cards(total_sales, transaction_count, total_items_sold)

            # Update progress bars if analytics are visible
            if self.showing_item_analytics:
                self._update_progress_bars_from_data()

        except Exception as e:
            print(f"❌ Sales load error: {e}")
            import traceback
            traceback.print_exc()

    def _update_stat_cards(self, total_sales, transaction_count, total_items_sold):
        """Update the statistic cards with current data - FIXED VERSION"""
        # Update labels
        self.total_sales_label.setText(f"₱{total_sales:.2f}")
        self.items_sold_label.setText(str(transaction_count))

        # Calculate average sale per transaction (not per item)
        avg_sale = total_sales / transaction_count if transaction_count > 0 else 0
        self.avg_sale_label.setText(f"₱{avg_sale:.2f}")

        print(f"📊 Stats Updated: Total=₱{total_sales:.2f}, Transactions={transaction_count}, Avg=₱{avg_sale:.2f}")

        # Update progress bars (scaled for visual effect)
        max_total = max(total_sales, 1000) or 1
        total_percent = min(int((total_sales / max_total) * 100), 100)
        self.total_progress.setValue(total_percent)

        max_transactions = max(transaction_count, 10) or 1
        transaction_percent = min(int((transaction_count / max_transactions) * 100), 100)
        self.items_progress.setValue(transaction_percent)

        max_avg = max(avg_sale, 100) or 1
        avg_percent = min(int((avg_sale / max_avg) * 100), 100)
        self.avg_progress.setValue(avg_percent)

    def _update_progress_bars_from_data(self):
        """Update progress bars using the stored item quantities"""
        if hasattr(self, 'item_quantities'):
            self._update_progress_bars(self.item_quantities)

    def _update_progress_bars(self, item_quantities):
        """Update progress bars for top selling items"""
        # Clear existing progress bars
        for i in reversed(range(self.progress_bars_layout.count())):
            widget = self.progress_bars_layout.itemAt(i).widget()
            if widget:
                widget.deleteLater()

        if not item_quantities:
            # Show empty state
            empty_label = QLabel("No sales data yet. Start selling to see analytics!")
            empty_label.setFont(QFont("Arial", 10))
            empty_label.setStyleSheet("color: #6B7280; text-align: center; padding: 20px;")
            empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.progress_bars_layout.addWidget(empty_label)
            return

        # Get top 5 items by quantity
        top_items = sorted(item_quantities.items(), key=lambda x: x[1], reverse=True)[:5]
        max_quantity = max(item_quantities.values()) or 1  # Avoid division by zero

        for item_name, quantity in top_items:
            item_widget = QWidget()
            item_widget.setStyleSheet("background: transparent;")
            item_layout = QHBoxLayout(item_widget)
            item_layout.setContentsMargins(0, 0, 0, 0)
            item_layout.setSpacing(8)

            # Item name
            name_label = QLabel(f"• {item_name}")
            name_label.setFont(QFont("Arial", 9))
            name_label.setStyleSheet("color: #374151;")
            name_label.setFixedWidth(120)

            # Progress bar
            progress = QProgressBar()
            progress.setFixedHeight(12)
            progress.setMaximum(100)
            progress.setValue(int((quantity / max_quantity) * 100))
            progress.setTextVisible(False)
            progress.setStyleSheet("""
                QProgressBar {
                    background: #E5E7EB;
                    border-radius: 6px;
                    border: none;
                }
                QProgressBar::chunk {
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                        stop:0 #10B981, stop:1 #34D399);
                    border-radius: 6px;
                }
            """)

            # Quantity label
            qty_label = QLabel(str(quantity))
            qty_label.setFont(QFont("Arial", 9, QFont.Weight.Bold))
            qty_label.setStyleSheet("color: #059669; min-width: 30px;")
            qty_label.setAlignment(Qt.AlignmentFlag.AlignRight)

            item_layout.addWidget(name_label)
            item_layout.addWidget(progress)
            item_layout.addWidget(qty_label)

            self.progress_bars_layout.addWidget(item_widget)

    def add_sale(self, item_id, name, price_pesos, quantity=1, receipt_id=None):
        """Add sale record for a single item - FIXED VERSION"""
        try:
            # Use db_manager's add_sale which has duplicate prevention
            success = db_manager.add_sale(item_id, name, price_pesos, quantity, receipt_id)
            if success:
                # Refresh UI
                QTimer.singleShot(50, self.load_data)
            return success

        except Exception as e:
            print(f"❌ Add sale error: {e}")
            return False

    def add_bulk_sales(self, cart_items, receipt_id=None):
        """Add multiple sales records from cart items - USE DB_MANAGER VERSION"""
        try:
            # Use db_manager's method which has duplicate prevention
            success = db_manager.add_bulk_sales(cart_items, receipt_id)
            if success:
                # Refresh UI
                QTimer.singleShot(50, self.load_data)
            return success

        except Exception as e:
            print(f"❌ Bulk sales error: {e}")
            import traceback
            traceback.print_exc()
            return False

    def clear_all(self):
        """Clear all sales records"""
        reply = QMessageBox.question(
            self, "Clear Sales", "Clear all sales records?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            try:
                db_manager.execute_query("DELETE FROM sales")
                self.table.setRowCount(0)
                self.sales_data.clear()
                self.load_data()
                if self.showing_item_analytics:
                    self.toggle_item_analytics()
                QMessageBox.information(self, "Cleared", "Sales records cleared!")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Clear failed: {str(e)}")

    def set_receipt_view(self, receipt_view):
        """Connect receipt view"""
        self.receipt_view = receipt_view
        print("✅ ReceiptView connected to SalesView")

    def debug_database(self):
        """Debug method to check database structure and data"""
        try:
            db_manager.debug_database_state()
            QMessageBox.information(self, "Debug Complete", "Check console for database debug information!")
        except Exception as e:
            QMessageBox.critical(self, "Debug Error", f"Debug failed: {str(e)}")

    def emergency_reset(self):
        """Emergency database reset"""
        try:
            reply = QMessageBox.question(
                self,
                "EMERGENCY RESET",
                "⚠️ WARNING: This will DELETE ALL DATA and reset the database!\n\n"
                "This cannot be undone. Continue?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )

            if reply == QMessageBox.StandardButton.Yes:
                # Use db_manager's method
                db_manager.emergency_cleanup()

                # Delete and recreate database
                if os.path.exists('app.db'):
                    os.remove('app.db')
                    print("🗑️ Database file deleted")

                # Reinitialize database
                db_manager._init_db()

                QMessageBox.information(self, "Reset Complete", "Database has been completely reset!")
                self.load_data()

        except Exception as e:
            QMessageBox.critical(self, "Reset Error", f"Error: {str(e)}")

    def clean_duplicates(self):
        """Clean duplicate sales records"""
        try:
            reply = QMessageBox.question(
                self,
                "Clean Duplicates",
                "This will remove duplicate sales records. Continue?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )

            if reply == QMessageBox.StandardButton.Yes:
                db_manager.emergency_cleanup()
                self.load_data()
                QMessageBox.information(self, "Clean Complete", "Duplicate sales records have been removed!")

        except Exception as e:
            QMessageBox.critical(self, "Clean Error", f"Error: {str(e)}")

    def add_sample_data(self):
        """Add sample sales data for testing"""
        try:
            sample_sales = [
                (1, "Coffee", 150.00, 2, "REC-001"),
                (2, "Sandwich", 75.00, 1, "REC-001"),
                (3, "Coffee", 150.00, 1, "REC-002"),
                (4, "Cake", 120.00, 3, "REC-003"),
            ]

            for item_id, name, price_pesos, quantity, receipt_id in sample_sales:
                db_manager.add_sale(item_id, name, price_pesos, quantity, receipt_id)

            print("✅ Sample data added")
            self.load_data()
            QMessageBox.information(self, "Sample Data", "Sample sales data has been added!")

        except Exception as e:
            QMessageBox.critical(self, "Sample Data Error", f"Error: {str(e)}")

    def check_connection(self):
        """Check if receipt view is properly connected"""
        if self.receipt_view:
            print("✅ ReceiptView is connected to SalesView")
        else:
            print("❌ ReceiptView is NOT connected to SalesView")