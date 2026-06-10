"""
app.py — Main Streamlit entry point for StockPro Inventory System.
Run:  streamlit run app.py
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, date, timedelta
import io

# ── Local modules ─────────────────────────────
import database as db
import styles
from exports import (
    df_to_excel_bytes, df_to_csv_bytes,
    make_material_template, make_transaction_template,
    build_stock_report
)

# ── Page config (must be first Streamlit call) ─
st.set_page_config(
    page_title="StockPro – Inventory Management",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Init DB & inject CSS ───────────────────────
db.init_db()
styles.inject_css()


# ─────────────────────────────────────────────────────────────────────────────
#  SESSION STATE HELPERS
# ─────────────────────────────────────────────────────────────────────────────
def is_logged_in() -> bool:
    return st.session_state.get("logged_in", False)


def current_user() -> str:
    return st.session_state.get("username", "")


def current_role() -> str:
    return st.session_state.get("role", "user")


def is_admin() -> bool:
    return current_role() == "admin"


# ─────────────────────────────────────────────────────────────────────────────
#  LOGIN PAGE
# ─────────────────────────────────────────────────────────────────────────────
def show_login():
    st.markdown("""
    <div style='display:flex;justify-content:center;align-items:center;padding-top:4rem;'>
        <div style='background:#fff;border-radius:14px;padding:2.5rem;width:420px;
                    box-shadow:0 8px 30px rgba(0,0,0,0.1);border:1px solid #E2E8F0;'>
            <div style='text-align:center;margin-bottom:2rem;'>
                <div style='font-size:3rem;'>📦</div>
                <div style='font-size:1.4rem;font-weight:700;color:#1E293B;margin-top:0.4rem;'>
                    StockPro
                </div>
                <div style='font-size:0.8rem;color:#64748B;margin-top:0.25rem;'>
                    Inventory & Stock Management System
                </div>
            </div>
    """, unsafe_allow_html=True)

    with st.form("login_form"):
        username = st.text_input("Username", placeholder="Enter username")
        password = st.text_input("Password", type="password", placeholder="Enter password")
        submitted = st.form_submit_button("Sign In", use_container_width=True)

    st.markdown("""
            <div style='text-align:center;margin-top:1.5rem;font-size:0.75rem;color:#94A3B8;'>
                Default: admin / admin123
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    if submitted:
        if not username or not password:
            st.error("Please enter both username and password.")
            return
        user = db.verify_user(username.strip(), password)
        if user:
            st.session_state["logged_in"] = True
            st.session_state["username"]  = user["username"]
            st.session_state["role"]      = user["role"]
            st.session_state["full_name"] = user.get("full_name", user["username"])
            db.log_action(user["username"], "Login", "Successful login")
            st.success(f"Welcome back, {user.get('full_name', user['username'])}!")
            st.rerun()
        else:
            st.error("Invalid username or password.")


# ─────────────────────────────────────────────────────────────────────────────
#  SIDEBAR NAVIGATION
# ─────────────────────────────────────────────────────────────────────────────
MENU_ALL = [
    ("📊", "Dashboard"),
    ("📦", "Materials"),
    ("🔄", "Transactions"),
    ("📋", "Stock Balance"),
    ("⬆️", "Upload Excel"),
    ("📈", "Reports"),
    ("👥", "User Management"),
    ("📝", "Audit Logs"),
    ("🚪", "Logout"),
]

MENU_USER = [
    ("📊", "Dashboard"),
    ("📦", "Materials"),
    ("🔄", "Transactions"),
    ("📋", "Stock Balance"),
    ("📈", "Reports"),
    ("🚪", "Logout"),
]


def render_sidebar() -> str:
    styles.sidebar_brand()
    styles.sidebar_user_strip(current_user(), current_role())

    menu_items = MENU_ALL if is_admin() else MENU_USER
    labels = [f"{icon}  {name}" for icon, name in menu_items]

    st.sidebar.markdown("<hr style='border-color:rgba(255,255,255,0.1);margin:0 0 0.75rem;'>",
                        unsafe_allow_html=True)

    selected = st.sidebar.radio(
        "Navigation",
        labels,
        label_visibility="collapsed"
    )

    # Extract page name (strip icon prefix)
    page = selected.split("  ", 1)[-1].strip()
    return page


