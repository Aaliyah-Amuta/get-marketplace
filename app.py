
import streamlit as st
import sqlite3
import hashlib
import secrets
from pathlib import Path
from datetime import datetime

# ==========================================
# GET - GLOBAL AGRICULTURAL MARKETPLACE
# ==========================================

st.set_page_config(
    page_title="GET | Agricultural Marketplace",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="collapsed"
)

DB = Path(__file__).parent / "GET_database.db"
UPLOADS = Path(__file__).parent / "GET_uploads"
UPLOADS.mkdir(exist_ok=True)

# ---------------- DESIGN ----------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');

:root {
    --green: #087443;
    --deep: #06452B;
    --gold: #E8B735;
    --cream: #FFF9E9;
    --white: #FFFEFA;
    --muted: #788276;
}

.stApp {
    background: var(--cream);
    color: #243128;
    font-family: 'DM Sans', sans-serif;
}

[data-testid="stSidebar"] {
    display: none;
}

header[data-testid="stHeader"] {
    background: var(--cream);
}

.block-container {
    max-width: 1100px;
    padding: 1.5rem 1rem 5rem;
}

h1, h2, h3 {
    color: var(--deep);
}

.get-logo {
    font-size: 42px;
    font-weight: 800;
    color: var(--green);
    letter-spacing: -2px;
}

.get-subtitle {
    color: var(--muted);
    font-size: 13px;
}

.get-hero {
    background: linear-gradient(120deg, #06452B, #087443);
    color: white;
    padding: 30px;
    border-radius: 22px;
    margin: 20px 0;
}

.get-hero h1, .get-hero h2, .get-hero p {
    color: white !important;
}

.get-gold {
    background: var(--gold);
    color: #292313;
    padding: 9px 19px;
    border-radius: 30px;
    display: inline-block;
    font-weight: 800;
}

.get-card {
    background: var(--white);
    border: 1px solid #EEE5D2;
    padding: 18px;
    border-radius: 16px;
    margin-bottom: 14px;
    box-shadow: 0 4px 14px rgba(0,0,0,0.035);
}

.get-price {
    color: var(--green);
    font-weight: 800;
    font-size: 19px;
}

.get-muted {
    color: var(--muted);
    font-size: 13px;
}

.get-heading {
    color: var(--deep);
    font-size: 21px;
    font-weight: 800;
    margin: 22px 0 12px;
}

div.stButton > button {
    background: var(--white);
    color: var(--deep);
    border: 1px solid #E8DFC9;
    border-radius: 12px;
    min-height: 43px;
    font-weight: 700;
}

div.stButton > button:hover {
    border-color: var(--gold);
    color: var(--green);
}

div.stButton > button[kind="primary"] {
    background: var(--gold) !important;
    color: #292313 !important;
    border: 1px solid var(--gold) !important;
}

div[data-testid="stFormSubmitButton"] button {
    background: var(--green) !important;
    color: white !important;
    border-radius: 12px;
    border: none;
    min-height: 45px;
    font-weight: 800;
}

.stTextInput input,
.stTextArea textarea,
.stNumberInput input {
    background: var(--white) !important;
    border-radius: 10px !important;
}

[data-testid="stFileUploader"] {
    background: var(--white);
    border: 1px dashed #D7BD73;
    border-radius: 13px;
    padding: 10px;
}

[data-testid="stMetric"] {
    background: var(--white);
    border: 1px solid #EEE5D2;
    border-radius: 13px;
    padding: 13px;
}

hr {
    border-color: #EEE5D2;
}

@media(max-width: 650px) {
    .block-container {
        padding-left: 12px;
        padding-right: 12px;
    }
    .get-hero {
        padding: 22px;
    }
}
</style>
""", unsafe_allow_html=True)


# ---------------- DATABASE ----------------

def connect():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con


def setup_database():
    with connect() as con:
        con.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT,
            location TEXT,
            phone TEXT DEFAULT '',
            business TEXT DEFAULT '',
            registration TEXT DEFAULT ''
        );

        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            seller_id INTEGER,
            name TEXT,
            category TEXT,
            quantity TEXT,
            price REAL,
            location TEXT,
            description TEXT,
            photo TEXT,
            created TEXT
        );

        CREATE TABLE IF NOT EXISTS requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            buyer_id INTEGER,
            name TEXT,
            quantity TEXT,
            location TEXT,
            details TEXT,
            created TEXT
        );

        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sender INTEGER,
            receiver INTEGER,
            message TEXT,
            created TEXT
        );
        """)


