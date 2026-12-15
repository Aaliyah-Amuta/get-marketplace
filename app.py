import re
import uuid
from pathlib import Path
from datetime import datetime

import streamlit as st
from supabase import create_client

# ==========================================
# GET - GLOBAL AGRICULTURAL MARKETPLACE
# ==========================================

st.set_page_config(
    page_title="GET | Agricultural Marketplace",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ---------------- SUPABASE CONNECTION ----------------

@st.cache_resource
def get_supabase_client():
    url = st.secrets.get("SUPABASE_URL", "")
    key = st.secrets.get("SUPABASE_KEY", "")
    if not url or not key:
        return None
    return create_client(url, key)

try:
    supabase = get_supabase_client()
except Exception:
    supabase = None
    st.error("GET could not connect to its database. Check the Supabase settings in Streamlit Secrets.")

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

[data-testid="stSidebar"] { display: none; }
header[data-testid="stHeader"] { background: var(--cream); }
.block-container { max-width: 1100px; padding: 1.5rem 1rem 5rem; }
h1, h2, h3 { color: var(--deep); }
.get-logo { font-size: 42px; font-weight: 800; color: var(--green); letter-spacing: -2px; }
.get-subtitle { color: var(--muted); font-size: 13px; letter-spacing: .4px; }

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
.stNumberInput input,
.stSelectbox div[data-baseweb="select"] {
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

hr { border-color: #EEE5D2; }

.get-empty-photo {
    min-height: 145px;
    border: 1px solid #EEE5D2;
    border-radius: 14px;
    background: #F4F0E5;
    display: flex;
    align-items: center;
    justify-content: center;
    color: #788276;
    font-size: 14px;
}

@media(max-width: 650px) {
    .block-container {
        padding-left: 12px;
        padding-right: 12px;
    }

    .get-hero { padding: 22px; }
    .get-logo { font-size: 36px; }
}
</style>
""", unsafe_allow_html=True)

# ---------------- SESSION ----------------

for key, default in {
    "user": None,
    "page": "Home",
    "access_token": None,
    "refresh_token": None,
    "search_term": "",
    "recipient": None,
}.items():
    if key not in st.session_state:
        st.session_state[key] = default


def go(page):
    st.session_state.page = page
    st.rerun()


def data_rows(response):
    return response.data or []


def get_profile(user_id):
    result = (
        supabase.table("profiles")
        .select("*")
        .eq("id", user_id)
        .limit(1)
        .execute()
    )
    rows = data_rows(result)
    return rows[0] if rows else None


def current_user_from_session():
    if not st.session_state.access_token or not st.session_state.refresh_token:
        return None

    try:
        supabase.auth.set_session(
            st.session_state.access_token,
            st.session_state.refresh_token
        )

        auth_user = supabase.auth.get_user().user

        if not auth_user:
            return None

        profile = get_profile(auth_user.id)

        if not profile:
            return None

        return {
            **profile,
            "id": auth_user.id,
            "email": auth_user.email or ""
        }

    except Exception:
        return None


def set_authenticated_user(auth_response):
    session = getattr(auth_response, "session", None)
    auth_user = getattr(auth_response, "user", None)

    if not session or not auth_user:
        return False

    st.session_state.access_token = session.access_token
    st.session_state.refresh_token = session.refresh_token

    profile = get_profile(auth_user.id)

    if not profile:
        metadata = getattr(auth_user, "user_metadata", {}) or {}

        profile_data = {
            "id": auth_user.id,
            "full_name": metadata.get("full_name", "GET member"),
            "role": metadata.get("role", "Both"),
            "location": metadata.get("location", ""),
            "business_name": "",
            "registration_number": "",
            "phone": ""
        }

        supabase.table("profiles").upsert(profile_data).execute()
        profile = get_profile(auth_user.id) or profile_data

    st.session_state.user = {
        **profile,
        "id": auth_user.id,
        "email": auth_user.email or ""
    }

    return True


def refresh_user_profile():
    user = st.session_state.user

    if not user:
        return

    profile = get_profile(user["id"])

    if profile:
        st.session_state.user = {
            **profile,
            "id": user["id"],
            "email": user.get("email", "")
        }


def fetch_products(limit=None, seller_id=None):
    query = (
        supabase.table("products")
        .select("*")
        .order("created_at", desc=True)
    )

    if seller_id:
        query = query.eq("seller_id", seller_id)

    if limit:
        query = query.limit(limit)

    return data_rows(query.execute())


def fetch_requests(limit=None):
    query = (
        supabase.table("buyer_requests")
        .select("*")
        .order("created_at", desc=True)
    )

    if limit:
        query = query.limit(limit)

    return data_rows(query.execute())


def get_person(user_id):
    try:
        return get_profile(user_id)
    except Exception:
        return None


def person_name(user_id):
    profile = get_person(user_id)
    return profile.get("full_name", "GET member") if profile else "GET member"


def naira(value):
    try:
        return "₦{:,.0f}".format(float(value or 0))
    except (TypeError, ValueError):
        return "Price not set"


def display_date(value):
    if not value:
        return ""

    try:
        return datetime.fromisoformat(
            str(value).replace("Z", "+00:00")
        ).strftime("%d %b %Y, %H:%M")
    except Exception:
        return str(value)


def product_images(product):
    urls = product.get("image_urls") or []

    if isinstance(urls, str):
        urls = [urls] if urls else []

    if not urls and product.get("image_url"):
        urls = [product["image_url"]]

    return [url for url in urls if url]


# Restore the signed-in session after Streamlit reruns.

if supabase and st.session_state.user is None and st.session_state.access_token:
    st.session_state.user = current_user_from_session()


# ---------------- BRAND ----------------

def brand():
    st.markdown("""
    <div class="get-logo">GET</div>
    <div class="get-subtitle">THE GLOBAL AGRICULTURAL MARKETPLACE</div>
    """, unsafe_allow_html=True)


# ---------------- AUTHENTICATION ----------------

def authentication():
    if not supabase:
        st.error(
            "GET is not connected yet. Check SUPABASE_URL and SUPABASE_KEY in Streamlit Secrets."
        )
        return

    left, right = st.columns(2, gap="large")

    with left:
        st.markdown("""
        <div class="get-hero" style="min-height:350px">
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
                email = st.text_input(
                    "Email address",
                    key="login_email"
                )

                password = st.text_input(
                    "Password",
                    type="password",
                    key="login_password"
                )

                submit = st.form_submit_button(
                    "Sign in",
                    use_container_width=True
                )

            if submit:
                if not email.strip() or not password:
                    st.error("Enter your email address and password.")

                else:
                    try:
                        response = supabase.auth.sign_in_with_password({
                            "email": email.strip().lower(),
                            "password": password
                        })

                        if set_authenticated_user(response):
                            go("Home")
                        else:
                            st.error(
                                "We could not start your session. Please try again."
                            )

                    except Exception:
                        st.error(
                            "We couldn't sign you in. Check your details and try again."
                        )

        with register_tab:
            with st.form("register"):
                name = st.text_input(
                    "Full name",
                    key="register_name"
                )

                email = st.text_input(
                    "Email address",
                    key="register_email"
                )

                password = st.text_input(
                    "Create password (minimum 10 characters)",
                    type="password",
                    key="register_password"
                )

                role = st.selectbox(
                    "I want to",
                    ["Both", "Buy", "Sell"]
                )

                location = st.text_input(
                    "Your location",
                    placeholder="e.g. Kano, Nigeria"
                )

                agree = st.checkbox(
                    "I agree to use GET responsibly."
                )

                submit = st.form_submit_button(
                    "Create account",
                    use_container_width=True
                )

            if submit:
                if (
                    not name.strip()
                    or not email.strip()
                    or not password
                    or not location.strip()
                ):
                    st.error("Please complete all required fields.")

                elif len(password) < 10:
                    st.error(
                        "Password must have at least 10 characters."
                    )

                elif not re.match(
                    r"^[^\s@]+@[^\s@]+\.[^\s@]+$",
                    email.strip()
                ):
                    st.error("Enter a valid email address.")

                elif not agree:
                    st.error("Please accept the terms.")

                else:
                    try:
                        response = supabase.auth.sign_up({
                            "email": email.strip().lower(),
                            "password": password,
                            "options": {
                                "data": {
                                    "full_name": name.strip(),
                                    "role": role,
                                    "location": location.strip()
                                }
                            }
                        })

                        auth_user = getattr(response, "user", None)
                        session = getattr(response, "session", None)

                        if auth_user:
                            profile_data = {
                                "id": auth_user.id,
                                "full_name": name.strip(),
                                "role": role,
                                "location": location.strip(),
                                "business_name": "",
                                "registration_number": "",
                                "phone": ""
                            }

                            supabase.table("profiles").upsert(
                                profile_data
                            ).execute()

                        if session and set_authenticated_user(response):
                            go("Home")

                        elif auth_user:
                            st.success(
                                "Your account has been created. You can now sign in."
                            )

                        else:
                            st.error(
                                "The account could not be created. Please try again."
                            )

                    except Exception:
                        st.error(
                            "We couldn't create this account. The email may already be registered, or the details may need checking."
                        )


# ---------------- PRODUCT CARD ----------------

def product_card(product):
    seller_id = product.get("seller_id")
    seller = get_person(seller_id) if seller_id else None

    title = product.get("title") or "Untitled product"
    quantity = product.get("quantity", "")
    unit = product.get("unit", "")
    category = product.get("category", "")
    location = product.get("location", "")
    description = product.get("description", "")
    images = product_images(product)

    col1, col2 = st.columns([1, 2.5])

    with col1:
        if images:
            st.image(images, use_container_width=True)
        else:
            st.markdown(
                '<div class="get-empty-photo">Product image</div>',
                unsafe_allow_html=True
            )

    with col2:
        st.markdown(
            f"<b>{title}</b>",
            unsafe_allow_html=True
        )

        st.markdown(
            f"<div class='get-price'>{naira(product.get('price'))}</div>",
            unsafe_allow_html=True
        )

        quantity_text = f"{quantity} {unit}".strip()

        st.markdown(
            f"<div class='get-muted'>{quantity_text} · {category} · {location}</div>",
            unsafe_allow_html=True
        )

        if seller:
            st.caption(
                "Seller: " + seller.get("full_name", "GET member")
            )

        if description:
            st.write(description)

        if st.session_state.user["id"] != seller_id:
            if st.button(
                "Contact seller",
                key="contact_" + str(product.get("id"))
            ):
                st.session_state.recipient = seller_id
                go("Messages")

    st.markdown("---")


# ---------------- HOME ----------------

def home_page():
    user = st.session_state.user

    brand()

    first_name = (
        user.get("full_name") or "there"
    ).split()[0].upper()

    st.markdown(f"""
    <div class="get-hero">
        <p>WELCOME BACK, {first_name}</p>
        <h1>Let's grow together.</h1>
        <p>Discover agricultural products and connect with suppliers.</p>
        <span class="get-gold">BUY · SELL · CONNECT</span>
    </div>
    """, unsafe_allow_html=True)

    search, button = st.columns([4, 1])

    with search:
        term = st.text_input(
            "Search products",
            placeholder="Search crops, livestock, supplies...",
            key="home_search"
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

    try:
        products = fetch_products(limit=8)

        if products:
            for product in products:
                product_card(product)
        else:
            st.info(
                "No products listed yet. Be the first to sell!"
            )

    except Exception:
        st.error(
            "Products could not be loaded. Please refresh and try again."
        )

    st.markdown(
        "<div class='get-heading'>Latest buyer requests</div>",
        unsafe_allow_html=True
    )

    try:
        requests = fetch_requests(limit=4)

        if requests:
            for item in requests:
                st.markdown(f"""
                <div class="get-card">
                    <b>{item.get('title', 'Buyer request')}</b>
                    <p>{item.get('quantity', '')} {item.get('unit', '')} · {item.get('location', '')}</p>
                    <span class="get-muted">{item.get('description') or ''}</span>
                </div>
                """, unsafe_allow_html=True)

    except Exception:
        st.error("Buyer requests could not be loaded.")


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
            "All",
            "Grains",
            "Vegetables",
            "Fruits",
            "Livestock",
            "Seeds",
            "Fertiliser",
            "Equipment",
            "Other"
        ]
    )

    try:
        query = (
            supabase.table("products")
            .select("*")
            .order("created_at", desc=True)
        )

        if term.strip():
            safe_term = term.strip()

            query = query.or_(
                f"title.ilike.%{safe_term}%,location.ilike.%{safe_term}%,description.ilike.%{safe_term}%"
            )

        if category != "All":
            query = query.eq("category", category)

        products = data_rows(query.execute())

        st.caption(str(len(products)) + " products found.")

        if products:
            for product in products:
                product_card(product)
        else:
            st.info("No matching products found.")

    except Exception:
        st.error(
            "Search is temporarily unavailable. Please try again."
        )


# ---------------- SELL ----------------

def upload_product_images(files, user_id):
    urls = []

    for uploaded_file in files[:4]:
        extension = Path(uploaded_file.name).suffix.lower()

        safe_extension = (
            extension
            if extension in [".jpg", ".jpeg", ".png", ".webp"]
            else ".jpg"
        )

        object_path = (
            f"{user_id}/{uuid.uuid4().hex}{safe_extension}"
        )

        content_type = uploaded_file.type or "image/jpeg"

        supabase.storage.from_("product-images").upload(
            object_path,
            uploaded_file.getvalue(),
            {
                "content-type": content_type,
                "upsert": "false"
            }
        )

        public_url = (
            supabase.storage
            .from_("product-images")
            .get_public_url(object_path)
        )

        if isinstance(public_url, dict):
            public_url = (
                public_url.get("publicUrl")
                or public_url.get("publicURL")
            )

        urls.append(public_url)

    return urls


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
                "Grains",
                "Vegetables",
                "Fruits",
                "Livestock",
                "Seeds",
                "Fertiliser",
                "Equipment",
                "Other"
            ]
        )

        quantity = st.number_input(
            "Amount available",
            min_value=0.0,
            step=1.0,
            format="%.2f"
        )

        unit_choice = st.selectbox(
            "Unit",
            [
                "kg",
                "bags",
                "tonnes",
                "crates",
                "pieces",
                "litres",
                "heads",
                "Other"
            ]
        )

        custom_unit = ""

        if unit_choice == "Other":
            custom_unit = st.text_input("Enter unit")

        price = st.number_input(
            "Price in naira",
            min_value=0.0,
            step=500.0
        )

        location = st.text_input(
            "Product location",
            value=st.session_state.user.get("location", "")
        )

        description = st.text_area(
            "Description (optional)"
        )

        photos = st.file_uploader(
            "Upload up to 4 product photos (optional)",
            type=["jpg", "jpeg", "png", "webp"],
            accept_multiple_files=True
        )

        st.caption(
            "You can add a maximum of four photos. Each image should be 5 MB or smaller."
        )

        submit = st.form_submit_button(
            "List product",
            use_container_width=True
        )

    if submit:
        unit = (
            custom_unit.strip()
            if unit_choice == "Other"
            else unit_choice
        )

        if (
            not name.strip()
            or quantity <= 0
            or not unit
            or not location.strip()
            or price <= 0
        ):
            st.error("Please complete the required fields.")

        elif len(photos or []) > 4:
            st.error("Please select no more than four photos.")

        elif any(
            photo.size > 5 * 1024 * 1024
            for photo in (photos or [])
        ):
            st.error("Each photo must be 5 MB or smaller.")

        else:
            try:
                image_urls = upload_product_images(
                    photos or [],
                    st.session_state.user["id"]
                )

                product_data = {
                    "seller_id": st.session_state.user["id"],
                    "title": name.strip(),
                    "category": category,
                    "quantity": quantity,
                    "unit": unit,
                    "price": price,
                    "location": location.strip(),
                    "description": description.strip(),
                    "image_urls": image_urls,
                    "image_url": image_urls[0] if image_urls else None
                }

                supabase.table("products").insert(
                    product_data
                ).execute()

                st.success("Your product has been listed!")
                st.rerun()

            except Exception:
                st.error(
                    "Your product could not be listed. Please check your connection and try again."
                )


