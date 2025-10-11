Food Service POS System
A modern, feature-rich Point of Sale (POS) system designed for food service businesses. Built with Python and PyQt6, this system provides comprehensive inventory management, sales processing, and receipt generation capabilities.

✨ Features
🏪 Core Functionality
Product Catalog - Browse and search menu items with real-time inventory

 - Shopping Cart - Add, remove, and manage items with quantity controls

 - Sales Processing - Complete transactions with automatic calculations

 - Receipt Generation - Professional receipts with tax computation (12% VAT)

 - Inventory Management - Real-time stock tracking and automatic updates

🎨 User Experience
 - Modern UI - Clean, intuitive interface with color-coded stock status

 - Real-time Updates - Live inventory monitoring with auto-refresh

 - Search & Filter - Quick product search with debounced input

 - Responsive Design - Optimized for various screen sizes

📊 Business Tools
 - Sales Analytics - Track total sales and transaction counts

 - Receipt History - Complete transaction records with searchable history

 - Stock Alerts - Visual warnings for low inventory

 - Bulk Operations - Efficient processing of multiple items

🚀 Quick Start
Prerequisites
Python 3.8 or higher

PyQt6 library

# native-app-boilerplate

## Running the app

### creating virtual environment
```
python3 -m venv venv
```
or
```
python -m venv venv
```
### Activate virtual environment
For windows
```
.\venv\Scripts\activate
```
For mac or linux
```
source venv/bin/activate
```

### Install Dependencies
```
pip install -r requirements.txt
```

### Running the App
```
python -m app.main
```
<th><span><food-service-pos/
├── app/
│   ├── core/
│   │   └── db_manager.py          # Database management
│   ├── views/
│   │   ├── ItemsView.py           # Product catalog
│   │   ├── CartView.py            # Shopping cart
│   │   ├── SalesView.py           # Sales processing
│   │   └── ReceiptView.py         # Receipt system
│   └── main.py                    # Application entry point
├── app.db                         # SQLite database (auto-created)
└── README.md></span></th>



📖 User Guide
Adding Products
1. The system automatically creates a database on first run
2. Use the built-in methods to add products:
db_manager.add_item("Pizza Margherita", 299.00, 50)
db_manager.add_item("Burger Deluxe", 189.00, 30)

Making a Sale
 1. Browse Products - View available items in the main catalog
 2. Add to Cart - Click "ADD TO CART" for desired items
 3. Review Order - Check items and quantities in the cart
 4. Checkout - Process payment and generate receipt
 5. Automatic Updates - Stock levels update in real-time

Managing Inventory
- Green Stock - Healthy inventory (6+ items)
- Orange Stock - Low inventory (1-5 items)
- Red Stock - Out of stock (0 items)

Accessing Reports
-View sales summary in the Sales section
-Access receipt history via the Receipt system
-Track transaction counts and revenue

🗃️ Database Schema
The system uses SQLite with three main tables:
<table><thead><tr><th><span>Column</span></th><th><span>Type</span></th><th><span>Description</span></th></tr></thead><tbody><tr><td><span>id</span></td><td><span>INTEGER</span></td><td><span>Primary key</span></td></tr><tr><td><span>item_id</span></td><td><span>INTEGER</span></td><td><span>Foreign key to items</span></td></tr><tr><td><span>item_name</span></td><td><span>TEXT</span></td><td><span>Product name at time of sale</span></td></tr><tr><td><span>price_pesos</span></td><td><span>REAL</span></td><td><span>Price at time of sale</span></td></tr><tr><td><span>quantity</span></td><td><span>INTEGER</span></td><td><span>Quantity sold</span></td></tr><tr><td><span>receipt_id</span></td><td><span>TEXT</span></td><td><span>Linked receipt number</span></td></tr><tr><td><span>created_at</span></td><td><span>TIMESTAMP</span></td><td><span>Sale timestamp</span></td></tr></tbody></table>

Sales Table

<table><thead><tr><th><span>Column</span></th><th><span>Type</span></th><th><span>Description</span></th></tr></thead><tbody><tr><td><span>id</span></td><td><span>INTEGER</span></td><td><span>Primary key</span></td></tr><tr><td><span>item_id</span></td><td><span>INTEGER</span></td><td><span>Foreign key to items</span></td></tr><tr><td><span>item_name</span></td><td><span>TEXT</span></td><td><span>Product name at time of sale</span></td></tr><tr><td><span>price_pesos</span></td><td><span>REAL</span></td><td><span>Price at time of sale</span></td></tr><tr><td><span>quantity</span></td><td><span>INTEGER</span></td><td><span>Quantity sold</span></td></tr><tr><td><span>receipt_id</span></td><td><span>TEXT</span></td><td><span>Linked receipt number</span></td></tr><tr><td><span>created_at</span></td><td><span>TIMESTAMP</span></td><td><span>Sale timestamp</span></td></tr></tbody></table>

Receipt History Table

<table><thead><tr><th><span>Column</span></th><th><span>Type</span></th><th><span>Description</span></th></tr></thead><tbody><tr><td><span>id</span></td><td><span>INTEGER</span></td><td><span>Primary key</span></td></tr><tr><td><span>receipt_number</span></td><td><span>TEXT</span></td><td><span>Unique receipt ID</span></td></tr><tr><td><span>receipt_data</span></td><td><span>TEXT</span></td><td><span>Formatted receipt text</span></td></tr><tr><td><span>total_amount</span></td><td><span>REAL</span></td><td><span>Total transaction amount</span></td></tr><tr><td><span>item_count</span></td><td><span>INTEGER</span></td><td><span>Number of items sold</span></td></tr><tr><td><span>created_at</span></td><td><span>TIMESTAMP</span></td><td><span>Receipt creation time</span></td></tr></tbody></table>

🎯 Key Components
ItemsView
- Displays product catalog with search functionality
- Real-time stock level indicators
- Add to cart integration
- Auto-refresh every 10 seconds

CartView
= Shopping cart management
= Quantity adjustments
= Total calculations with tax
= Checkout processing

ReceiptView
- Receipt generation and formatting
- Transaction history
- Stock update after purchases
- Receipt number tracking

SalesView
- Sales data aggregation
- Transaction analytics

Revenue reporting
💰 Pricing & Taxes
- Currency: Philippine Peso (₱)
- Tax Rate: 12% VAT

Calculations:
 - Subtotal = Sum of all item prices × quantities
 - Tax = Subtotal × 0.12
 - Total = Subtotal + Tax

🔮 Future Roadmap
Planned Enhancements
 - User authentication and roles
 - Barcode scanning integration
 - Advanced reporting dashboard
 - Supplier management

 Feature Requests
We welcome feature suggestions! Please submit through our issue tracker.

📄 License
This project is licensed for educational and commercial use. See LICENSE file for details.