setup_database()


def run(sql, values=()):
    with connect() as con:
        cur = con.execute(sql, values)
        con.commit()
        return cur.lastrowid


def get(sql, values=()):
    with connect() as con:
        return con.execute(sql, values).fetchall()


def password_hash(password, salt=None):
    salt = salt or secrets.token_hex(16)
    hashed = hashlib.pbkdf2_hmac(
        "sha256", password.encode(), salt.encode(), 150000
    ).hex()
    return salt + "$" + hashed


def check_password(password, saved):
    try:
        salt, hashed = saved.split("$", 1)
        return secrets.compare_digest(
            password_hash(password, salt), saved
        )
    except Exception:
        return False


def now():
    return datetime.now().strftime("%d %b %Y, %H:%M")


def naira(value):
    return "₦{:,.0f}".format(value)


# ---------------- SESSION ----------------

if "user" not in st.session_state:
    st.session_state.user = None

if "page" not in st.session_state:
    st.session_state.page = "Home"


def go(page):
    st.session_state.page = page
    st.rerun()


# ---------------- BRAND ----------------

def brand():
    st.markdown("""
    <div class="get-logo">🌱 GET</div>
    <div class="get-subtitle">
    THE GLOBAL AGRICULTURAL MARKETPLACE
    </div>
    """, unsafe_allow_html=True)


# ---------------- AUTHENTICATION ----------------

def authentication():
    left, right = st.columns(2, gap="large")

    with left:
        st.markdown("""
        <div class="get-hero" style="min-height:350px">
            <div style="font-size:45px">🌱</div>
            <h1 style="font-size:55px">GET</h1>
            <h2>The Global Agricultural Marketplace</h2>
            <p>Buy. Sell. Connect. Grow.</p>
            <br>
            <span class="get-gold">GROWING TRADE TOGETHER</span>
        </div>
        """, unsafe_allow_html=True)

    with right:
        brand()

        login_tab, register_tab = st.tabs(
            ["Sign in", "Create account"]
        )

        with login_tab:
            with st.form("login"):
                email = st.text_input("Email address")
                password = st.text_input(
                    "Password", type="password"
                )
                submit = st.form_submit_button(
                    "Sign in", use_container_width=True
                )

            if submit:
                users = get(
                    "SELECT * FROM users WHERE email=?",
                    (email.strip().lower(),)
                )

                if users and check_password(
                    password, users[0]["password"]
                ):
                    st.session_state.user = dict(users[0])
                    go("Home")
                else:
                    st.error("Incorrect email or password.")

        with register_tab:
            with st.form("register"):
                name = st.text_input("Full name")
                email = st.text_input("Email address")
                password = st.text_input(
                    "Create password (minimum 10 characters)",
                    type="password"
                )
                role = st.selectbox(
                    "I want to", ["Both", "Buy", "Sell"]
                )
                location = st.text_input(
                    "Your location",
                    placeholder="e.g. Kano, Nigeria"
                )
                agree = st.checkbox(
                    "I agree to use GET responsibly."
                )

                submit = st.form_submit_button(
                    "Create account", use_container_width=True
                )

            if submit:
                if not name or not email or not password or not location:
                    st.error("Please complete all required fields.")
                elif len(password) < 10:
                    st.error("Password must have at least 10 characters.")
                elif not agree:
                    st.error("Please accept the terms.")
                else:
                    try:
                        user_id = run("""
                        INSERT INTO users
                        (name,email,password,role,location)
                        VALUES(?,?,?,?,?)
                        """, (
                            name.strip(),
                            email.strip().lower(),
                            password_hash(password),
                            role,
                            location.strip()
                        ))

                        user = get(
                            "SELECT * FROM users WHERE id=?",
                            (user_id,)
                        )[0]

                        st.session_state.user = dict(user)
                        go("Home")

                    except sqlite3.IntegrityError:
                        st.error("This email already has an account.")


# ---------------- PRODUCT CARD ----------------

