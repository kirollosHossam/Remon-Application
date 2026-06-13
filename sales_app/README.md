# 🚀 Professional Sales Application

A modern, web-based sales application for Windows featuring admin panel, invoice creation with payment tracking, and PDF export capabilities.

## ✨ Features

### Admin Panel
- ✅ Add and manage inventory items (name, price per kg)
- ✅ Add and manage customers with contact information
- ✅ View and update customer balances
- ✅ Customer insights dashboard with:
  - Total orders count
  - Total amount spent
  - Total payments made
  - Current balance
  - Recent invoice history

### Invoice Creation
- ✅ Customer selection with balance display
- ✅ Dynamic item addition with quantity input
- ✅ Automatic calculations:
  - Previous balance display
  - Items subtotal
  - Grand total (balance + items)
  - Payment amount input
  - New balance calculation
- ✅ Professional PDF invoice generation
- ✅ Real-time invoice preview

### Design
- 🎨 Modern dark-themed UI with vibrant gradients
- ✨ Smooth animations and transitions
- 📱 Responsive design
- 🌟 Glassmorphic effects

## 📋 Requirements

- Python 3.8 or higher
- pip (Python package manager)

## 🛠️ Installation

1. **Navigate to the project directory:**
   ```powershell
   cd "c:\Projects\Remon Project\sales_app"
   ```

2. **Install Python dependencies:**
   ```powershell
   pip install -r requirements.txt
   ```

## 🚀 Running the Application

1. **Start the Flask server:**
   ```powershell
   python app.py
   ```

2. **Access the application:**
   - **Invoice Page:** http://localhost:5000/
   - **Admin Panel:** http://localhost:5000/admin

3. **To stop the server:**
   - Press `Ctrl+C` in the terminal

## 📖 Usage Guide

### Step 1: Set Up Items and Customers (Admin Panel)

1. Go to **Admin Panel** (http://localhost:5000/admin)
2. Navigate to **Items** tab
3. Add items with their names and prices per kg
4. Navigate to **Customers** tab
5. Add customers with their details and initial balance (if any)

### Step 2: Create an Invoice

1. Go to **Invoice Page** (http://localhost:5000/)
2. Select a customer from the dropdown
3. The previous balance will automatically be displayed (if applicable)
4. Add items:
   - Select an item
   - Enter quantity in kg
   - Click "Add Item"
5. Enter payment amount
6. Review the calculated new balance
7. Click "Create Invoice"
8. Download PDF if needed

### Step 3: View Customer Insights

1. Go to **Admin Panel** → **Insights** tab
2. Select a customer
3. View statistics and recent invoices

### Step 4: Manage Payments & Inventory

1. **Record a Payment**:
   - Go to **Admin Panel** → **Customers** tab
   - Find customer and click **Pay**
   - Enter amount and optional notes
   - Balance will update immediately

2. **Edit Items**:
   - Go to **Admin Panel** → **Items** tab
   - Click **Edit** next to an item
   - Update price as needed

3. **Delete Items**:
   - Go to **Admin Panel** → **Items** tab
   - Click **Delete** next to an item
   - Confirm deletion
   - *Note: Items used in existing invoices cannot be deleted*

## 🌍 Arabic Support
The application now supports Arabic text in PDF invoices. To ensure proper rendering, the system uses the Arial font (standard on Windows).

## 🧮 Balance Calculation Example

```
Previous Balance:    1,000 EGP
Items Total:         2,000 EGP
─────────────────────────────
Grand Total:         3,000 EGP
Payment Received:      500 EGP
─────────────────────────────
New Balance:         2,500 EGP
```

The customer's balance is automatically updated after each invoice. Payments recorded separately also update the balance immediately.

## 📁 Project Structure

```
sales_app/
├── app.py                  # Flask application entry point
├── models.py              # Database models
├── routes.py              # API endpoints
├── pdf_generator.py       # PDF invoice generator
├── requirements.txt       # Python dependencies
├── sales.db              # SQLite database (created automatically)
├── static/
│   ├── css/
│   │   └── styles.css    # Modern design system
│   └── js/
│       ├── admin.js      # Admin panel functionality
│       └── invoice.js    # Invoice page functionality
└── templates/
    ├── admin.html        # Admin panel HTML
    └── invoice.html      # Invoice page HTML
```

## 🔧 Technologies Used

- **Backend:** Flask (Python)
- **Database:** SQLite
- **PDF Generation:** ReportLab
- **Frontend:** HTML5, CSS3, JavaScript (Vanilla)
- **Design:** Modern CSS with custom variables and animations

## 💡 Tips

- **First time setup:** Start by adding items and customers through the admin panel
- **Balance management:** Update customer balances manually in the admin panel if needed
- **PDF invoices:** PDFs are generated with professional formatting including all financial details
- **Customer insights:** Track order history and payment trends for each customer

## 🐛 Troubleshooting

### Port already in use
If you get an error that port 5000 is already in use, either:
- Stop the other application using port 5000
- Or modify `app.py` to use a different port

### Database issues
If you encounter database errors, delete the `sales.db` file and restart. The database will be recreated automatically.

## 📝 License

This project is provided as-is for your use.

---

**Made with ❤️ for Professional Sales Management**
