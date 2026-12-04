import streamlit as st
import pandas as pd

from database import (
    get_sales,
    get_sales_analytics,
    get_sales_reports,
    get_low_stock_products,
    initialize_db,
    add_product,
    get_products,
    update_product,
    delete_product,
    record_sale,
)


# =====================================
# PAGE CONFIGURATION
# =====================================
st.set_page_config(
    page_title="Inventory Management System",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded",
)


# =====================================
# DARK PREMIUM DESIGN
# =====================================
st.markdown(
    """
    <style>
    /* App canvas and page spacing */
    .stApp {
        background: #0B1020;
        color: #E5E7EB;
    }
    .block-container {
        max-width: 1480px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    /* Headings and body copy */
    h1, h2, h3, h4 {
        color: #F8FAFC !important;
        font-weight: 700 !important;
        letter-spacing: -0.35px;
    }
    p, label, [data-testid="stMarkdownContainer"] {
        color: #CBD5E1;
    }
    [data-testid="stCaptionContainer"] {
        color: #94A3B8 !important;
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background: #111827;
        border-right: 1px solid #273449;
    }
    [data-testid="stSidebar"] * {
        color: #E5E7EB;
    }
    [data-testid="stSidebar"] [data-testid="stRadio"] label {
        border-radius: 8px;
    }

    /* Metric cards */
    [data-testid="stMetric"] {
        background: #151F33;
        border: 1px solid #273449;
        border-radius: 14px;
        padding: 20px 22px;
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.16);
    }
    [data-testid="stMetricLabel"] {
        color: #AAB8CC !important;
    }
    [data-testid="stMetricValue"] {
        color: #F8FAFC !important;
    }
    [data-testid="stMetricDelta"] {
        color: #34D399 !important;
    }

    /* Forms and form containers */
    [data-testid="stForm"] {
        background: #131D30;
        border: 1px solid #2A3850;
        border-radius: 14px;
        padding: 22px;
    }
    [data-testid="stWidgetLabel"] p,
    [data-testid="stWidgetLabel"],
    .stTextInput label,
    .stNumberInput label,
    .stSelectbox label,
    .stTextArea label,
    .stDateInput label {
        color: #E2E8F0 !important;
        font-weight: 600 !important;
    }

    /* Light input surfaces for strong contrast and readability */
    .stTextInput input,
    .stNumberInput input,
    .stTextArea textarea,
    [data-baseweb="input"] input,
    [data-baseweb="select"] > div,
    [data-baseweb="textarea"] textarea {
        background: #F8FAFC !important;
        color: #111827 !important;
        border: 1px solid #CBD5E1 !important;
        border-radius: 8px !important;
    }
    .stTextInput input::placeholder,
    .stTextArea textarea::placeholder {
        color: #64748B !important;
    }
    [data-baseweb="select"] * {
        color: #111827 !important;
    }
    [data-testid="stNumberInput"] button {
        background: #E2E8F0 !important;
        color: #1E293B !important;
        border-color: #CBD5E1 !important;
    }

    /* Buttons */
    .stButton > button,
    .stDownloadButton > button,
    [data-testid="stFormSubmitButton"] > button {
        background: #6D5DFB;
        color: #FFFFFF;
        border: 1px solid #6D5DFB;
        border-radius: 9px;
        padding: 0.58rem 1.05rem;
        font-weight: 650;
        transition: all 0.15s ease-in-out;
    }
    .stButton > button:hover,
    .stDownloadButton > button:hover,
    [data-testid="stFormSubmitButton"] > button:hover {
        background: #5948E8;
        color: #FFFFFF;
        border-color: #5948E8;
    }

    /* Data tables */
    [data-testid="stDataFrame"] {
        background: #F8FAFC;
        border: 1px solid #334155;
        border-radius: 10px;
        overflow: hidden;
    }
    [data-testid="stDataFrame"] * {
        color: #111827;
    }

    /* Alerts, separators and links */
    [data-testid="stAlert"] {
        border-radius: 10px;
    }
    hr {
        border-color: #273449;
    }
    a {
        color: #A5B4FC !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# =====================================
# INITIALIZE DATABASE
# =====================================
initialize_db()


# =====================================
# SIDEBAR NAVIGATION
# =====================================
st.sidebar.title("INVENTORY MANAGER")
st.sidebar.caption("Business Management System")
st.sidebar.divider()

page = st.sidebar.radio(
    "NAVIGATION",
    [
        "Dashboard",
        "Products",
        "Inventory",
        "Sales",
        "Sales History",
        "Analytics",
        "Data Export",
    ],
)

st.sidebar.divider()
st.sidebar.caption("Inventory Management System")


# =====================================
# DASHBOARD PAGE
# =====================================
if page == "Dashboard":
    st.title("Business Overview")
    st.caption("Inventory, sales and business performance at a glance.")
    st.divider()

    products = get_products()
    analytics = get_sales_analytics()

    total_products = len(products)
    total_stock = sum(product["quantity"] for product in products)
    inventory_cost = sum(
        product["purchase_price"] * product["quantity"]
        for product in products
    )

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Products", total_products)
    col2.metric("Total Stock Units", total_stock)
    col3.metric("Inventory Cost", f"KSh {inventory_cost:,.2f}")

    st.subheader("Sales Snapshot")
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Revenue", f"KSh {analytics['revenue']:,.2f}")
    col2.metric("Total Profit", f"KSh {analytics['profit']:,.2f}")
    col3.metric("Units Sold", analytics["total_units_sold"])

    low_stock_products = get_low_stock_products()
    if low_stock_products:
        st.warning(
            f"{len(low_stock_products)} product(s) are low on stock. "
            "Visit Inventory to review them."
        )
    else:
        st.success("All products have sufficient stock.")


# =====================================
# PRODUCTS PAGE
# =====================================
elif page == "Products":
    st.title("Product Management")
    st.caption("Register new products and manage existing product details.")
    st.divider()

    st.subheader("Product Registration")
    with st.form("product_form"):
        product_name = st.text_input("Product Name")
        category = st.selectbox(
            "Category",
            ["Electronics", "Accessories", "Clothing", "Food & Beverages", "Other"],
        )
        purchase_price = st.number_input("Purchase Price (KSh)", min_value=0.0)
        selling_price = st.number_input("Selling Price (KSh)", min_value=0.0)
        quantity = st.number_input("Quantity", min_value=0, step=1)
        submit = st.form_submit_button("Register Product")

    if submit:
        if not product_name.strip():
            st.error("Please enter a product name.")
        elif selling_price <= purchase_price:
            st.error("Selling price must be greater than purchase price.")
        else:
            try:
                product_id = add_product(
                    product_name.strip(),
                    category,
                    purchase_price,
                    selling_price,
                    quantity,
                )
                st.success(
                    f"{product_name} registered successfully! Product ID: {product_id}"
                )
                st.rerun()
            except Exception as error:
                st.error(f"Could not register product: {error}")

    st.divider()
    st.subheader("Update Product")
    products = get_products()

    if products:
        product_options = {
            f"{product['product_id']} - {product['product_name']}": product["product_id"]
            for product in products
        }
        selected_label = st.selectbox(
            "Select Product to Update",
            list(product_options.keys()),
            key="update_selection",
        )
        selected_id = product_options[selected_label]
        selected_product = next(
            product for product in products
            if product["product_id"] == selected_id
        )

        categories = [
            "Electronics", "Accessories", "Clothing", "Food & Beverages", "Other"
        ]
        with st.form("update_product_form"):
            updated_name = st.text_input(
                "Product Name",
                value=selected_product["product_name"],
            )
            updated_category = st.selectbox(
                "Category",
                categories,
                index=categories.index(selected_product["category"]),
            )
            updated_purchase_price = st.number_input(
                "Purchase Price (KSh)",
                min_value=0.0,
                value=float(selected_product["purchase_price"]),
            )
            updated_selling_price = st.number_input(
                "Selling Price (KSh)",
                min_value=0.0,
                value=float(selected_product["selling_price"]),
            )
            updated_quantity = st.number_input(
                "Quantity",
                min_value=0,
                value=int(selected_product["quantity"]),
            )
            update_button = st.form_submit_button("Update Product")

        if update_button:
            if not updated_name.strip():
                st.error("Product name cannot be empty.")
            elif updated_selling_price <= updated_purchase_price:
                st.error("Selling price must be greater than purchase price.")
            else:
                try:
                    update_product(
                        selected_id,
                        updated_name.strip(),
                        updated_category,
                        updated_purchase_price,
                        updated_selling_price,
                        updated_quantity,
                    )
                    st.success("Product updated successfully!")
                    st.rerun()
                except Exception as error:
                    st.error(f"Could not update product: {error}")
    else:
        st.info("No products available to update.")

    st.divider()
    st.subheader("Delete Product")
    products_for_delete = get_products()

    if products_for_delete:
        delete_options = {
            f"{product['product_id']} - {product['product_name']}": product["product_id"]
            for product in products_for_delete
        }
        delete_label = st.selectbox(
            "Select Product to Delete",
            list(delete_options.keys()),
            key="delete_selection",
        )
        delete_id = delete_options[delete_label]

        if st.button("Delete Product"):
            try:
                delete_product(delete_id)
                st.success("Product deleted successfully!")
                st.rerun()
            except Exception as error:
                st.error(
                    "Could not delete this product. It may have sales records "
                    f"linked to it. Details: {error}"
                )
    else:
        st.info("No products available to delete.")


# =====================================
# INVENTORY PAGE
# =====================================
elif page == "Inventory":
    st.title("Inventory Management")
    st.caption("Review current stock levels and identify products that need restocking.")
    st.divider()

    st.subheader("Inventory Records")
    all_products = get_products()
    if all_products:
        st.dataframe(all_products, width="stretch", hide_index=True)
        st.write(f"**Total registered products:** {len(all_products)}")
    else:
        st.info("No products registered yet.")

    st.divider()
    st.subheader("Low Stock Alerts")
    low_stock_products = get_low_stock_products()
    if low_stock_products:
        st.warning("Some products are running low on stock!")
        st.dataframe(low_stock_products, width="stretch", hide_index=True)
    else:
        st.success("All products have sufficient stock.")


# =====================================
# SALES PAGE
# =====================================
elif page == "Sales":
    st.title("Sales Registration")
    st.caption("Record a sale and automatically update available inventory.")
    st.divider()

    products = get_products()
    if products:
        product_options = {
            f"{product['product_name']} (Stock: {product['quantity']})": product["product_id"]
            for product in products
        }
        selected_label = st.selectbox("Select Product", list(product_options.keys()))
        selected_id = product_options[selected_label]
        selected_product_data = next(
            product for product in products
            if product["product_id"] == selected_id
        )

        st.write(
            "**Selling Price:** "
            f"KSh {selected_product_data['selling_price']:,.2f}"
        )

        if selected_product_data["quantity"] < 1:
            st.warning("This product is out of stock. Add stock before recording a sale.")
        else:
            with st.form("sales_form"):
                quantity_sold = st.number_input(
                    "Quantity Sold",
                    min_value=1,
                    max_value=int(selected_product_data["quantity"]),
                    step=1,
                )
                submit_sale = st.form_submit_button("Record Sale")

            if submit_sale:
                try:
                    total_amount = record_sale(selected_id, quantity_sold)
                    st.success(
                        f"Sale recorded successfully! Total: KSh {total_amount:,.2f}"
                    )
                    st.rerun()
                except ValueError as error:
                    st.error(str(error))
                except Exception as error:
                    st.error(f"An unexpected error occurred: {error}")
    else:
        st.info("Register a product before recording a sale.")


# =====================================
# SALES HISTORY PAGE
# =====================================
elif page == "Sales History":
    st.title("Sales History")
    st.caption("Review all recorded sales transactions.")
    st.divider()

    sales_records = get_sales()
    if sales_records:
        st.dataframe(sales_records, width="stretch", hide_index=True)
        total_sales = sum(sale["total_amount"] for sale in sales_records)
        st.metric("Total Sales Revenue", f"KSh {total_sales:,.2f}")
    else:
        st.info("No sales transactions recorded yet.")


# =====================================
# ANALYTICS PAGE
# =====================================
elif page == "Analytics":
    st.title("Business Analytics")
    st.caption("Understand revenue, costs, profit and sales performance.")
    st.divider()

    analytics = get_sales_analytics()
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Revenue", f"KSh {analytics['revenue']:,.2f}")
    col2.metric("Cost of Goods Sold", f"KSh {analytics['cost_of_goods_sold']:,.2f}")
    col3.metric("Total Profit", f"KSh {analytics['profit']:,.2f}")
    st.metric("Total Units Sold", analytics["total_units_sold"])

    st.divider()
    st.header("Sales Reports")
    reports = get_sales_reports()

    st.subheader("Revenue Trends")
    if reports["revenue_trends"]:
        revenue_df = pd.DataFrame(reports["revenue_trends"])
        revenue_df["sale_date"] = pd.to_datetime(revenue_df["sale_date"])
        st.line_chart(revenue_df, x="sale_date", y="revenue", width="stretch")
    else:
        st.info("No revenue data available yet.")

    st.subheader("Best-Selling Products")
    if reports["best_sellers"]:
        best_sellers_df = pd.DataFrame(reports["best_sellers"])
        st.bar_chart(best_sellers_df, x="product_name", y="units_sold", width="stretch")
        st.dataframe(best_sellers_df, width="stretch", hide_index=True)
    else:
        st.info("No product sales available yet.")

    st.subheader("Sales by Category")
    if reports["category_sales"]:
        category_df = pd.DataFrame(reports["category_sales"])
        st.bar_chart(category_df, x="category", y="revenue", width="stretch")
        st.dataframe(category_df, width="stretch", hide_index=True)
    else:
        st.info("No category sales available yet.")


# =====================================
# DATA EXPORT PAGE
# =====================================
elif page == "Data Export":
    st.title("Export Business Data")
    st.caption("Download your inventory and sales records as CSV files.")
    st.divider()

    st.subheader("Export Inventory")
    products = get_products()
    if products:
        products_df = pd.DataFrame(products)
        products_csv = products_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="Download Inventory CSV",
            data=products_csv,
            file_name="inventory_report.csv",
            mime="text/csv",
        )
    else:
        st.info("No inventory records available.")

    st.divider()
    st.subheader("Export Sales History")
    sales = get_sales()
    if sales:
        sales_df = pd.DataFrame(sales)
        sales_csv = sales_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="Download Sales CSV",
            data=sales_csv,
            file_name="sales_report.csv",
            mime="text/csv",
        )
    else:
        st.info("No sales records available.")