def product_card(product):
    seller = get(
        "SELECT name FROM users WHERE id=?",
        (product["seller_id"],)
    )

    col1, col2 = st.columns([1, 2.5])

    with col1:
        if product["photo"] and Path(product["photo"]).exists():
            st.image(product["photo"], use_container_width=True)
        else:
            st.markdown(
                "<div class='get-card' style='font-size:40px;text-align:center'>🌾</div>",
                unsafe_allow_html=True
            )

    with col2:
        st.markdown(
            f"<b>{product['name']}</b>",
            unsafe_allow_html=True
        )
        st.markdown(
            f"<div class='get-price'>{naira(product['price'])}</div>",
            unsafe_allow_html=True
        )
        st.markdown(
            f"<div class='get-muted'>{product['quantity']} · "
            f"{product['category']} · {product['location']}</div>",
            unsafe_allow_html=True
        )

        if seller:
            st.caption("Seller: " + seller[0]["name"])

        if product["description"]:
            st.write(product["description"])

        if st.session_state.user["id"] != product["seller_id"]:
            if st.button(
                "Contact seller",
                key="contact_" + str(product["id"])
            ):
                st.session_state.recipient = product["seller_id"]
                go("Messages")

    st.markdown("---")


# ---------------- HOME ----------------

def home_page():
    user = st.session_state.user

    brand()

    st.markdown(f"""
    <div class="get-hero">
        <p>WELCOME BACK, {user['name'].split()[0].upper()}</p>
        <h1>Let's grow together.</h1>
        <p>Discover agricultural products and connect with suppliers.</p>
        <span class="get-gold">BUY · SELL · CONNECT</span>
    </div>
    """, unsafe_allow_html=True)

    search, button = st.columns([4, 1])

    with search:
        term = st.text_input(
            "Search products",
            placeholder="Search crops, livestock, supplies..."
        )

    with button:
        st.write("")
        if st.button("Search", type="primary"):
            st.session_state.search_term = term
            go("Search")

    st.markdown(
        "<div class='get-heading'>Explore GET</div>",
        unsafe_allow_html=True
    )

    columns = st.columns(4)

    shortcuts = [
        ("Buy products", "Search"),
        ("Sell products", "Sell"),
        ("Buyer requests", "Requests"),
        ("My profile", "Profile")
    ]

    for col, (label, destination) in zip(columns, shortcuts):
        with col:
            if st.button(label, use_container_width=True):
                go(destination)

    st.markdown(
        "<div class='get-heading'>Featured products</div>",
        unsafe_allow_html=True
    )

    products = get(
        "SELECT * FROM products ORDER BY id DESC LIMIT 8"
    )

    if products:
        for product in products:
            product_card(product)
    else:
        st.info("No products listed yet. Be the first to sell!")

    st.markdown(
        "<div class='get-heading'>Latest buyer requests</div>",
        unsafe_allow_html=True
    )

    requests = get(
        "SELECT * FROM requests ORDER BY id DESC LIMIT 4"
    )

    if requests:
        for item in requests:
            st.markdown(f"""
            <div class="get-card">
                <b>{item['name']}</b>
                <p>{item['quantity']} · {item['location']}</p>
                <span class="get-muted">{item['details']}</span>
            </div>
            """, unsafe_allow_html=True)


# ---------------- SEARCH ----------------

def search_page():
    st.markdown(
        "<div class='get-heading'>Find agricultural products</div>",
        unsafe_allow_html=True
    )

    term = st.text_input(
        "Search",
        value=st.session_state.get("search_term", ""),
        placeholder="Search maize, rice, tomatoes..."
    )

    category = st.selectbox(
        "Category",
        [
            "All", "Grains", "Vegetables", "Fruits",
            "Livestock", "Seeds", "Fertiliser",
            "Equipment", "Other"
        ]
    )

    sql = "SELECT * FROM products WHERE 1=1"
    values = []

    if term.strip():
        sql += " AND (name LIKE ? OR location LIKE ? OR description LIKE ?)"
        values.extend([
            "%" + term + "%",
            "%" + term + "%",
            "%" + term + "%"
        ])

    if category != "All":
        sql += " AND category=?"
        values.append(category)

    sql += " ORDER BY id DESC"

    products = get(sql, tuple(values))

    st.caption(str(len(products)) + " products found.")

    if products:
        for product in products:
            product_card(product)
    else:
        st.info("No matching products found.")


# ---------------- SELL ----------------

