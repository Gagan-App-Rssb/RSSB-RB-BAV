# 📦 StockPro — Inventory & Stock Management System

A complete, production-ready inventory management system built with Python Streamlit.

## ✨ Features

| Module | Description |
|---|---|
| 🔐 Authentication | Login, role-based access (Admin/User), password hashing |
| 📊 Dashboard | KPI cards, purchase/sales trends, stock value charts |
| 📦 Materials | Full CRUD — add, edit, delete, search, filter materials |
| 🔄 Transactions | Purchase, Sale, Adjustment with live stock validation |
| 📋 Stock Balance | Live stock ledger with low-stock alerts |
| ⬆️ Excel Upload | Bulk import materials & transactions via Excel |
| 📈 Reports | Stock, Purchase, Sales, Transaction reports with export |
| 👥 User Management | Add/edit/disable users, reset passwords (Admin only) |
| 📝 Audit Logs | Full activity trail for all system actions |

## 🚀 Quick Start

### Prerequisites
- Python 3.8+

### Local Setup

```bash
# 1. Clone the repository
git clone https://github.com/YOUR_USERNAME/stockpro-inventory.git
cd stockpro-inventory

# 2. Create a virtual environment (recommended)
python -m venv venv
source venv/bin/activate      # Linux/Mac
venv\Scripts\activate         # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the app
streamlit run app.py
```

Open your browser at: **http://localhost:8501**

### Default Login
| Field | Value |
|---|---|
| Username | `admin` |
| Password | `admin123` |

> ⚠️ Change the admin password immediately after first login!

---

## 🌐 Deploy on Streamlit Cloud

1. Push this repository to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Click **New app**
4. Select your repository and set:
   - **Branch:** `main`
   - **Main file path:** `app.py`
5. Click **Deploy!**

> **Note:** Streamlit Cloud uses ephemeral storage — the SQLite database resets on each deployment. For persistent data, consider upgrading to a hosted PostgreSQL (e.g. Supabase free tier).

---

## 📁 Project Structure

```
stockpro-inventory/
├── app.py              # Main Streamlit application & page router
├── database.py         # SQLite setup, all DB helpers
├── styles.py           # CSS/HTML design injection
├── exports.py          # Excel/CSV export utilities
├── requirements.txt    # Python dependencies
├── .gitignore
├── .streamlit/
│   └── config.toml     # Streamlit theme & server settings
└── README.md
```

---

## 🔑 Role Permissions

| Feature | Admin | User |
|---|:---:|:---:|
| View Dashboard | ✅ | ✅ |
| View Materials | ✅ | ✅ |
| Add/Edit/Delete Materials | ✅ | ❌ |
| Create Transactions | ✅ | ✅ |
| Delete Transactions | ✅ | ❌ |
| Upload Excel | ✅ | ❌ |
| View Reports | ✅ | ✅ |
| Export Data | ✅ | ✅ |
| User Management | ✅ | ❌ |
| Audit Logs | ✅ | ❌ |

---

## 🛠 Technology Stack

- **Frontend:** Streamlit 1.31 + Custom HTML/CSS
- **Charts:** Plotly Express
- **Database:** SQLite (auto-created)
- **Auth:** bcrypt password hashing
- **Excel I/O:** openpyxl, xlrd, pandas

---

## 📝 License

MIT License — free to use and modify.