# ─────────────────────────────────────────────────────────────────────────────
#  DASHBOARD
# ─────────────────────────────────────────────────────────────────────────────
def page_dashboard():
    styles.page_header("📊", "Dashboard", "Real-time inventory overview")

    stock_df = db.get_stock_ledger()
    txn_df   = db.get_all_transactions()

    # ── KPI row ──────────────────────────────────
    col1, col2, col3 = st.columns(3)
    total_materials  = len(stock_df) if not stock_df.empty else 0
    total_qty        = stock_df["current_stock"].sum()  if not stock_df.empty else 0
    total_stock_val  = stock_df["stock_value"].sum()    if not stock_df.empty else 0
    low_stock_count  = int(stock_df["low_stock"].sum()) if not stock_df.empty else 0

    if not txn_df.empty:
        total_purchase = txn_df[txn_df["txn_type"] == "Purchase"]["total_amount"].sum()
        total_sales    = txn_df[txn_df["txn_type"] == "Sale"]["total_amount"].sum()
    else:
        total_purchase = total_sales = 0

    with col1:
        st.metric("Total Materials",    total_materials)
        st.metric("Total Purchase Value", f"₹{total_purchase:,.0f}")
    with col2:
        st.metric("Current Stock Qty",  f"{total_qty:,.0f}")
        st.metric("Total Sales Value",  f"₹{total_sales:,.0f}")
    with col3:
        st.metric("Stock Value",        f"₹{total_stock_val:,.0f}")
        st.metric("Low Stock Items",    low_stock_count)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Charts ───────────────────────────────────
    if not txn_df.empty and "txn_date" in txn_df.columns:
        txn_df["txn_date"] = pd.to_datetime(txn_df["txn_date"], errors="coerce")
        txn_df["month"]    = txn_df["txn_date"].dt.to_period("M").astype(str)

        monthly = txn_df.groupby(["month", "txn_type"])["total_amount"].sum().reset_index()

        col_l, col_r = st.columns(2)

        with col_l:
            purch = monthly[monthly["txn_type"] == "Purchase"]
            if not purch.empty:
                fig = px.bar(purch, x="month", y="total_amount",
                             title="Monthly Purchase Trend",
                             labels={"total_amount": "Amount (₹)", "month": "Month"},
                             color_discrete_sequence=["#3B82F6"])
                fig.update_layout(
                    plot_bgcolor="white", paper_bgcolor="white",
                    title_font_size=14, title_font_color="#1E293B",
                    margin=dict(t=40, b=20, l=10, r=10), height=300
                )
                st.plotly_chart(fig, use_container_width=True)

        with col_r:
            sales = monthly[monthly["txn_type"] == "Sale"]
            if not sales.empty:
                fig = px.bar(sales, x="month", y="total_amount",
                             title="Monthly Sales Trend",
                             labels={"total_amount": "Amount (₹)", "month": "Month"},
                             color_discrete_sequence=["#10B981"])
                fig.update_layout(
                    plot_bgcolor="white", paper_bgcolor="white",
                    title_font_size=14, title_font_color="#1E293B",
                    margin=dict(t=40, b=20, l=10, r=10), height=300
                )
                st.plotly_chart(fig, use_container_width=True)

    # ── Stock Value by category ───────────────────
    if not stock_df.empty:
        st.markdown("### Stock Value by Material (Top 10)")
        top10 = stock_df.nlargest(10, "stock_value")[["material_name", "stock_value"]]
        fig   = px.bar(top10, x="stock_value", y="material_name", orientation="h",
                       labels={"stock_value": "Value (₹)", "material_name": ""},
                       color="stock_value", color_continuous_scale="Blues")
        fig.update_layout(
            plot_bgcolor="white", paper_bgcolor="white",
            margin=dict(t=20, b=20, l=10, r=10), height=350,
            showlegend=False, coloraxis_showscale=False
        )
        st.plotly_chart(fig, use_container_width=True)

    # ── Recent transactions ───────────────────────
    if not txn_df.empty:
        st.markdown("### Recent Transactions (Last 10)")
        recent = txn_df.head(10)[
            ["txn_date", "material_code", "txn_type", "quantity", "unit_price", "total_amount", "created_by"]
        ].rename(columns={
            "txn_date": "Date", "material_code": "Code", "txn_type": "Type",
            "quantity": "Qty", "unit_price": "Unit Price", "total_amount": "Total",
            "created_by": "By"
        })
        st.dataframe(recent, use_container_width=True, hide_index=True)
    else:
        st.info("No transactions yet. Add some transactions to see data here.")