def sell_page():
    st.markdown(
        "<div class='get-heading'>Sell a product</div>",
        unsafe_allow_html=True
    )

    st.write("List your agricultural products on GET.")

    with st.form("sell_product"):
        name = st.text_input(
            "Product name",
            placeholder="e.g. Yellow maize"
        )

        category = st.selectbox(
            "Category",
            [
                "Grains", "Vegetables", "Fruits",
                "Livestock", "Seeds", "Fertiliser",
                "Equipment", "Other"
            ]
        )

        quantity = st.text_input(
            "Quantity available",
            placeholder="e.g. 50 bags or 200 kg"
        )

        price = st.number_input(
            "Price in naira",
            min_value=0,
            step=500
        )

        location = st.text_input(
            "Product location",
            value=st.session_state.user["location"]
        )

        description = st.text_area(
            "Description (optional)"
        )

        photo = st.file_uploader(
            "Upload product photo (optional)",
            type=["jpg", "jpeg", "png", "webp"]
        )

        submit = st.form_submit_button(
            "List product", use_container_width=True
        )

    if submit:
        if not name or not quantity or not location or price <= 0:
            st.error("Please complete the required fields.")
        else:
            photo_path = ""

            if photo:
                filename = (
                    "product_" +
                    secrets.token_hex(8) +
                    "_" + Path(photo.name).name
                )

                photo_path = str(UPLOADS / filename)
                Path(photo_path).write_bytes(photo.getbuffer())

            run("""
            INSERT INTO products
            (seller_id,name,category,quantity,price,location,
             description,photo,created)
            VALUES(?,?,?,?,?,?,?,?,?)
            """, (
                st.session_state.user["id"],
                name.strip(),
                category,
                quantity.strip(),
                price,
                location.strip(),
                description.strip(),
                photo_path,
                now()
            ))

            st.success("Your product has been listed!")
            st.rerun()


# ---------------- BUYER REQUESTS ----------------

def requests_page():
    st.markdown(
        "<div class='get-heading'>Buyer requests</div>",
        unsafe_allow_html=True
    )

    with st.expander("＋ Post a buyer request"):
        with st.form("new_request"):
            name = st.text_input(
                "What product do you need?"
            )

            quantity = st.text_input(
                "Quantity needed",
                placeholder="e.g. 100 kg"
            )

            location = st.text_input(
                "Your location",
                value=st.session_state.user["location"]
            )

            details = st.text_area(
                "Additional details (optional)"
            )

            submit = st.form_submit_button(
                "Publish request", use_container_width=True
            )

        if submit:
            if not name or not quantity or not location:
                st.error("Complete the required fields.")
            else:
                run("""
                INSERT INTO requests
                (buyer_id,name,quantity,location,details,created)
                VALUES(?,?,?,?,?,?)
                """, (
                    st.session_state.user["id"],
                    name.strip(),
                    quantity.strip(),
                    location.strip(),
                    details.strip(),
                    now()
                ))

                st.success("Your request has been published.")
                st.rerun()

    requests = get(
        "SELECT * FROM requests ORDER BY id DESC"
    )

    if not requests:
        st.info("There are no buyer requests yet.")

    for item in requests:
        buyer = get(
            "SELECT name FROM users WHERE id=?",
            (item["buyer_id"],)
        )

        st.markdown(f"""
        <div class="get-card">
            <b>{item['name']}</b>
            <p>{item['quantity']} · {item['location']}</p>
            <p>{item['details']}</p>
            <span class="get-muted">
                Posted by {buyer[0]['name'] if buyer else 'GET member'}
            </span>
        </div>
        """, unsafe_allow_html=True)


# ---------------- MESSAGES ----------------

