import os
import sqlite3
import datetime
import pandas as pd
import streamlit as st
import plotly.express as px

# -----------------------------------------------------------------------------
# TRANSLATION DICTIONARY (I18N)
# -----------------------------------------------------------------------------
TRANSLATIONS = {
    "en": {
        "title": "Sales Performance Tracker",
        "subtitle": "Log daily metrics, track growth performance, and analyze sales trends.",
        "sidebar_title": "Log Daily Performance",
        "sidebar_subtitle": "Input sales metrics below. Entries for existing dates will be updated.",
        "select_date": "Select Date",
        "total_calls": "Total Calls",
        "answered_calls": "Answered Calls",
        "offers_made": "Offers Made",
        "closed_deals": "Closed Deals",
        "total_revenue": "Total Revenue ($)",
        "notes": "Notes / Qualitative Feedback",
        "notes_placeholder": "Notes on client mood, pitch efficacy, etc...",
        "save_entry": "Save Entry",
        "validation_answered_calls": "Answered calls cannot exceed total calls.",
        "validation_offers_made": "Offers made cannot exceed answered calls.",
        "validation_closed_deals": "Closed deals cannot exceed offers made.",
        "saved_entry": "Saved entry for {date}",
        "welcome_msg": "Welcome! Currently, there are no log records. Please use the sidebar form to add your first sales activity record.",
        "total_rev_label": "Total Revenue",
        "conv_rate_label": "Conversion Rate",
        "win_rate_label": "Win Rate",
        "tab_trends": "Performance Trends",
        "tab_data": "Raw Logs Database",
        "tab_manage": "Manage Entries",
        "perf_visualizations": "Performance Visualizations",
        "select_view": "Select Performance View:",
        "view_deals": "Closed Deals Trend",
        "view_revenue": "Revenue Over Time",
        "view_rates": "Rates Analysis (Conversion & Win)",
        "chart_deals_title": "Closed Deals Trend (Daily)",
        "chart_deals_y": "Closed Deals Count",
        "chart_rev_title": "Daily Revenue Inflow ($)",
        "chart_rev_y": "Revenue ($)",
        "chart_rates_title": "Conversion vs. Win Rate over Time (%)",
        "chart_rates_y": "Percentage (%)",
        "chart_conv_rate": "Conversion Rate",
        "chart_win_rate": "Win Rate",
        "date_col": "Date",
        "historical_records": "Historical Log Records",
        "manage_logs": "Manage Logs",
        "delete_desc": "Delete records from the database if there was a logging error.",
        "select_delete": "Select Date to Delete",
        "delete_btn": "Delete Selected Log Entry",
        "deleted_msg": "Successfully deleted entry for {date}",
        "settings": "Settings",
        "language": "Language",
        "theme": "Theme",
        "dark_mode": "Dark Mode",
        "light_mode": "Light Mode",
        "navigation": "Navigation",
        "nav_daily": "Daily Tracker",
        "nav_clients": "Clients",
        "client_name": "Client Name",
        "client_phone": "Phone Number",
        "client_city": "City / Location",
        "deal_closed_q": "Did you close a deal?",
        "deal_value": "Deal Value ($)",
        "deal_details": "Package / Item Details",
        "lost_reason_q": "Why didn't it happen?",
        "lost_reason_price": "Price too high",
        "lost_reason_comp": "Competitor selected",
        "lost_reason_not_interested": "Not interested",
        "lost_reason_no_budget": "No budget",
        "lost_reason_other": "Other",
        "client_added_success": "Successfully added client {name}!",
        "add_client_title": "Add New Client",
        "client_list_title": "Client Database & Deals",
        "yes": "Yes",
        "no": "No",
        "lost_reason": "Reason for Loss",
        "delete_client_btn": "Delete Selected Client",
        "client_deleted_msg": "Successfully deleted client {name}",
        "search_placeholder": "Search by name, city, or product...",
        "search_label": "Search Client",
        "all": "All",
        "filter_deal": "Filter by Deal State",
        "closed_deal": "Closed Deals Only",
        "no_deal": "No Deals Only",
        "id_col": "ID",
        "no_clients_found": "No client records found.",
        "edit_client_title": "Edit Client Details",
        "save_changes": "Save Changes",
        "client_updated_success": "Successfully updated client {name}!",
        "tab_client_records": "Client Records",
        "tab_add_client": "Add Client",
        "tab_edit_client": "Edit / Delete Client",
        "select_client_to_edit": "Select Client to Edit / Delete",
        "empty_name_error": "Client Name cannot be empty",
        "create_new_product": "Create New Product...",
        "new_product_name_label": "New Product Name",
        "empty_product_error": "Product name cannot be empty",
        "select_row_tip": "💡 Tip: Click on any row in the table above to edit or delete that client.",
        "bulk_delete_title": "Bulk Actions",
        "selected_count": "Selected {count} clients",
        "delete_selected_btn": "Delete {count} Selected Clients",
        "clients_deleted_success": "Successfully deleted {count} clients!",
        "select_multiple_tip": "💡 Tip: Select multiple rows to delete them in bulk, or select exactly one to edit."
    },
    "he": {
        "title": "מעקב ביצועי מכירות",
        "subtitle": "תיעוד נתונים יומיים, מעקב אחר מדדי צמיחה וניתוח מגמות מכירה.",
        "sidebar_title": "תיעוד ביצועים יומי",
        "sidebar_subtitle": "הזן מדדי מכירות להלן. רשומות לתאריכים קיימים יעודכנו.",
        "select_date": "בחר תאריך",
        "total_calls": "סך שיחות",
        "answered_calls": "שיחות שנענו",
        "offers_made": "הצעות שהוגשו",
        "closed_deals": "עסקאות שנסגרו",
        "total_revenue": "סך הכנסות ($)",
        "notes": "הערות / משוב איכותני",
        "notes_placeholder": "הערות על מצב הרוח של הלקוח, יעילות הפיץ' וכו'...",
        "save_entry": "שמור רשומה",
        "validation_answered_calls": "שיחות שנענו אינן יכולות לעלות על סך כל השיחות.",
        "validation_offers_made": "הצעות שהוגשו אינן יכולות לעלות על שיחות שנענו.",
        "validation_closed_deals": "עסקאות שנסגרו אינן יכולות לעלות על הצעות שהוגשו.",
        "saved_entry": "הרשומה נשמרה עבור {date}",
        "welcome_msg": "ברוכים הבאים! כרגע אין רשומות מתועדות. אנא השתמש בטופס שבסרגל הצד כדי להוסיף את רשומת פעילות המכירות הראשונה שלך.",
        "total_rev_label": "סך הכנסות",
        "conv_rate_label": "יחס המרה",
        "win_rate_label": "שיעור זכייה",
        "tab_trends": "מגמות ביצועים",
        "tab_data": "מאגר נתונים גולמיים",
        "tab_manage": "ניהול רשומות",
        "perf_visualizations": "ויזואליזציה של ביצועים",
        "select_view": "בחר תצוגת ביצועים:",
        "view_deals": "מגמת עסקאות שנסגרו",
        "view_revenue": "הכנסות לאורך זמן",
        "view_rates": "ניתוח אחוזים (המרה וזכייה)",
        "chart_deals_title": "מגמת עסקאות שנסגרו (יומי)",
        "chart_deals_y": "כמות עסקאות שנסגרו",
        "chart_rev_title": "זרם הכנסות יומי ($)",
        "chart_rev_y": "הכנסות ($)",
        "chart_rates_title": "יחס המרה לעומת שיעור זכייה לאורך זמן (%)",
        "chart_rates_y": "אחוז (%)",
        "chart_conv_rate": "יחס המרה",
        "chart_win_rate": "שיעור זכייה",
        "date_col": "תאריך",
        "historical_records": "תיעוד רשומות היסטוריות",
        "manage_logs": "ניהול רשומות",
        "delete_desc": "מחק רשומות מהדאטהבייס במידה והייתה שגיאת תיעוד.",
        "select_delete": "בחר תאריך למחיקה",
        "delete_btn": "מחק רשומה שנבחרה",
        "deleted_msg": "הרשומה עבור {date} נמחקה בהצלחה",
        "settings": "הגדרות",
        "language": "שפה",
        "theme": "עיצוב",
        "dark_mode": "מצב כהה",
        "light_mode": "מצב בהיר",
        "navigation": "ניווט",
        "nav_daily": "יומן ביצועים",
        "nav_clients": "לקוחות",
        "client_name": "שם הלקוח",
        "client_phone": "מספר טלפון",
        "client_city": "עיר / מיקום",
        "deal_closed_q": "האם נסגרה עסקה?",
        "deal_value": "שווי העסקה ($)",
        "deal_details": "פרטי החבילה / מוצר",
        "lost_reason_q": "מדוע זה לא קרה?",
        "lost_reason_price": "מחיר גבוה מדי",
        "lost_reason_comp": "נבחר מתחרה",
        "lost_reason_not_interested": "לא מעוניין",
        "lost_reason_no_budget": "אין תקציב",
        "lost_reason_other": "אחר",
        "client_added_success": "הלקוח {name} נוסף בהצלחה!",
        "add_client_title": "הוספת לקוח חדש",
        "client_list_title": "מאגר לקוחות ועסקאות",
        "yes": "כן",
        "no": "לא",
        "lost_reason": "סיבת אי-סגירה",
        "delete_client_btn": "מחק לקוח שנבחר",
        "client_deleted_msg": "הלקוח {name} נמחק בהצלחה",
        "search_placeholder": "חפש לפי שם, עיר או מוצר...",
        "search_label": "חיפוש לקוח",
        "all": "הכל",
        "filter_deal": "סנן לפי מצב עסקה",
        "closed_deal": "עסקאות סגורות בלבד",
        "no_deal": "ללא עסקאות בלבד",
        "id_col": "מזהה",
        "no_clients_found": "לא נמצאו רשומות לקוחות.",
        "edit_client_title": "עריכת פרטי לקוח",
        "save_changes": "שמור שינויים",
        "client_updated_success": "פרטי הלקוח {name} עודכנו בהצלחה!",
        "tab_client_records": "רשומות לקוחות",
        "tab_add_client": "הוספת לקוח",
        "tab_edit_client": "עריכה / מחיקת לקוח",
        "select_client_to_edit": "בחר לקוח לעריכה / מחיקה",
        "empty_name_error": "שם הלקוח אינו יכול להיות ריק",
        "create_new_product": "צור מוצר חדש...",
        "new_product_name_label": "שם מוצר חדש",
        "empty_product_error": "שם המוצר אינו יכול להיות ריק",
        "select_row_tip": "💡 טיפ: לחץ על שורה בטבלה למעלה כדי לערוך או למחוק את הלקוח.",
        "bulk_delete_title": "פעולות קבוצתיות",
        "selected_count": "נבחרו {count} לקוחות",
        "delete_selected_btn": "מחק {count} לקוחות שנבחרו",
        "clients_deleted_success": "נמחקו {count} לקוחות בהצלחה!",
        "select_multiple_tip": "💡 טיפ: סמן מספר שורות כדי למחוק אותן בקבוצה, או בחר שורה אחת בלבד לעריכה."
    }
}

