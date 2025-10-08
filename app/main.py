import sys
from PyQt6.QtWidgets import QApplication
from app.shell.main_window import MainWindow
from app.features.items.view import build_items_view
from app.features.items.Preview import Preview_main
from app.features.items.Sales import SalesView
from app.features.items.Receipt import ReceiptView


def main():
    app = QApplication(sys.argv)
    try:
        with open("app/core/styles.qss", "r", encoding="utf-8") as f:
            app.setStyleSheet(f.read())
    except FileNotFoundError:
        pass
    win = MainWindow()

    # Create views in correct order
    sales_view = SalesView()
    receipt_view = ReceiptView(sales_view)  # Pass sales_view to constructor

    # Connect views properly - TWO-WAY CONNECTION
    sales_view.set_receipt_view(receipt_view)  # Use the proper method
    receipt_view.sales_view = sales_view  # Ensure back-reference

    print("✅ Views connected:")
    print(f"   SalesView: {sales_view}")
    print(f"   ReceiptView: {receipt_view}")
    print(f"   SalesView.receipt_view: {sales_view.receipt_view}")
    print(f"   ReceiptView.sales_view: {receipt_view.sales_view}")

    def create_preview():
        preview = Preview_main(sales_view)
        # Ensure receipt view is connected to the ItemsView inside Preview
        if hasattr(preview, 'set_receipt_view'):
            preview.set_receipt_view(receipt_view)
            print("✅ ReceiptView connected to Preview via set_receipt_view")

        # Also connect sales_view to preview if needed
        if hasattr(preview, 'set_sales_view'):
            preview.set_sales_view(sales_view)
            print("✅ SalesView connected to Preview")
        return preview

    # Add features with proper access levels
    win.add_feature("Dashboard - admin", build_items_view)
    win.add_feature("Preview - user", create_preview)
    win.add_feature("Sale - admin", lambda: sales_view)
    win.add_feature("Receipt - admin", lambda: receipt_view)

    # TEST CONNECTION IMMEDIATELY
    print("\n🧪 TESTING CONNECTIONS:")
    sales_view.check_connection()



    win.resize(1200, 700)
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()