# ─────────────────────────────────────────────────────────────────────────────
#  MATERIALS PAGE
# ─────────────────────────────────────────────────────────────────────────────
def page_materials():
    styles.page_header("📦", "Material Master", "Manage your product / material catalogue")

    tabs = st.tabs(["📋 Material List", "➕ Add Material", "✏️ Edit / Delete"])

    # ── Tab 1: List ───────────────────────────────
    with tabs[0]:
        mat_df = db.get_all_materials()
        if mat_df.empty:
            st.info("No materials found. Add your first material in the 'Add Material' tab.")
        else:
            c1, c2, c3 = st.columns([2, 2, 1])
            with c1:
                search = st.text_input("🔍 Search", placeholder="Code or Name...")
            with c2:
                cats = ["All"] + sorted(mat_df["category"].dropna().unique().tolist())
                cat_filter = st.selectbox("Category", cats)
            with c3:
                active_filter = st.selectbox("Status", ["All", "Active", "Inactive"])

            df_show = mat_df.copy()
            if search:
                mask = (
                    df_show["material_code"].str.contains(search, case=False, na=False) |
                    df_show["material_name"].str.contains(search, case=False, na=False)
                )
                df_show = df_show[mask]
            if cat_filter != "All":
                df_show = df_show[df_show["category"] == cat_filter]
            if active_filter == "Active":
                df_show = df_show[df_show["is_active"] == 1]
            elif active_filter == "Inactive":
                df_show = df_show[df_show["is_active"] == 0]

            st.markdown(f"**{len(df_show)}** materials found")
            display_cols = ["id", "material_code", "material_name", "category", "unit",
                            "opening_stock", "purchase_price", "selling_price",
                            "reorder_level", "is_active"]
            st.dataframe(df_show[display_cols], use_container_width=True, hide_index=True)

            col_dl1, col_dl2 = st.columns(2)
            with col_dl1:
                st.download_button("⬇️ Download Excel", df_to_excel_bytes(df_show[display_cols]),
                                   "materials.xlsx",
                                   "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
            with col_dl2:
                st.download_button("⬇️ Download CSV", df_to_csv_bytes(df_show[display_cols]),
                                   "materials.csv", "text/csv")

    # ── Tab 2: Add ────────────────────────────────
    with tabs[1]:
        if not is_admin():
            st.warning("Admin access required to add materials.")
            return

        with st.form("add_material_form", clear_on_submit=True):
            st.markdown("#### New Material")
            c1, c2 = st.columns(2)
            with c1:
                code  = st.text_input("Material Code *", placeholder="MAT001")
                name  = st.text_input("Material Name *", placeholder="Item Name")
                cat   = st.text_input("Category", placeholder="e.g. Electronics")
                unit  = st.text_input("Unit", placeholder="PCS / KG / LTR")
            with c2:
                opening   = st.number_input("Opening Stock", min_value=0.0, value=0.0, step=1.0)
                purch_p   = st.number_input("Purchase Price (₹)", min_value=0.0, value=0.0, step=0.01)
                sell_p    = st.number_input("Selling Price (₹)",  min_value=0.0, value=0.0, step=0.01)
                reorder   = st.number_input("Reorder Level",      min_value=0.0, value=0.0, step=1.0)
                is_active = st.selectbox("Status", ["Active", "Inactive"])

            submitted = st.form_submit_button("💾 Save Material", use_container_width=True)

        if submitted:
            if not code or not name:
                st.error("Material Code and Name are required.")
            else:
                # Check duplicate
                existing = db.get_material_by_code(code.strip().upper())
                if existing:
                    st.error(f"Material Code '{code}' already exists.")
                else:
                    db.upsert_material({
                        "material_code":  code.strip().upper(),
                        "material_name":  name.strip(),
                        "category":       cat.strip(),
                        "unit":           unit.strip(),
                        "opening_stock":  opening,
                        "purchase_price": purch_p,
                        "selling_price":  sell_p,
                        "reorder_level":  reorder,
                        "is_active":      1 if is_active == "Active" else 0
                    }, current_user())
                    st.success(f"✅ Material '{code}' added successfully!")

    # ── Tab 3: Edit / Delete ──────────────────────
    with tabs[2]:
        if not is_admin():
            st.warning("Admin access required to edit or delete materials.")
            return

        mat_df = db.get_all_materials()
        if mat_df.empty:
            st.info("No materials to edit.")
            return

        opts = {f"{r['material_code']} — {r['material_name']}": r["id"]
                for _, r in mat_df.iterrows()}
        sel  = st.selectbox("Select Material", list(opts.keys()))
        mid  = opts[sel]
        row  = mat_df[mat_df["id"] == mid].iloc[0]

        with st.form("edit_material_form"):
            st.markdown("#### Edit Material")
            c1, c2 = st.columns(2)
            with c1:
                e_code    = st.text_input("Material Code", value=row["material_code"], disabled=True)
                e_name    = st.text_input("Material Name", value=row["material_name"])
                e_cat     = st.text_input("Category",      value=row["category"] or "")
                e_unit    = st.text_input("Unit",          value=row["unit"] or "")
            with c2:
                e_open    = st.number_input("Opening Stock",    value=float(row["opening_stock"]))
                e_purch   = st.number_input("Purchase Price",   value=float(row["purchase_price"]))
                e_sell    = st.number_input("Selling Price",    value=float(row["selling_price"]))
                e_reorder = st.number_input("Reorder Level",    value=float(row["reorder_level"]))
                e_active  = st.selectbox("Status",
                                         ["Active", "Inactive"],
                                         index=0 if row["is_active"] else 1)

            col_s, col_d = st.columns([3, 1])
            with col_s:
                save = st.form_submit_button("💾 Update Material", use_container_width=True)
            with col_d:
                delete = st.form_submit_button("🗑️ Delete", use_container_width=True)

        if save:
            db.upsert_material({
                "material_code":  row["material_code"],
                "material_name":  e_name,
                "category":       e_cat,
                "unit":           e_unit,
                "opening_stock":  e_open,
                "purchase_price": e_purch,
                "selling_price":  e_sell,
                "reorder_level":  e_reorder,
                "is_active":      1 if e_active == "Active" else 0
            }, current_user())
            st.success("✅ Material updated!")
            st.rerun()

        if delete:
            db.delete_material(mid, current_user())
            st.success("🗑️ Material deleted.")
            st.rerun()


# ─────────────────────────────────────────────────────────────────────────────
#  TRANSACTIONS PAGE
# ─────────────────────────────────────────────────────────────────────────────
def page_transactions():
    styles.page_header("🔄", "Transactions", "Purchase, Sale & Adjustment entries")

    col_form, col_ledger = st.columns([1, 1], gap="large")

    # ── Left: Entry form ──────────────────────────
    with col_form:
        st.markdown("### New Transaction")
        mat_df = db.get_all_materials(active_only=True)
        if mat_df.empty:
            st.warning("No active materials found. Please add materials first.")
        else:
            mat_opts = {f"{r['material_code']} — {r['material_name']}": r["id"]
                        for _, r in mat_df.iterrows()}

            with st.form("txn_form", clear_on_submit=True):
                txn_date  = st.date_input("Date", value=date.today())
                material  = st.selectbox("Material *", list(mat_opts.keys()))
                txn_type  = st.selectbox("Transaction Type *", ["Purchase", "Sale", "Adjustment"])
                quantity  = st.number_input("Quantity *", min_value=0.001, value=1.0, step=0.001, format="%.3f")
                unit_p    = st.number_input("Unit Price (₹)", min_value=0.0, value=0.0, step=0.01)
                total_p   = quantity * unit_p
                st.info(f"Total Amount: ₹{total_p:,.2f}")
                remarks   = st.text_area("Remarks", height=70, placeholder="Optional note…")
                submitted = st.form_submit_button("✅ Save Transaction", use_container_width=True)

            if submitted:
                mid = mat_opts[material]
                # Validate sale stock
                stock_df = db.get_stock_ledger()
                if txn_type == "Sale" and not stock_df.empty:
                    mat_stock = stock_df[stock_df["id"] == mid]
                    if not mat_stock.empty:
                        avail = float(mat_stock.iloc[0]["current_stock"])
                        if quantity > avail:
                            st.error(f"Insufficient stock! Available: {avail:.3f}")
                            st.stop()

                db.add_transaction({
                    "txn_date":    str(txn_date),
                    "material_id": mid,
                    "txn_type":    txn_type,
                    "quantity":    quantity,
                    "unit_price":  unit_p,
                    "remarks":     remarks
                }, current_user())
                st.success("✅ Transaction saved successfully!")
                st.rerun()

    # ── Right: Live Stock Ledger ───────────────────
    with col_ledger:
        st.markdown("### 📋 Live Stock Ledger")
        stock_df = db.get_stock_ledger()
        if not stock_df.empty:
            ledger = stock_df[["material_code", "material_name",
                                "current_stock", "stock_value",
                                "reorder_level", "low_stock"]].copy()
            ledger.columns = ["Code", "Name", "Stock", "Value (₹)", "Reorder", "Low?"]
            ledger["Low?"] = ledger["Low?"].map({True: "⚠️ Low", False: "✅ OK"})
            ledger["Value (₹)"] = ledger["Value (₹)"].map("{:,.2f}".format)
            st.dataframe(ledger, use_container_width=True, hide_index=True, height=400)
        else:
            st.info("No stock data yet.")

    # ── Transaction history ───────────────────────
    st.markdown("---")
    st.markdown("### Transaction History")

    txn_df = db.get_all_transactions()
    if txn_df.empty:
        st.info("No transactions yet.")
        return

    c1, c2, c3 = st.columns(3)
    with c1:
        f_type = st.selectbox("Type", ["All", "Purchase", "Sale", "Adjustment"])
    with c2:
        f_from = st.date_input("From Date", value=date.today() - timedelta(days=30))
    with c3:
        f_to   = st.date_input("To Date", value=date.today())

    df_show = txn_df.copy()
    df_show["txn_date"] = pd.to_datetime(df_show["txn_date"], errors="coerce")
    df_show = df_show[
        (df_show["txn_date"] >= pd.Timestamp(f_from)) &
        (df_show["txn_date"] <= pd.Timestamp(f_to))
    ]
    if f_type != "All":
        df_show = df_show[df_show["txn_type"] == f_type]

    display = df_show[["id","txn_date","material_code","txn_type",
                        "quantity","unit_price","total_amount","remarks","created_by"]]
    st.dataframe(display, use_container_width=True, hide_index=True)

    # Delete transaction (admin only)
    if is_admin():
        with st.expander("🗑️ Delete a Transaction"):
            del_id = st.number_input("Transaction ID to delete", min_value=1, step=1)
            if st.button("Delete Transaction"):
                db.delete_transaction(int(del_id), current_user())
                st.success(f"Transaction #{del_id} deleted.")
                st.rerun()

    col_dl1, col_dl2 = st.columns(2)
    with col_dl1:
        st.download_button("⬇️ Excel", df_to_excel_bytes(display), "transactions.xlsx",
                           "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    with col_dl2:
        st.download_button("⬇️ CSV", df_to_csv_bytes(display), "transactions.csv", "text/csv")


# ─────────────────────────────────────────────────────────────────────────────
#  STOCK BALANCE PAGE
# ─────────────────────────────────────────────────────────────────────────────
def page_stock_balance():
    styles.page_header("📋", "Stock Balance", "Current live stock levels for all materials")

    stock_df = db.get_stock_ledger()
    if stock_df.empty:
        st.info("No materials in inventory yet.")
        return

    # Summary metrics
    c1, c2, c3, c4 = st.columns(4)
    with c1: st.metric("Total Materials",    len(stock_df))
    with c2: st.metric("Total Stock Qty",    f"{stock_df['current_stock'].sum():,.2f}")
    with c3: st.metric("Total Stock Value",  f"₹{stock_df['stock_value'].sum():,.0f}")
    with c4: st.metric("Low Stock Alerts",   int(stock_df["low_stock"].sum()))

    st.markdown("<br>", unsafe_allow_html=True)

    # Filters
    c1, c2 = st.columns([2, 1])
    with c1:
        search = st.text_input("🔍 Search material", placeholder="Code or Name…")
    with c2:
        show_low = st.checkbox("Show Low Stock Only")

    df_show = stock_df.copy()
    if search:
        df_show = df_show[
            df_show["material_code"].str.contains(search, case=False, na=False) |
            df_show["material_name"].str.contains(search, case=False, na=False)
        ]
    if show_low:
        df_show = df_show[df_show["low_stock"]]

    display = df_show[["material_code", "material_name",
                        "opening_stock", "current_stock",
                        "stock_value", "reorder_level", "low_stock"]].copy()
    display["low_stock"] = display["low_stock"].map({True: "⚠️ Low", False: "✅ OK"})
    display.columns = ["Code", "Name", "Opening Stock", "Current Stock",
                       "Stock Value (₹)", "Reorder Level", "Status"]

    st.dataframe(display, use_container_width=True, hide_index=True)

    # Pie chart of stock value
    if len(df_show) > 0:
        st.markdown("### Stock Value Distribution")
        top_n = df_show.nlargest(10, "stock_value")
        fig = px.pie(top_n, values="stock_value", names="material_name",
                     hole=0.4, color_discrete_sequence=px.colors.sequential.Blues_r)
        fig.update_layout(
            paper_bgcolor="white", margin=dict(t=30, b=10),
            legend=dict(orientation="v", x=1, y=0.5),
            height=400
        )
        st.plotly_chart(fig, use_container_width=True)

    col_dl1, col_dl2 = st.columns(2)
    with col_dl1:
        st.download_button("⬇️ Excel", df_to_excel_bytes(display), "stock_balance.xlsx",
                           "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    with col_dl2:
        st.download_button("⬇️ CSV", df_to_csv_bytes(display), "stock_balance.csv", "text/csv")


# ─────────────────────────────────────────────────────────────────────────────
#  UPLOAD EXCEL PAGE
# ─────────────────────────────────────────────────────────────────────────────
def page_upload():
    if not is_admin():
        st.warning("⚠️ Admin access required for Excel uploads.")
        return

    styles.page_header("⬆️", "Upload Excel", "Bulk import materials or transactions from Excel")

    # Template downloads
    st.markdown("#### 📥 Download Import Templates")
    c1, c2 = st.columns(2)
    with c1:
        st.download_button("📄 Material Template (.xlsx)",
                           make_material_template(),
                           "material_template.xlsx",
                           "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    with c2:
        st.download_button("📄 Transaction Template (.xlsx)",
                           make_transaction_template(),
                           "transaction_template.xlsx",
                           "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

    st.markdown("---")

    tab_mat, tab_txn = st.tabs(["📦 Upload Materials", "🔄 Upload Transactions"])

    # ── Upload Materials ──────────────────────────
    with tab_mat:
        st.markdown("**Required columns:** Material Code, Material Name, Category, Unit, "
                    "Opening Stock, Purchase Price, Selling Price, Reorder Level")
        uploaded = st.file_uploader("Choose Excel file", type=["xlsx","xls"], key="mat_upload")
        if uploaded:
            try:
                df = pd.read_excel(uploaded)
                df.columns = [c.strip() for c in df.columns]

                # Normalise column names
                col_map = {
                    "Material Code":  "material_code",
                    "Material Name":  "material_name",
                    "Category":       "category",
                    "Unit":           "unit",
                    "Opening Stock":  "opening_stock",
                    "Purchase Price": "purchase_price",
                    "Selling Price":  "selling_price",
                    "Reorder Level":  "reorder_level",
                }
                df.rename(columns=col_map, inplace=True)

                required = ["material_code", "material_name"]
                missing  = [c for c in required if c not in df.columns]
                if missing:
                    st.error(f"Missing required columns: {missing}")
                else:
                    st.markdown(f"**Preview — {len(df)} rows**")
                    st.dataframe(df.head(20), use_container_width=True, hide_index=True)

                    errors = []
                    for idx, row in df.iterrows():
                        if pd.isna(row.get("material_code")) or pd.isna(row.get("material_name")):
                            errors.append(f"Row {idx+2}: Missing Code or Name")

                    if errors:
                        st.warning("Validation issues:")
                        for e in errors[:20]:
                            st.write(f"- {e}")

                    if st.button("⬆️ Import Materials", disabled=bool(errors)):
                        count = 0
                        for _, row in df.iterrows():
                            if pd.notna(row.get("material_code")) and pd.notna(row.get("material_name")):
                                db.upsert_material({
                                    "material_code":  str(row.get("material_code","")).strip().upper(),
                                    "material_name":  str(row.get("material_name","")).strip(),
                                    "category":       str(row.get("category","") or ""),
                                    "unit":           str(row.get("unit","") or ""),
                                    "opening_stock":  float(row.get("opening_stock") or 0),
                                    "purchase_price": float(row.get("purchase_price") or 0),
                                    "selling_price":  float(row.get("selling_price") or 0),
                                    "reorder_level":  float(row.get("reorder_level") or 0),
                                    "is_active":      1
                                }, current_user())
                                count += 1
                        db.log_action(current_user(), "Excel Upload - Materials", f"{count} rows imported")
                        st.success(f"✅ {count} materials imported successfully!")

            except Exception as ex:
                st.error(f"Error reading file: {ex}")

    # ── Upload Transactions ───────────────────────
    with tab_txn:
        st.markdown("**Required columns:** Date, Material Code, Transaction Type, "
                    "Quantity, Unit Price, Remarks")
        uploaded2 = st.file_uploader("Choose Excel file", type=["xlsx","xls"], key="txn_upload")
        if uploaded2:
            try:
                df2 = pd.read_excel(uploaded2)
                df2.columns = [c.strip() for c in df2.columns]

                col_map2 = {
                    "Date":             "txn_date",
                    "Material Code":    "material_code",
                    "Transaction Type": "txn_type",
                    "Quantity":         "quantity",
                    "Unit Price":       "unit_price",
                    "Remarks":          "remarks",
                }
                df2.rename(columns=col_map2, inplace=True)

                required2 = ["txn_date", "material_code", "txn_type", "quantity"]
                missing2  = [c for c in required2 if c not in df2.columns]
                if missing2:
                    st.error(f"Missing columns: {missing2}")
                else:
                    st.dataframe(df2.head(20), use_container_width=True, hide_index=True)

                    if st.button("⬆️ Import Transactions"):
                        count2 = 0
                        skipped = 0
                        for _, row in df2.iterrows():
                            mat = db.get_material_by_code(str(row.get("material_code","")).strip().upper())
                            if not mat:
                                skipped += 1
                                continue
                            txn_dt = pd.to_datetime(row.get("txn_date"), errors="coerce")
                            if pd.isna(txn_dt):
                                skipped += 1
                                continue
                            txn_type = str(row.get("txn_type","")).strip()
                            if txn_type not in ["Purchase","Sale","Adjustment"]:
                                skipped += 1
                                continue
                            db.add_transaction({
                                "txn_date":    txn_dt.strftime("%Y-%m-%d"),
                                "material_id": mat["id"],
                                "txn_type":    txn_type,
                                "quantity":    float(row.get("quantity") or 0),
                                "unit_price":  float(row.get("unit_price") or 0),
                                "remarks":     str(row.get("remarks","") or "")
                            }, current_user())
                            count2 += 1
                        db.log_action(current_user(), "Excel Upload - Transactions",
                                      f"{count2} imported, {skipped} skipped")
                        st.success(f"✅ {count2} transactions imported. {skipped} rows skipped.")

            except Exception as ex:
                st.error(f"Error reading file: {ex}")


# ─────────────────────────────────────────────────────────────────────────────
#  REPORTS PAGE
# ─────────────────────────────────────────────────────────────────────────────
def page_reports():
    styles.page_header("📈", "Reports", "Analyse your inventory data")

    tab_stock, tab_purch, tab_sales, tab_txn = st.tabs(
        ["📋 Stock Report", "🛒 Purchase Report", "💰 Sales Report", "🔄 Transaction Report"]
    )

    today     = date.today()
    month_ago = today - timedelta(days=30)

    stock_df = db.get_stock_ledger()
    all_txns = db.get_all_transactions()

    def mat_options():
        if stock_df.empty:
            return ["All"]
        opts = ["All"] + sorted(stock_df["material_name"].tolist())
        return opts

    # ── Stock Report ──────────────────────────────
    with tab_stock:
        c1, c2, c3 = st.columns(3)
        with c1: fr = st.date_input("From Date", value=month_ago, key="sr_from")
        with c2: to = st.date_input("To Date",   value=today,    key="sr_to")
        with c3: mat_filter = st.selectbox("Material", mat_options(), key="sr_mat")

        if st.button("Generate Stock Report"):
            if all_txns.empty or stock_df.empty:
                st.info("No data available.")
            else:
                rpt = build_stock_report(stock_df, all_txns, str(fr), str(to))
                if mat_filter != "All":
                    rpt = rpt[rpt["Material Name"] == mat_filter]
                st.dataframe(rpt, use_container_width=True, hide_index=True)
                if not rpt.empty:
                    st.download_button("⬇️ Export Excel",
                                       df_to_excel_bytes(rpt, "Stock Report"),
                                       "stock_report.xlsx",
                                       "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

    def filter_txns(txn_type, fr_key, to_key, mat_key):
        if all_txns.empty:
            return pd.DataFrame()
        df = all_txns.copy()
        df["txn_date"] = pd.to_datetime(df["txn_date"], errors="coerce")
        fr_d = st.session_state.get(fr_key)
        to_d = st.session_state.get(to_key)
        mat  = st.session_state.get(mat_key, "All")
        if fr_d:
            df = df[df["txn_date"] >= pd.Timestamp(fr_d)]
        if to_d:
            df = df[df["txn_date"] <= pd.Timestamp(to_d)]
        df = df[df["txn_type"] == txn_type]
        if mat != "All":
            df = df[df["material_name"] == mat]
        return df

    # ── Purchase Report ───────────────────────────
    with tab_purch:
        c1, c2, c3 = st.columns(3)
        with c1: st.date_input("From", value=month_ago, key="pr_from")
        with c2: st.date_input("To",   value=today,     key="pr_to")
        with c3: st.selectbox("Material", mat_options(), key="pr_mat")
        if st.button("Generate Purchase Report"):
            df = filter_txns("Purchase","pr_from","pr_to","pr_mat")
            if df.empty:
                st.info("No purchase transactions found.")
            else:
                cols = ["txn_date","material_code","material_name","quantity","unit_price","total_amount","remarks"]
                st.dataframe(df[cols], use_container_width=True, hide_index=True)
                st.metric("Total Purchase Amount", f"₹{df['total_amount'].sum():,.2f}")
                st.download_button("⬇️ Export Excel",
                                   df_to_excel_bytes(df[cols], "Purchase Report"),
                                   "purchase_report.xlsx",
                                   "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

    # ── Sales Report ──────────────────────────────
    with tab_sales:
        c1, c2, c3 = st.columns(3)
        with c1: st.date_input("From", value=month_ago, key="sl_from")
        with c2: st.date_input("To",   value=today,     key="sl_to")
        with c3: st.selectbox("Material", mat_options(), key="sl_mat")
        if st.button("Generate Sales Report"):
            df = filter_txns("Sale","sl_from","sl_to","sl_mat")
            if df.empty:
                st.info("No sales transactions found.")
            else:
                cols = ["txn_date","material_code","material_name","quantity","unit_price","total_amount","remarks"]
                st.dataframe(df[cols], use_container_width=True, hide_index=True)
                st.metric("Total Sales Amount", f"₹{df['total_amount'].sum():,.2f}")
                st.download_button("⬇️ Export Excel",
                                   df_to_excel_bytes(df[cols], "Sales Report"),
                                   "sales_report.xlsx",
                                   "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

    # ── Transaction Report ────────────────────────
    with tab_txn:
        c1, c2, c3, c4 = st.columns(4)
        with c1: fr2 = st.date_input("From", value=month_ago, key="tr_from")
        with c2: to2 = st.date_input("To",   value=today,     key="tr_to")
        with c3: t_mat  = st.selectbox("Material", mat_options(), key="tr_mat")
        with c4: t_type = st.selectbox("Type", ["All","Purchase","Sale","Adjustment"], key="tr_type")

        if st.button("Generate Transaction Report"):
            if all_txns.empty:
                st.info("No transactions found.")
            else:
                df = all_txns.copy()
                df["txn_date"] = pd.to_datetime(df["txn_date"], errors="coerce")
                df = df[
                    (df["txn_date"] >= pd.Timestamp(fr2)) &
                    (df["txn_date"] <= pd.Timestamp(to2))
                ]
                if t_mat != "All":
                    df = df[df["material_name"] == t_mat]
                if t_type != "All":
                    df = df[df["txn_type"] == t_type]

                cols = ["id","txn_date","material_code","material_name",
                        "txn_type","quantity","unit_price","total_amount","created_by"]
                st.dataframe(df[cols], use_container_width=True, hide_index=True)
                st.markdown(f"**Total Rows: {len(df)}** | "
                            f"Total Amount: ₹{df['total_amount'].sum():,.2f}")
                st.download_button("⬇️ Export Excel",
                                   df_to_excel_bytes(df[cols], "Transactions"),
                                   "transaction_report.xlsx",
                                   "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")


# ─────────────────────────────────────────────────────────────────────────────
#  USER MANAGEMENT PAGE
# ─────────────────────────────────────────────────────────────────────────────
def page_users():
    if not is_admin():
        st.warning("⚠️ Admin access required.")
        return

    styles.page_header("👥", "User Management", "Manage system users and permissions")

    tabs = st.tabs(["👤 User List", "➕ Add User", "✏️ Edit User", "🔑 Reset Password"])

    # ── User list ─────────────────────────────────
    with tabs[0]:
        users_df = db.get_all_users()
        if users_df.empty:
            st.info("No users found.")
        else:
            st.dataframe(users_df[["id","username","full_name","email","role","status","created_at"]],
                         use_container_width=True, hide_index=True)

    # ── Add user ──────────────────────────────────
    with tabs[1]:
        with st.form("add_user_form", clear_on_submit=True):
            c1, c2 = st.columns(2)
            with c1:
                new_uname = st.text_input("Username *")
                new_fname = st.text_input("Full Name")
                new_email = st.text_input("Email")
            with c2:
                new_pass  = st.text_input("Password *", type="password")
                new_role  = st.selectbox("Role", ["user","admin"])
                new_stat  = st.selectbox("Status", ["active","inactive"])
            add_btn = st.form_submit_button("➕ Add User", use_container_width=True)

        if add_btn:
            if not new_uname or not new_pass:
                st.error("Username and Password are required.")
            elif len(new_pass) < 6:
                st.error("Password must be at least 6 characters.")
            else:
                try:
                    db.create_user({
                        "username":  new_uname.strip(),
                        "full_name": new_fname,
                        "email":     new_email,
                        "password":  new_pass,
                        "role":      new_role,
                        "status":    new_stat
                    }, current_user())
                    st.success(f"✅ User '{new_uname}' created!")
                    st.rerun()
                except Exception as ex:
                    st.error(f"Error: {ex}")

    # ── Edit user ─────────────────────────────────
    with tabs[2]:
        users_df = db.get_all_users()
        if not users_df.empty:
            opts = {f"{r['username']} ({r['full_name']})": r["id"]
                    for _, r in users_df.iterrows()}
            sel_u = st.selectbox("Select User", list(opts.keys()), key="edit_user_sel")
            uid   = opts[sel_u]
            row   = users_df[users_df["id"] == uid].iloc[0]

            with st.form("edit_user_form"):
                c1, c2 = st.columns(2)
                with c1:
                    e_fname = st.text_input("Full Name", value=row.get("full_name","") or "")
                    e_email = st.text_input("Email",     value=row.get("email","") or "")
                with c2:
                    e_role  = st.selectbox("Role",   ["user","admin"],
                                           index=0 if row["role"]=="user" else 1)
                    e_stat  = st.selectbox("Status", ["active","inactive"],
                                           index=0 if row["status"]=="active" else 1)
                upd = st.form_submit_button("💾 Update User", use_container_width=True)

            if upd:
                db.update_user(uid, {
                    "full_name": e_fname,
                    "email":     e_email,
                    "role":      e_role,
                    "status":    e_stat
                }, current_user())
                st.success("✅ User updated!")
                st.rerun()

    # ── Reset password ────────────────────────────
    with tabs[3]:
        users_df = db.get_all_users()
        if not users_df.empty:
            opts2  = {f"{r['username']}": r["id"] for _, r in users_df.iterrows()}
            sel_u2 = st.selectbox("Select User", list(opts2.keys()), key="reset_user_sel")
            uid2   = opts2[sel_u2]

            with st.form("reset_pass_form", clear_on_submit=True):
                new_p  = st.text_input("New Password *", type="password")
                conf_p = st.text_input("Confirm Password *", type="password")
                rst    = st.form_submit_button("🔑 Reset Password", use_container_width=True)

            if rst:
                if not new_p or new_p != conf_p:
                    st.error("Passwords do not match or are empty.")
                elif len(new_p) < 6:
                    st.error("Password must be at least 6 characters.")
                else:
                    db.reset_user_password(uid2, new_p, current_user())
                    st.success("✅ Password reset successfully!")


# ─────────────────────────────────────────────────────────────────────────────
#  AUDIT LOGS PAGE
# ─────────────────────────────────────────────────────────────────────────────
def page_audit():
    styles.page_header("📝", "Audit Logs", "System activity trail")

    logs_df = db.get_audit_logs()
    if logs_df.empty:
        st.info("No audit logs yet.")
        return

    c1, c2 = st.columns([3, 1])
    with c1:
        search = st.text_input("🔍 Search logs", placeholder="User, action, details…")
    with c2:
        limit = st.selectbox("Show last", [100, 250, 500, 1000], index=0)

    df_show = logs_df.head(limit)
    if search:
        mask = (
            df_show["username"].str.contains(search, case=False, na=False) |
            df_show["action"].str.contains(search, case=False, na=False) |
            df_show["details"].str.contains(search, case=False, na=False)
        )
        df_show = df_show[mask]

    st.dataframe(df_show[["log_time","username","action","details"]].rename(
        columns={"log_time":"Time","username":"User","action":"Action","details":"Details"}
    ), use_container_width=True, hide_index=True)

    st.download_button("⬇️ Export Logs", df_to_excel_bytes(df_show, "Audit Logs"),
                       "audit_logs.xlsx",
                       "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")


# ─────────────────────────────────────────────────────────────────────────────
#  MAIN ROUTER
# ─────────────────────────────────────────────────────────────────────────────
def main():
    if not is_logged_in():
        show_login()
        return

    page = render_sidebar()

    if page == "Logout":
        db.log_action(current_user(), "Logout", "User logged out")
        for key in ["logged_in", "username", "role", "full_name"]:
            st.session_state.pop(key, None)
        st.rerun()

    page_map = {
        "Dashboard":       page_dashboard,
        "Materials":       page_materials,
        "Transactions":    page_transactions,
        "Stock Balance":   page_stock_balance,
        "Upload Excel":    page_upload,
        "Reports":         page_reports,
        "User Management": page_users,
        "Audit Logs":      page_audit,
    }

    fn = page_map.get(page)
    if fn:
        fn()
    else:
        st.error(f"Page '{page}' not found.")


if __name__ == "__main__":
    main()