# Initialize session state variables
if "lang" not in st.session_state:
    st.session_state.lang = "en"
if "theme" not in st.session_state:
    st.session_state.theme = "dark"
if "nav" not in st.session_state:
    st.session_state.nav = "daily"

def t(key, **kwargs):
    lang = st.session_state.lang
    text = TRANSLATIONS.get(lang, TRANSLATIONS["en"]).get(key, key)
    if kwargs:
        return text.format(**kwargs)
    return text

# Set page configuration
st.set_page_config(
    page_title=t("title"),
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# -----------------------------------------------------------------------------
# DATABASE SETUP
# -----------------------------------------------------------------------------
DB_DIR = "data"
DB_PATH = os.path.join(DB_DIR, "sales.db")
os.makedirs(DB_DIR, exist_ok=True)

def init_db():
    """Initializes the SQLite database and creates the tables if they don't exist."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sales_logs (
            date TEXT PRIMARY KEY,
            total_calls INTEGER,
            answered_calls INTEGER,
            offers_made INTEGER,
            closed_deals INTEGER,
            total_revenue REAL,
            notes TEXT
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS clients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            phone TEXT,
            city TEXT,
            deal_closed INTEGER,
            deal_value REAL,
            deal_details TEXT,
            lost_reason TEXT,
            notes TEXT
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE
        )
    """)
    
    # Pre-populate default products if table is empty
    cursor.execute("SELECT COUNT(*) FROM products")
    if cursor.fetchone()[0] == 0:
        default_products = ["Basic Package", "Premium Package", "Enterprise Solution"]
        for p in default_products:
            cursor.execute("INSERT OR IGNORE INTO products (name) VALUES (?)", (p,))
            
    conn.commit()
    conn.close()