# ---------------- BUYER REQUESTS ----------------

def requests_page():
    st.markdown(
        "<div class='get-heading'>Buyer requests</div>",
        unsafe_allow_html=True
    )

    with st.expander("Post a buyer request"):
        with st.form("new_request"):
            name = st.text_input(
                "What product do you need?"
            )

            category = st.selectbox(
                "Category",
                [
                    "Grains",
                    "Vegetables",
                    "Fruits",
                    "Livestock",
                    "Seeds",
                    "Fertiliser",
                    "Equipment",
                    "Other"
                ]
            )

            quantity = st.number_input(
                "Quantity needed",
                min_value=0.0,
                step=1.0,
                format="%.2f"
            )

            unit = st.selectbox(
                "Unit",
                [
                    "kg",
                    "bags",
                    "tonnes",
                    "crates",
                    "pieces",
                    "litres",
                    "heads"
                ]
            )

            location = st.text_input(
                "Your location",
                value=st.session_state.user.get("location", "")
            )

            details = st.text_area(
                "Additional details (optional)"
            )

            submit = st.form_submit_button(
                "Publish request",
                use_container_width=True
            )

        if submit:
            if (
                not name.strip()
                or quantity <= 0
                or not location.strip()
            ):
                st.error("Complete the required fields.")

            else:
                try:
                    supabase.table("buyer_requests").insert({
                        "buyer_id": st.session_state.user["id"],
                        "title": name.strip(),
                        "category": category,
                        "quantity": quantity,
                        "unit": unit,
                        "location": location.strip(),
                        "description": details.strip()
                    }).execute()

                    st.success(
                        "Your request has been published."
                    )

                    st.rerun()

                except Exception:
                    st.error(
                        "Your request could not be published. Please try again."
                    )

    try:
        requests = fetch_requests()

        if not requests:
            st.info("There are no buyer requests yet.")

        for item in requests:
            buyer = get_person(item.get("buyer_id"))

            buyer_name = (
                buyer.get("full_name", "GET member")
                if buyer else "GET member"
            )

            st.markdown(f"""
            <div class="get-card">
                <b>{item.get('title', 'Buyer request')}</b>
                <p>{item.get('quantity', '')} {item.get('unit', '')} · {item.get('location', '')}</p>
                <p>{item.get('description') or ''}</p>
                <span class="get-muted">Posted by {buyer_name}</span>
            </div>
            """, unsafe_allow_html=True)

            if item.get("buyer_id") != st.session_state.user["id"]:
                if st.button(
                    "Contact buyer",
                    key="request_contact_" + str(item.get("id"))
                ):
                    st.session_state.recipient = item.get("buyer_id")
                    go("Messages")

    except Exception:
        st.error("Buyer requests could not be loaded.")