def messages_page():
    st.markdown(
        "<div class='get-heading'>Messages</div>",
        unsafe_allow_html=True
    )

    people = get(
        "SELECT id,name,location FROM users WHERE id != ? ORDER BY name",
        (st.session_state.user["id"],)
    )

    if not people:
        st.info("Other GET members will appear here when they join.")
        return

    people_map = {
        f"{p['name']} — {p['location']}": p["id"]
        for p in people
    }

    labels = list(people_map.keys())

    default_id = st.session_state.pop("recipient", None)

    default_index = 0
    if default_id:
        for index, label in enumerate(labels):
            if people_map[label] == default_id:
                default_index = index
                break

    recipient = st.selectbox(
        "Choose a member",
        labels,
        index=default_index
    )

    receiver_id = people_map[recipient]

    history = get("""
        SELECT * FROM messages
        WHERE (sender=? AND receiver=?)
        OR (sender=? AND receiver=?)
        ORDER BY id
    """, (
        st.session_state.user["id"],
        receiver_id,
        receiver_id,
        st.session_state.user["id"]
    ))

    for message in history:
        sender = (
            "You"
            if message["sender"] == st.session_state.user["id"]
            else recipient.split(" — ")[0]
        )

        st.markdown(f"""
        <div class="get-card">
            <b>{sender}</b>
            <p>{message['message']}</p>
            <span class="get-muted">{message['created']}</span>
        </div>
        """, unsafe_allow_html=True)

    with st.form("send_message", clear_on_submit=True):
        message = st.text_area("Write a message")
        submit = st.form_submit_button(
            "Send message", use_container_width=True
        )

    if submit:
        if message.strip():
            run("""
            INSERT INTO messages
            (sender,receiver,message,created)
            VALUES(?,?,?,?)
            """, (
                st.session_state.user["id"],
                receiver_id,
                message.strip(),
                now()
            ))

            st.rerun()
        else:
            st.warning("Write a message first.")


# ---------------- PROFILE ----------------

def profile_page():
    user = st.session_state.user

    st.markdown(
        "<div class='get-heading'>My profile</div>",
        unsafe_allow_html=True
    )

    st.markdown(f"""
    <div class="get-hero">
        <h2>{user['name']}</h2>
        <p>{user['email']}</p>
        <p>{user['location']} · {user['role']}</p>
        <span class="get-gold">GET MEMBER</span>
    </div>
    """, unsafe_allow_html=True)

    product_count = get(
        "SELECT COUNT(*) AS total FROM products WHERE seller_id=?",
        (user["id"],)
    )[0]["total"]

    request_count = get(
        "SELECT COUNT(*) AS total FROM requests WHERE buyer_id=?",
        (user["id"],)
    )[0]["total"]

    c1, c2 = st.columns(2)
    c1.metric("My listings", product_count)
    c2.metric("My requests", request_count)

    with st.expander("Edit business information"):
        with st.form("business_details"):
            business = st.text_input("Business name (optional)")
            registration = st.text_input(
                "CAC / registration number (optional)"
            )
            phone = st.text_input("Phone number")

            submit = st.form_submit_button(
                "Save details", use_container_width=True
            )

        if submit:
            run("""
            UPDATE users
            SET business=?, registration=?, phone=?
            WHERE id=?
            """, (
                business.strip(),
                registration.strip(),
                phone.strip(),
                user["id"]
            ))

            st.session_state.user = dict(
                get("SELECT * FROM users WHERE id=?", (user["id"],))[0]
            )

            st.success("Profile updated.")
            st.rerun()

    st.markdown(
        "<div class='get-heading'>My products</div>",
        unsafe_allow_html=True
    )

    mine = get(
        "SELECT * FROM products WHERE seller_id=? ORDER BY id DESC",
        (user["id"],)
    )

    if mine:
        for product in mine:
            st.markdown(f"""
            <div class="get-card">
                <b>{product['name']}</b>
                <div class="get-price">{naira(product['price'])}</div>
                <span class="get-muted">
                    {product['quantity']} · {product['location']}
                </span>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.info("You have not listed any products yet.")

    if st.button("Sign out"):
        st.session_state.user = None
        st.session_state.page = "Home"
        st.rerun()


# ---------------- MAIN APP ----------------

if not st.session_state.user:
    authentication()

else:
    page = st.session_state.page

    pages = {
        "Home": home_page,
        "Search": search_page,
        "Sell": sell_page,
        "Requests": requests_page,
        "Messages": messages_page,
        "Profile": profile_page
    }

    pages.get(page, home_page)()

    st.markdown("---")

    st.markdown(
        "<div style='text-align:center;color:#788276;font-size:12px'>"
        "GET · Buy. Sell. Connect. Grow."
        "</div>",
        unsafe_allow_html=True
    )

    # Bottom navigation
    nav = st.columns(5)

    navigation = [
        ("⌂", "Home"),
        ("⌕", "Search"),
        ("＋", "Sell"),
        ("✉", "Messages"),
        ("○", "Profile")
    ]

    for col, (symbol, label) in zip(nav, navigation):
        with col:
            if st.button(
                symbol + "\n" + label,
                key="nav_" + label,
                use_container_width=True,
                type="primary" if page == label else "secondary"
            ):
                go(label)