def get_db_connection():
    return sqlite3.connect(DB_PATH)

def fetch_logs():
    """Loads all records from sales_logs into a Pandas DataFrame."""
    conn = get_db_connection()
    df = pd.read_sql_query("SELECT * FROM sales_logs", conn)
    conn.close()
    return df

def save_log(date, total_calls, answered_calls, offers_made, closed_deals, total_revenue, notes):
    """Inserts or replaces a daily sales log entry."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT OR REPLACE INTO sales_logs (date, total_calls, answered_calls, offers_made, closed_deals, total_revenue, notes)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (date, total_calls, answered_calls, offers_made, closed_deals, total_revenue, notes))
    conn.commit()
    conn.close()

def delete_log(date):
    """Deletes a log entry for a specific date."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM sales_logs WHERE date = ?", (date,))
    conn.commit()
    conn.close()

def fetch_clients():
    """Loads all records from clients into a Pandas DataFrame."""
    conn = get_db_connection()
    df = pd.read_sql_query("SELECT * FROM clients", conn)
    conn.close()
    return df

def save_client(name, phone, city, deal_closed, deal_value, deal_details, lost_reason, notes):
    """Inserts a new client entry."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO clients (name, phone, city, deal_closed, deal_value, deal_details, lost_reason, notes)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (name, phone, city, deal_closed, deal_value, deal_details, lost_reason, notes))
    conn.commit()
    conn.close()

def update_client(client_id, name, phone, city, deal_closed, deal_value, deal_details, lost_reason, notes):
    """Updates an existing client entry."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE clients
        SET name = ?, phone = ?, city = ?, deal_closed = ?, deal_value = ?, deal_details = ?, lost_reason = ?, notes = ?
        WHERE id = ?
    """, (name, phone, city, deal_closed, deal_value, deal_details, lost_reason, notes, client_id))
    conn.commit()
    conn.close()

def delete_client(client_id):
    """Deletes a client entry by ID."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM clients WHERE id = ?", (client_id,))
    conn.commit()
    conn.close()

def delete_multiple_clients(client_ids):
    """Deletes multiple client entries by their IDs."""
    if not client_ids:
        return
    conn = get_db_connection()
    cursor = conn.cursor()
    placeholders = ",".join("?" for _ in client_ids)
    cursor.execute(f"DELETE FROM clients WHERE id IN ({placeholders})", tuple(client_ids))
    conn.commit()
    conn.close()

def fetch_products():
    """Loads all records from products into a list of strings."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM products ORDER BY name ASC")
    products = [row[0] for row in cursor.fetchall()]
    conn.close()
    return products

def save_product(product_name):
    """Inserts a new product name if it doesn't already exist."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT OR IGNORE INTO products (name) VALUES (?)", (product_name,))
    conn.commit()
    conn.close()

# Initialize the database
init_db()