# ---------------- MESSAGES ----------------

def messages_page():
    st.markdown(
        "<div class='get-heading'>Messages</div>",
        unsafe_allow_html=True
    )

    try:
        people = data_rows(
            supabase.table("profiles")
            .select("id,full_name,location")
            .neq("id", st.session_state.user["id"])
            .order("full_name")
            .execute()
        )

    except Exception:
        st.error(
            "Members could not be loaded. Please try again."
        )
        return

    if not people:
        st.info(
            "Other GET members will appear here when they join."
        )
        return

    people_map = {
        f"{person.get('full_name', 'GET member')} — {person.get('location', '')}": person["id"]
        for person in people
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

    try:
        history = data_rows(
            supabase.table("messages")
            .select("*")
            .or_(
                f"and(sender_id.eq.{st.session_state.user['id']},recipient_id.eq.{receiver_id}),and(sender_id.eq.{receiver_id},recipient_id.eq.{st.session_state.user['id']})"
            )
            .order("created_at")
            .execute()
        )

    except Exception:
        history = []
        st.warning("Message history could not be loaded.")

    for message in history:
        sender = (
            "You"
            if message.get("sender_id") == st.session_state.user["id"]
            else recipient.split(" — ")[0]
        )

        st.markdown(f"""
        <div class="get-card">
            <b>{sender}</b>
            <p>{message.get('content', '')}</p>
            <span class="get-muted">{display_date(message.get('created_at'))}</span>
        </div>
        """, unsafe_allow_html=True)

    with st.form("send_message", clear_on_submit=True):
        message = st.text_area("Write a message")

        submit = st.form_submit_button(
            "Send message",
            use_container_width=True
        )

    if submit:
        if message.strip():
            try:
                supabase.table("messages").insert({
                    "sender_id": st.session_state.user["id"],
                    "recipient_id": receiver_id,
                    "content": message.strip()
                }).execute()

                st.rerun()

            except Exception:
                st.error(
                    "Your message could not be sent. Please try again."
                )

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
        <h2>{user.get('full_name', 'GET member')}</h2>
        <p>{user.get('email', '')}</p>
        <p>{user.get('location', '')} · {user.get('role', 'Both')}</p>
        <span class="get-gold">GET MEMBER</span>
    </div>
    """, unsafe_allow_html=True)

    try:
        product_count = len(
            data_rows(
                supabase.table("products")
                .select("id", count="exact")
                .eq("seller_id", user["id"])
                .execute()
            )
        )

        request_count = len(
            data_rows(
                supabase.table("buyer_requests")
                .select("id", count="exact")
                .eq("buyer_id", user["id"])
                .execute()
            )
        )

    except Exception:
        product_count, request_count = 0, 0

    c1, c2 = st.columns(2)

    c1.metric("My listings", product_count)
    c2.metric("My requests", request_count)

    with st.expander("Edit business information"):
        with st.form("business_details"):
            business = st.text_input(
                "Business name (optional)",
                value=user.get("business_name") or ""
            )

            registration = st.text_input(
                "CAC / registration number (optional)",
                value=user.get("registration_number") or ""
            )

            phone = st.text_input(
                "Phone number",
                value=user.get("phone") or ""
            )

            location = st.text_input(
                "Location",
                value=user.get("location") or ""
            )

            submit = st.form_submit_button(
                "Save details",
                use_container_width=True
            )

        if submit:
            try:
                supabase.table("profiles").update({
                    "business_name": business.strip(),
                    "registration_number": registration.strip(),
                    "phone": phone.strip(),
                    "location": location.strip()
                }).eq("id", user["id"]).execute()

                refresh_user_profile()

                st.success("Profile updated.")
                st.rerun()

            except Exception:
                st.error(
                    "Your profile could not be updated. Please try again."
                )

    st.markdown(
        "<div class='get-heading'>My products</div>",
        unsafe_allow_html=True
    )

    try:
        mine = fetch_products(seller_id=user["id"])

        if mine:
            for product in mine:
                images = product_images(product)

                c1, c2 = st.columns([1, 2.5])

                with c1:
                    if images:
                        st.image(
                            images,
                            use_container_width=True
                        )
                    else:
                        st.markdown(
                            '<div class="get-empty-photo">Product image</div>',
                            unsafe_allow_html=True
                        )

                with c2:
                    st.markdown(
                        f"<b>{product.get('title', 'Untitled product')}</b>",
                        unsafe_allow_html=True
                    )

                    st.markdown(
                        f"<div class='get-price'>{naira(product.get('price'))}</div>",
                        unsafe_allow_html=True
                    )

                    st.markdown(
                        f"<span class='get-muted'>{product.get('quantity', '')} {product.get('unit', '')} · {product.get('location', '')}</span>",
                        unsafe_allow_html=True
                    )

        else:
            st.info(
                "You have not listed any products yet."
            )

    except Exception:
        st.error("Your products could not be loaded.")

    if st.button("Sign out"):
        try:
            supabase.auth.sign_out()
        except Exception:
            pass

        st.session_state.user = None
        st.session_state.access_token = None
        st.session_state.refresh_token = None
        st.session_state.page = "Home"

        st.rerun()


# ---------------- MAIN APP ----------------

if not supabase:
    st.error(
        "GET needs its Supabase connection before it can open. Add the saved project URL and publishable key to Streamlit Secrets."
    )

elif not st.session_state.user:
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
        "<div style='text-align:center;color:#788276;font-size:12px'>GET · Buy. Sell. Connect. Grow.</div>",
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