# -----------------------------------------------------------------------------
# CUSTOM METRIC CARD RENDERING
# -----------------------------------------------------------------------------
def render_metric_card(label, value, accent_color, theme="dark"):
    """Renders a clean, professional SaaS KPI card with theme-aware styling."""
    bg_color = "#1E293B" if theme == "dark" else "#ffffff"
    border_color = "#334155" if theme == "dark" else "#e2e8f0"
    label_color = "#94A3B8" if theme == "dark" else "#64748B"
    value_color = "#F8FAFC" if theme == "dark" else "#0F172A"
    
    html_content = f"""
    <div style="
        background-color: {bg_color};
        padding: 20px 24px;
        border-radius: 12px;
        border: 1px solid {border_color};
        border-top: 4px solid {accent_color};
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.05);
        margin-bottom: 16px;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    ">
        <div style="
            font-size: 11px;
            font-weight: 600;
            color: {label_color};
            text-transform: uppercase;
            letter-spacing: 1px;
            margin-bottom: 8px;
        ">
            {label}
        </div>
        <div style="
            font-size: 28px;
            font-weight: 700;
            color: {value_color};
            letter-spacing: -0.5px;
            line-height: 1.2;
        ">
            {value}
        </div>
    </div>
    """
    st.markdown(html_content, unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# GLOBAL CSS overrides and styling system
# -----------------------------------------------------------------------------
theme = st.session_state.theme
lang = st.session_state.lang

bg_color = "#0F172A" if theme == "dark" else "#F8FAFC"
sidebar_bg = "#1E293B" if theme == "dark" else "#FFFFFF"
border_color = "#334155" if theme == "dark" else "#E2E8F0"
text_primary = "#F8FAFC" if theme == "dark" else "#0F172A"
text_secondary = "#94A3B8" if theme == "dark" else "#64748B"
accent_color = "#6366F1" if theme == "dark" else "#4F46E5"
accent_hover = "#4F46E5" if theme == "dark" else "#4338CA"
accent_active = "#3730A3"

# Chart colors
chart_bg = "#1E293B" if theme == "dark" else "rgba(0,0,0,0)"
chart_text = "#F8FAFC" if theme == "dark" else "#0F172A"
chart_grid = "#334155" if theme == "dark" else "#E2E8F0"

direction_css = ""
if lang == "he":
    direction_css = """
        .stApp, [data-testid="stSidebar"] {
            direction: rtl !important;
            text-align: right !important;
        }
        /* Target alignment for text blocks and headings */
        .stMarkdown, .stSubheader, .stTitle, h1, h2, h3, h4, h5, h6, p, span, label, [data-testid="stWidgetLabel"] {
            text-align: right !important;
        }
    """

# Inject Dynamic CSS
st.markdown(f"""
    <style>
        /* Import Google Font */
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=Inter:wght@400;500;600;700&display=swap');
        
        /* Global App Overrides */
        .stApp {{
            background-color: {bg_color};
        }}
        
        html, body, .stApp, [data-testid="stSidebar"] {{
            font-family: 'Inter', sans-serif !important;
        }}
        
        h1, h2, h3, h4, h5, h6 {{
            font-family: 'Plus Jakarta Sans', sans-serif !important;
            font-weight: 700 !important;
            color: {text_primary} !important;
        }}
        
        /* Sidebar Styling */
        [data-testid="stSidebar"] {{
            background-color: {sidebar_bg};
            border-right: 1px solid {border_color};
        }}
        
        /* Form Card Containers */
        [data-testid="stForm"] {{
            background-color: {sidebar_bg} !important;
            border: 1px solid {border_color} !important;
            border-radius: 12px !important;
            padding: 1.5rem !important;
            box-shadow: 0 1px 3px rgba(0,0,0,0.02) !important;
            color: {text_primary} !important;
        }}
        
        /* Input Overrides */
        div[data-testid="stNumberInput"] input,
        div[data-testid="stTextInput"] input,
        div[data-testid="stTextArea"] textarea,
        div[data-testid="stSelectbox"] select,
        div[data-baseweb="select"] {{
            border-radius: 8px !important;
            border: 1px solid {border_color} !important;
            background-color: {sidebar_bg} !important;
            color: {text_primary} !important;
        }}
        
        /* Custom Button Styling */
        div.stButton > button {{
            background-color: {accent_color} !important;
            color: white !important;
            border-radius: 8px !important;
            border: 1px solid {accent_color} !important;
            font-weight: 600 !important;
            padding: 8px 16px !important;
            transition: all 0.2s ease !important;
        }}
        div.stButton > button:hover {{
            background-color: {accent_hover} !important;
            border-color: {accent_hover} !important;
        }}
        div.stButton > button:active {{
            background-color: {accent_active} !important;
        }}
        
        /* Primary/Danger Button Override */
        div.stButton > button[kind="primary"] {{
            background-color: #E11D48 !important;
            border-color: #E11D48 !important;
            color: white !important;
        }}
        div.stButton > button[kind="primary"]:hover {{
            background-color: #BE123C !important;
            border-color: #BE123C !important;
        }}
        
        /* Form Submit Button Override */
        button[data-testid="stFormSubmitButton"] {{
            background-color: {accent_color} !important;
            color: white !important;
            border-radius: 8px !important;
            border: 1px solid {accent_color} !important;
            font-weight: 600 !important;
            transition: all 0.2s ease !important;
        }}
        button[data-testid="stFormSubmitButton"]:hover {{
            background-color: {accent_hover} !important;
            border-color: {accent_hover} !important;
        }}
        
        /* Tabs Styling */
        .stTabs [data-baseweb="tab-list"] {{
            gap: 8px;
            border-bottom: 1px solid {border_color};
            padding-bottom: 4px;
        }}
        .stTabs [data-baseweb="tab"] {{
            height: 40px;
            background-color: transparent !important;
            border: none !important;
            border-bottom: 2px solid transparent !important;
            color: {text_secondary} !important;
            font-size: 14px !important;
            font-weight: 500 !important;
            padding: 8px 16px !important;
            transition: all 0.2s ease !important;
        }}
        .stTabs [aria-selected="true"] {{
            border-bottom: 2px solid {accent_color} !important;
            color: {accent_color} !important;
            font-weight: 600 !important;
        }}

        /* Texts & Labels */
        p, div, span, label, [data-testid="stWidgetLabel"] {{
            color: {text_secondary} !important;
        }}

        /* Sidebar Navigation Button Styling */
        [data-testid="stSidebar"] div.stButton > button[kind="primary"] {{
            background-color: {accent_color} !important;
            border-color: {accent_color} !important;
            color: white !important;
        }}
        [data-testid="stSidebar"] div.stButton > button[kind="primary"]:hover {{
            background-color: {accent_hover} !important;
            border-color: {accent_hover} !important;
        }}
        [data-testid="stSidebar"] div.stButton > button[kind="secondary"] {{
            background-color: transparent !important;
            border: 1px solid {border_color} !important;
            color: {text_primary} !important;
        }}
        [data-testid="stSidebar"] div.stButton > button[kind="secondary"]:hover {{
            border-color: {accent_color} !important;
            color: {accent_color} !important;
            background-color: transparent !important;
        }}
        
        {direction_css}
    </style>
""", unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# SIDEBAR NAVIGATION
# -----------------------------------------------------------------------------
st.sidebar.markdown(f"### {t('navigation')}")

nav_daily_type = "primary" if st.session_state.nav == "daily" else "secondary"
if st.sidebar.button(t("nav_daily"), type=nav_daily_type, width="stretch", key="nav_btn_daily"):
    st.session_state.nav = "daily"
    st.rerun()

nav_clients_type = "primary" if st.session_state.nav == "clients" else "secondary"
if st.sidebar.button(t("nav_clients"), type=nav_clients_type, width="stretch", key="nav_btn_clients"):
    st.session_state.nav = "clients"
    st.rerun()

st.sidebar.write("---")

# -----------------------------------------------------------------------------
# SIDEBAR PREFERENCES & SETTINGS
# -----------------------------------------------------------------------------
st.sidebar.markdown(f"### {t('settings')}")

lang_option = st.sidebar.selectbox(
    t("language"),
    options=["English", "עברית"],
    index=0 if lang == "en" else 1
)
new_lang = "en" if lang_option == "English" else "he"
if new_lang != lang:
    st.session_state.lang = new_lang
    st.rerun()

theme_option = st.sidebar.selectbox(
    t("theme"),
    options=[t("dark_mode"), t("light_mode")],
    index=0 if theme == "dark" else 1
)
new_theme = "dark" if theme_option == t("dark_mode") else "light"
if new_theme != theme:
    st.session_state.theme = new_theme
    st.rerun()

st.sidebar.write("---")

# -----------------------------------------------------------------------------
# ROUTED PAGES
# -----------------------------------------------------------------------------

# --- PAGE 1: DAILY PERFORMANCE TRACKER ---
if st.session_state.nav == "daily":
    # Sidebar log form (Daily)
    st.sidebar.markdown(f"### {t('sidebar_title')}")
    st.sidebar.write(t("sidebar_subtitle"))

    with st.sidebar.form("daily_entry_form", clear_on_submit=False):
        date_val = st.date_input(t("select_date"), datetime.date.today())
        total_calls = st.number_input(t("total_calls"), min_value=0, value=0, step=1)
        answered_calls = st.number_input(t("answered_calls"), min_value=0, value=0, step=1)
        offers_made = st.number_input(t("offers_made"), min_value=0, value=0, step=1)
        closed_deals = st.number_input(t("closed_deals"), min_value=0, value=0, step=1)
        total_revenue = st.number_input(t("total_revenue"), min_value=0.0, value=0.0, step=50.0, format="%.2f")
        notes = st.text_area(t("notes"), placeholder=t("notes_placeholder"))
        
        submit_btn = st.form_submit_button(t("save_entry"), width="stretch")

    if submit_btn:
        # Validation checks
        is_valid = True
        validation_messages = []
        
        if answered_calls > total_calls:
            validation_messages.append(t("validation_answered_calls"))
            is_valid = False
        if offers_made > answered_calls:
            validation_messages.append(t("validation_offers_made"))
            is_valid = False
        if closed_deals > offers_made:
            validation_messages.append(t("validation_closed_deals"))
            is_valid = False
            
        if is_valid:
            formatted_date = date_val.strftime("%Y-%m-%d")
            save_log(
                date=formatted_date,
                total_calls=int(total_calls),
                answered_calls=int(answered_calls),
                offers_made=int(offers_made),
                closed_deals=int(closed_deals),
                total_revenue=float(total_revenue),
                notes=notes
            )
            st.sidebar.success(t("saved_entry", date=formatted_date))
            st.rerun()
        else:
            for msg in validation_messages:
                st.sidebar.error(msg)

    # Main dashboard area
    st.markdown(f"""
    <div style="margin-bottom: 2rem; border-bottom: 1px solid {border_color}; padding-bottom: 1.5rem;">
        <h1 style='margin: 0; font-size: 2.25rem; font-weight: 800; color: {text_primary}; letter-spacing: -0.025em;'>{t('title')}</h1>
        <p style='margin: 6px 0 0 0; color: {text_secondary}; font-size: 1.05rem;'>{t('subtitle')}</p>
    </div>
    """, unsafe_allow_html=True)

    df = fetch_logs()

    if df.empty:
        st.info(t("welcome_msg"))
    else:
        # Calculations for Dashboard KPIs
        sum_rev = df['total_revenue'].sum()
        sum_calls = df['total_calls'].sum()
        sum_offers = df['offers_made'].sum()
        sum_deals = df['closed_deals'].sum()
        
        conversion_rate = (sum_deals / sum_calls * 100) if sum_calls > 0 else 0.0
        win_rate = (sum_deals / sum_offers * 100) if sum_offers > 0 else 0.0
        
        # Render KPIs
        kpi_col1, kpi_col2, kpi_col3 = st.columns(3)
        with kpi_col1:
            render_metric_card(
                label=t("total_rev_label"),
                value=f"${sum_rev:,.2f}",
                accent_color="#10B981",
                theme=theme
            )
        with kpi_col2:
            render_metric_card(
                label=t("conv_rate_label"),
                value=f"{conversion_rate:.1f}%",
                accent_color="#6366F1" if theme == "dark" else "#4F46E5",
                theme=theme
            )
        with kpi_col3:
            render_metric_card(
                label=t("win_rate_label"),
                value=f"{win_rate:.1f}%",
                accent_color="#EC4899",
                theme=theme
            )
            
        st.write("---")
        
        # Sort data chronologically for proper visualizations
        df_sorted = df.sort_values(by="date")
        
        # Streamlit Tabs
        tab_trends, tab_data, tab_manage = st.tabs([
            t("tab_trends"), 
            t("tab_data"), 
            t("tab_manage")
        ])
        
        with tab_trends:
            st.subheader(t("perf_visualizations"))
            
            # User selection to toggle metrics
            metric_to_plot = st.radio(
                t("select_view"),
                options=[t("view_deals"), t("view_revenue"), t("view_rates")],
                horizontal=True
            )
            
            if metric_to_plot == t("view_deals"):
                fig = px.line(
                    df_sorted,
                    x="date",
                    y="closed_deals",
                    markers=True,
                    title=t("chart_deals_title"),
                    labels={"date": t("date_col"), "closed_deals": t("chart_deals_y")}
                )
                fig.update_traces(
                    line=dict(color="#6366F1" if theme == "dark" else "#4F46E5", width=3),
                    marker=dict(size=8, color="#6366F1" if theme == "dark" else "#4F46E5", symbol="circle", line=dict(color="#ffffff" if theme == "light" else "#1E293B", width=1.5))
                )
                
            elif metric_to_plot == t("view_revenue"):
                fig = px.bar(
                    df_sorted,
                    x="date",
                    y="total_revenue",
                    title=t("chart_rev_title"),
                    labels={"date": t("date_col"), "total_revenue": t("chart_rev_y")}
                )
                fig.update_traces(
                    marker_color="#10B981",
                    marker_line_color="#059669",
                    marker_line_width=1,
                    opacity=0.9
                )
                
            else:
                # Rates analysis
                df_rates = df_sorted.copy()
                df_rates['conv_pct'] = (df_rates['closed_deals'] / df_rates['total_calls'].replace(0, 1)) * 100
                df_rates['win_pct'] = (df_rates['closed_deals'] / df_rates['offers_made'].replace(0, 1)) * 100
                
                fig = px.line(
                    df_rates,
                    x="date",
                    y=["conv_pct", "win_pct"],
                    markers=True,
                    title=t("chart_rates_title"),
                    color_discrete_map={"conv_pct": "#6366F1" if theme == "dark" else "#4F46E5", "win_pct": "#EC4899"},
                    labels={"value": t("chart_rates_y"), "date": t("date_col"), "variable": "Metric"}
                )
                names_dict = {"conv_pct": t("chart_conv_rate"), "win_pct": t("chart_win_rate")}
                fig.for_each_trace(lambda t_trace: t_trace.update(name=names_dict.get(t_trace.name, t_trace.name)))
                fig.update_traces(
                    line=dict(width=3),
                    marker=dict(size=8, symbol="circle", line=dict(color="#ffffff" if theme == "light" else "#1E293B", width=1.5))
                )
                
            fig.update_layout(
                plot_bgcolor=chart_bg,
                paper_bgcolor=chart_bg,
                xaxis=dict(
                    showgrid=True,
                    gridcolor=chart_grid,
                    gridwidth=1,
                    linecolor=chart_grid,
                    tickfont=dict(color=text_secondary)
                ),
                yaxis=dict(
                    showgrid=True,
                    gridcolor=chart_grid,
                    gridwidth=1,
                    linecolor=chart_grid,
                    tickfont=dict(color=text_secondary)
                ),
                font=dict(family="Inter", size=12, color=chart_text),
                title=dict(font=dict(family="Plus Jakarta Sans", size=16, color=chart_text, weight="bold")),
                legend=dict(
                    font=dict(size=11, color=text_secondary),
                    orientation="h",
                    yanchor="bottom",
                    y=1.02,
                    xanchor="right" if lang == "en" else "left",
                    x=1 if lang == "en" else 0
                ),
                margin=dict(l=20, r=20, t=60, b=20)
            )
            st.plotly_chart(fig, width="stretch")
            
        with tab_data:
            st.subheader(t("historical_records"))
            
            # Display clean view of the dataframe
            table_df = df_sorted.copy()
            
            # Translate column headers
            col_mapping = {
                "date": t("date_col"),
                "total_calls": t("total_calls"),
                "answered_calls": t("answered_calls"),
                "offers_made": t("offers_made"),
                "closed_deals": t("closed_deals"),
                "total_revenue": t("total_revenue"),
                "notes": t("notes")
            }
            
            table_df = table_df[["date", "total_calls", "answered_calls", "offers_made", "closed_deals", "total_revenue", "notes"]]
            table_df.columns = [col_mapping[col] for col in table_df.columns]
            table_df[t("total_revenue")] = table_df[t("total_revenue")].map(lambda val: f"${val:,.2f}")
            
            st.dataframe(table_df, width="stretch", hide_index=True)
            
        with tab_manage:
            st.subheader(t("manage_logs"))
            st.write(t("delete_desc"))
            
            available_dates = df_sorted['date'].tolist()[::-1] # Newest dates first
            delete_selection = st.selectbox(t("select_delete"), options=available_dates)
            
            confirm_btn = st.button(t("delete_btn"), type="primary", width="content")
            
            if confirm_btn:
                delete_log(delete_selection)
                st.success(t("deleted_msg", date=delete_selection))
                st.rerun()

# --- PAGE 2: CLIENT DATABASE & DEALS ---
else:
    # Main Header
    st.markdown(f"""
    <div style="margin-bottom: 2rem; border-bottom: 1px solid {border_color}; padding-bottom: 1.5rem;">
        <h1 style='margin: 0; font-size: 2.25rem; font-weight: 800; color: {text_primary}; letter-spacing: -0.025em;'>{t('client_list_title')}</h1>
        <p style='margin: 6px 0 0 0; color: {text_secondary}; font-size: 1.05rem;'>{t('subtitle')}</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Sidebar Filters (Client view - only shown/active on this navigation page)
    st.sidebar.markdown(f"### Filters" if lang == "en" else "### סינון")
    search_query = st.sidebar.text_input(t("search_label"), placeholder=t("search_placeholder"))
    
    filter_state = st.sidebar.selectbox(
        t("filter_deal"),
        options=[t("all"), t("closed_deal"), t("no_deal")]
    )
    
    df_clients = fetch_clients()
    
    # Create the client page tabs
    tab_records, tab_add, tab_edit = st.tabs([
        t("tab_client_records"),
        t("tab_add_client"),
        t("tab_edit_client")
    ])
    
    # --- TAB 1: CLIENT RECORDS ---
    with tab_records:
        st.subheader(t("client_list_title"))
        
        if df_clients.empty:
            st.info(t("no_clients_found"))
        else:
            df_filtered = df_clients.copy()
            
            # Apply search text filtering (case insensitive)
            if search_query.strip() != "":
                q = search_query.lower()
                df_filtered = df_filtered[
                    df_filtered['name'].str.lower().str.contains(q, na=False) |
                    df_filtered['city'].str.lower().str.contains(q, na=False) |
                    df_filtered['phone'].str.lower().str.contains(q, na=False) |
                    df_filtered['deal_details'].str.lower().str.contains(q, na=False)
                ]
                
            # Apply deal status filters
            if filter_state == t("closed_deal"):
                df_filtered = df_filtered[df_filtered['deal_closed'] == 1]
            elif filter_state == t("no_deal"):
                df_filtered = df_filtered[df_filtered['deal_closed'] == 0]
                
            if df_filtered.empty:
                st.info(t("no_clients_found"))
            else:
                display_df = df_filtered.copy()
                
                # Replace values with translations
                display_df['deal_closed'] = display_df['deal_closed'].map({1: t("yes"), 0: t("no")})
                display_df['deal_value'] = display_df['deal_value'].map(lambda val: f"${val:,.2f}" if pd.notnull(val) and val > 0 else "-")
                
                # Column translation mapping
                client_col_mapping = {
                    "id": t("id_col"),
                    "name": t("client_name"),
                    "phone": t("client_phone"),
                    "city": t("client_city"),
                    "deal_closed": t("deal_closed_q"),
                    "deal_value": t("deal_value"),
                    "deal_details": t("deal_details"),
                    "lost_reason": t("lost_reason"),
                    "notes": t("notes")
                }
                
                display_df = display_df[["id", "name", "phone", "city", "deal_closed", "deal_value", "deal_details", "lost_reason", "notes"]]
                display_df.columns = [client_col_mapping[col] for col in display_df.columns]
                
                selection_event = st.dataframe(
                    display_df,
                    width="stretch",
                    hide_index=True,
                    on_select="rerun",
                    selection_mode="multi-row"
                )
                
                selected_rows = selection_event.selection.rows
                if selected_rows:
                    if len(selected_rows) == 1:
                        # SINGLE EDIT & DELETE
                        selected_idx = selected_rows[0]
                        client_row = df_filtered.iloc[selected_idx]
                        edit_client_id = int(client_row['id'])
                        
                        st.markdown("---")
                        st.subheader(f"✏️ {t('edit_client_title')}: {client_row['name']}")
                        
                        # Renders editing widgets specifically for this selection
                        edit_name = st.text_input(t("client_name"), value=str(client_row['name']), key=f"tbl_e_name_{edit_client_id}")
                        edit_phone = st.text_input(t("client_phone"), value=str(client_row['phone']), key=f"tbl_e_phone_{edit_client_id}")
                        edit_city = st.text_input(t("client_city"), value=str(client_row['city']), key=f"tbl_e_city_{edit_client_id}")
                        
                        edit_closed_index = 0 if client_row['deal_closed'] == 1 else 1
                        edit_closed_val = st.selectbox(
                            t("deal_closed_q"),
                            options=[t("yes"), t("no")],
                            index=edit_closed_index,
                            key=f"tbl_e_closed_{edit_client_id}"
                        )
                        edit_closed = 1 if edit_closed_val == t("yes") else 0
                        
                        edit_value = 0.0
                        edit_details = ""
                        edit_lost_reason = ""
                        
                        if edit_closed == 1:
                            current_value = float(client_row['deal_value']) if pd.notnull(client_row['deal_value']) else 0.0
                            current_details = str(client_row['deal_details']) if pd.notnull(client_row['deal_details']) else ""
                            edit_value = st.number_input(t("deal_value"), min_value=0.0, value=current_value, step=10.0, format="%.2f", key=f"tbl_e_value_{edit_client_id}")
                            
                            # Fetch reusable products from the database table
                            products_list = fetch_products()
                            if current_details != "" and current_details not in products_list:
                                products_list.append(current_details)
                                
                            product_options = products_list + [t("create_new_product")]
                            
                            default_prod_index = 0
                            if current_details in product_options:
                                default_prod_index = product_options.index(current_details)
                                
                            edit_product_sel = st.selectbox(
                                t("deal_details"),
                                options=product_options,
                                index=default_prod_index,
                                key=f"tbl_e_product_sel_{edit_client_id}"
                            )
                            
                            if edit_product_sel == t("create_new_product"):
                                edit_details = st.text_input(t("new_product_name_label"), value="", key=f"tbl_e_new_product_{edit_client_id}")
                            else:
                                edit_details = edit_product_sel
                        else:
                            lost_options = [
                                t("lost_reason_price"),
                                t("lost_reason_comp"),
                                t("lost_reason_not_interested"),
                                t("lost_reason_no_budget"),
                                t("lost_reason_other")
                            ]
                            current_reason = str(client_row['lost_reason']) if pd.notnull(client_row['lost_reason']) else ""
                            
                            reason_index = 0
                            for i, opt in enumerate(lost_options):
                                if opt == current_reason:
                                    reason_index = i
                                    break
                            edit_lost_reason = st.selectbox(
                                t("lost_reason_q"),
                                options=lost_options,
                                index=reason_index,
                                key=f"tbl_e_lost_reason_{edit_client_id}"
                            )
                            
                        current_notes = str(client_row['notes']) if pd.notnull(client_row['notes']) else ""
                        edit_notes = st.text_area(t("notes"), value=current_notes, key=f"tbl_e_notes_{edit_client_id}")
                        
                        col_btn1, col_btn2 = st.columns(2)
                        
                        with col_btn1:
                            save_change_btn = st.button(t("save_changes"), width="stretch", key=f"tbl_e_save_btn_{edit_client_id}")
                            if save_change_btn:
                                if edit_name.strip() == "":
                                    st.error(t("empty_name_error"))
                                elif edit_closed == 1 and edit_details.strip() == "":
                                    st.error(t("empty_product_error"))
                                else:
                                    if edit_closed == 1 and edit_product_sel == t("create_new_product"):
                                        save_product(edit_details.strip())
                                        
                                    update_client(
                                        client_id=edit_client_id,
                                        name=edit_name,
                                        phone=edit_phone,
                                        city=edit_city,
                                        deal_closed=edit_closed,
                                        deal_value=float(edit_value),
                                        deal_details=edit_details.strip(),
                                        lost_reason=edit_lost_reason,
                                        notes=edit_notes
                                    )
                                    st.success(t("client_updated_success", name=edit_name))
                                    st.rerun()
                                    
                        with col_btn2:
                            confirm_del_btn = st.button(t("delete_client_btn"), type="primary", width="stretch", key=f"tbl_e_del_btn_{edit_client_id}")
                            if confirm_del_btn:
                                delete_client(edit_client_id)
                                st.success(t("client_deleted_msg", name=edit_name))
                                st.rerun()
                    else:
                        # BULK ACTIONS (Multiple rows selected)
                        selected_client_ids = [int(df_filtered.iloc[idx]['id']) for idx in selected_rows]
                        st.markdown("---")
                        st.subheader(f"⚙️ {t('bulk_delete_title')}")
                        st.info(t("selected_count", count=len(selected_client_ids)))
                        
                        bulk_del_btn = st.button(
                            t("delete_selected_btn", count=len(selected_client_ids)),
                            type="primary",
                            width="stretch",
                            key="tbl_bulk_delete_btn"
                        )
                        if bulk_del_btn:
                            delete_multiple_clients(selected_client_ids)
                            st.success(t("clients_deleted_success", count=len(selected_client_ids)))
                            st.rerun()
                else:
                    st.info(t("select_multiple_tip"))
                
    # --- TAB 2: ADD CLIENT ---
    with tab_add:
        st.subheader(t("add_client_title"))
        
        # Render clean form elements
        c_name = st.text_input(t("client_name"), value="", key="add_c_name")
        c_phone = st.text_input(t("client_phone"), value="", key="add_c_phone")
        c_city = st.text_input(t("client_city"), value="", key="add_c_city")
        
        c_closed_val = st.selectbox(
            t("deal_closed_q"),
            options=[t("yes"), t("no")],
            key="add_c_closed_val"
        )
        c_closed = 1 if c_closed_val == t("yes") else 0
        
        c_value = 0.0
        c_details = ""
        c_lost_reason = ""
        
        if c_closed == 1:
            c_value = st.number_input(t("deal_value"), min_value=0.0, value=0.0, step=10.0, format="%.2f", key="add_c_value")
            
            # Fetch reusable products from the database table
            products_list = fetch_products()
            product_options = products_list + [t("create_new_product")]
            
            c_product_sel = st.selectbox(
                t("deal_details"),
                options=product_options,
                key="add_c_product_sel"
            )
            
            if c_product_sel == t("create_new_product"):
                c_details = st.text_input(t("new_product_name_label"), value="", key="add_c_new_product")
            else:
                c_details = c_product_sel
        else:
            c_lost_reason = st.selectbox(
                t("lost_reason_q"),
                options=[
                    t("lost_reason_price"),
                    t("lost_reason_comp"),
                    t("lost_reason_not_interested"),
                    t("lost_reason_no_budget"),
                    t("lost_reason_other")
                ],
                key="add_c_lost_reason"
            )
            
        c_notes = st.text_area(t("notes"), placeholder=t("notes_placeholder"), key="add_c_notes")
        
        save_btn = st.button(t("save_entry"), width="stretch", key="add_c_save_btn")
        if save_btn:
            if c_name.strip() == "":
                st.error(t("empty_name_error"))
            elif c_closed == 1 and c_details.strip() == "":
                st.error(t("empty_product_error"))
            else:
                # If a new custom product was entered, register it in the products database
                if c_closed == 1 and c_product_sel == t("create_new_product"):
                    save_product(c_details.strip())
                    
                save_client(
                    name=c_name,
                    phone=c_phone,
                    city=c_city,
                    deal_closed=c_closed,
                    deal_value=float(c_value),
                    deal_details=c_details.strip(),
                    lost_reason=c_lost_reason,
                    notes=c_notes
                )
                st.success(t("client_added_success", name=c_name))
                st.rerun()
                
    # --- TAB 3: EDIT CLIENT DETAILS ---
    with tab_edit:
        st.subheader(t("edit_client_title"))
        
        if df_clients.empty:
            st.info(t("no_clients_found"))
        else:
            # Build list options of clients for selection
            client_options = {
                row['id']: f"ID {row['id']}: {row['name']}"
                for _, row in df_clients.iterrows()
            }
            
            edit_client_id = st.selectbox(
                t("select_client_to_edit"),
                options=list(client_options.keys()),
                format_func=lambda x: client_options[x],
                key="edit_client_select"
            )
            
            # Fetch active client record row
            client_row = df_clients[df_clients['id'] == edit_client_id].iloc[0]
            
            # Form elements pre-populated with active record details
            edit_name = st.text_input(t("client_name"), value=str(client_row['name']), key=f"e_name_{edit_client_id}")
            edit_phone = st.text_input(t("client_phone"), value=str(client_row['phone']), key=f"e_phone_{edit_client_id}")
            edit_city = st.text_input(t("client_city"), value=str(client_row['city']), key=f"e_city_{edit_client_id}")
            
            edit_closed_index = 0 if client_row['deal_closed'] == 1 else 1
            edit_closed_val = st.selectbox(
                t("deal_closed_q"),
                options=[t("yes"), t("no")],
                index=edit_closed_index,
                key=f"e_closed_{edit_client_id}"
            )
            edit_closed = 1 if edit_closed_val == t("yes") else 0
            
            edit_value = 0.0
            edit_details = ""
            edit_lost_reason = ""
            
            if edit_closed == 1:
                current_value = float(client_row['deal_value']) if pd.notnull(client_row['deal_value']) else 0.0
                current_details = str(client_row['deal_details']) if pd.notnull(client_row['deal_details']) else ""
                edit_value = st.number_input(t("deal_value"), min_value=0.0, value=current_value, step=10.0, format="%.2f", key=f"e_value_{edit_client_id}")
                
                # Fetch reusable products from the database table
                products_list = fetch_products()
                # Ensure the current client details product is in options (in case it was typed in manually in a previous build)
                if current_details != "" and current_details not in products_list:
                    products_list.append(current_details)
                    
                product_options = products_list + [t("create_new_product")]
                
                # Match current selection index
                default_prod_index = 0
                if current_details in product_options:
                    default_prod_index = product_options.index(current_details)
                    
                edit_product_sel = st.selectbox(
                    t("deal_details"),
                    options=product_options,
                    index=default_prod_index,
                    key=f"e_product_sel_{edit_client_id}"
                )
                
                if edit_product_sel == t("create_new_product"):
                    edit_details = st.text_input(t("new_product_name_label"), value="", key=f"e_new_product_{edit_client_id}")
                else:
                    edit_details = edit_product_sel
            else:
                lost_options = [
                    t("lost_reason_price"),
                    t("lost_reason_comp"),
                    t("lost_reason_not_interested"),
                    t("lost_reason_no_budget"),
                    t("lost_reason_other")
                ]
                current_reason = str(client_row['lost_reason']) if pd.notnull(client_row['lost_reason']) else ""
                
                # Match current reason index
                reason_index = 0
                for i, opt in enumerate(lost_options):
                    if opt == current_reason:
                        reason_index = i
                        break
                edit_lost_reason = st.selectbox(
                    t("lost_reason_q"),
                    options=lost_options,
                    index=reason_index,
                    key=f"e_lost_reason_{edit_client_id}"
                )
                
            current_notes = str(client_row['notes']) if pd.notnull(client_row['notes']) else ""
            edit_notes = st.text_area(t("notes"), value=current_notes, key=f"e_notes_{edit_client_id}")
            
            # Button Actions in columns: Left for save edits, Right for delete
            col_btn1, col_btn2 = st.columns(2)
            
            with col_btn1:
                save_change_btn = st.button(t("save_changes"), width="stretch", key=f"e_save_btn_{edit_client_id}")
                if save_change_btn:
                    if edit_name.strip() == "":
                        st.error(t("empty_name_error"))
                    elif edit_closed == 1 and edit_details.strip() == "":
                        st.error(t("empty_product_error"))
                    else:
                        # Register product in database if it was a new custom entry
                        if edit_closed == 1 and edit_product_sel == t("create_new_product"):
                            save_product(edit_details.strip())
                            
                        update_client(
                            client_id=edit_client_id,
                            name=edit_name,
                            phone=edit_phone,
                            city=edit_city,
                            deal_closed=edit_closed,
                            deal_value=float(edit_value),
                            deal_details=edit_details.strip(),
                            lost_reason=edit_lost_reason,
                            notes=edit_notes
                        )
                        st.success(t("client_updated_success", name=edit_name))
                        st.rerun()
                        
            with col_btn2:
                confirm_del_btn = st.button(t("delete_client_btn"), type="primary", width="stretch", key=f"e_del_btn_{edit_client_id}")
                if confirm_del_btn:
                    delete_client(edit_client_id)
                    st.success(t("client_deleted_msg", name=edit_name))
                    st.rerun()
