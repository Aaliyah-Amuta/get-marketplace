import streamlit as st
from supabase import create_client
from datetime import datetime

# --------------------------------------------------
# GET MARKETPLACE
# --------------------------------------------------

st.set_page_config(
    page_title="GET Marketplace",
    page_icon="",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown("""
<style>
    :root {
        --get-green: #087443;
        --get-gold: #D6A62E;
        --get-bg: #F7F8F4;
    }

    .stApp {
        background: var(--get-bg);
        color: #17251D;
    }

    [data-testid="stSidebar"] {
        display: none;
    }

    h1, h2, h3 {
        color: #075C37;
    }

    .get-brand {
        color: #087443;
        font-size: 36px;
        font-weight: 800;
        letter-spacing: -1px;
    }

    .get-subtitle {
        color: #68756D;
        font-size: 15px;
    }

    div.stButton > button {
        background: #087443;
        color: white;
        border: 0;
        border-radius: 9px;
        min-height: 42px;
        font-weight: 600;
    }

    div.stButton > button:hover {
        background: #075C37;
        color: white;
        border: 0;
    }

    div[data-testid="stForm"] {
        background: white;
        padding: 20px;
        border-radius: 12px;
        border: 1px solid #E5E9E4;
    }

    div[data-testid="stVerticalBlockBorderWrapper"] {
        background: white;
        border-radius: 12px;
    }

    .get-card {
        background: white;
        border: 1px solid #E5E9E4;
        border-radius: 12px;
        padding: 17px;
        margin-bottom: 12px;
    }

    .get-price {
        color: #087443;
        font-size: 20px;
        font-weight: 750;
    }

    .get-muted {
        color: #68756D;
        font-size: 13px;
    }

    .stTextInput input, .stTextArea textarea,
    .stNumberInput input, .stSelectbox div {
        border-radius: 8px;
    }

    .stRadio [role="radiogroup"] {
        gap: 10px;
    }

    .block-container {
        padding-bottom: 90px;
    }
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# CONNECT TO SUPABASE
# --------------------------------------------------

@st.cache_resource
def connect_to_supabase():
    return create_client(
        st.secrets["SUPABASE_URL"],
        st.secrets["SUPABASE_KEY"]
    )


try:
    supabase = connect_to_supabase()
except Exception as error:
    st.error("GET could not connect to its database.")
    st.caption("Check the Supabase URL and publishable key in Streamlit Secrets.")
    st.stop()


# --------------------------------------------------
# SESSION
# --------------------------------------------------

if "access_token" not in st.session_state:
    st.session_state.access_token = None

if "refresh_token" not in st.session_state:
    st.session_state.refresh_token = None

if "user" not in st.session_state:
    st.session_state.user = None

if "pending_profile" not in st.session_state:
    st.session_state.pending_profile = None

if st.session_state.access_token and st.session_state.refresh_token:
    try:
        supabase.auth.set_session(
            st.session_state.access_token,
            st.session_state.refresh_token
        )
        current_user = supabase.auth.get_user()
        st.session_state.user = current_user.user
    except Exception:
        st.session_state.access_token = None
        st.session_state.refresh_token = None
        st.session_state.user = None


def save_auth_session(response):
    session = response.session
    user = response.user

    if session and user:
        st.session_state.access_token = session.access_token
        st.session_state.refresh_token = session.refresh_token
        st.session_state.user = user

        if st.session_state.pending_profile:
            profile = st.session_state.pending_profile.copy()
            profile["id"] = user.id

            supabase.table("profiles").upsert(profile).execute()
            st.session_state.pending_profile = None

        st.rerun()


def get_profile(user_id):
    result = (
        supabase.table("profiles")
        .select("*")
        .eq("id", user_id)
        .execute()
    )
    if result.data:
        return result.data[0]
    return {}


def get_profiles():
    result = supabase.table("profiles").select("*").execute()
    return result.data or []


def show_error(error):
    st.error(str(error))


# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.markdown('<div class="get-brand">GET</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="get-subtitle">A marketplace connecting agriculture.</div>',
    unsafe_allow_html=True
)
st.divider()


# --------------------------------------------------
# SIGN IN / SIGN UP
# --------------------------------------------------

if not st.session_state.user:

    st.subheader("Welcome to GET")
    st.write("Browse the marketplace or create an account to buy and sell.")

    auth_tab = st.tabs(["Sign in", "Create account"])

    with auth_tab[0]:
        with st.form("login_form"):
            email = st.text_input("Email address")
            password = st.text_input("Password", type="password")
            login_button = st.form_submit_button(
                "Sign in",
                use_container_width=True
            )

        if login_button:
            try:
                response = supabase.auth.sign_in_with_password({
                    "email": email.strip(),
                    "password": password
                })
                save_auth_session(response)
            except Exception as error:
                show_error(error)

    with auth_tab[1]:
        with st.form("signup_form"):
            full_name = st.text_input("Your full name")
            business_name = st.text_input("Business or farm name")
            location = st.text_input("Your location")
            registration_number = st.text_input(
                "CAC or business registration number (optional)"
            )
            email = st.text_input("Email address", key="signup_email")
            password = st.text_input(
                "Create a password",
                type="password",
                key="signup_password"
            )
            confirm_password = st.text_input(
                "Confirm password",
                type="password"
            )

            signup_button = st.form_submit_button(
                "Create account",
                use_container_width=True
            )

        if signup_button:
            if not full_name.strip() or not email.strip() or not password:
                st.warning("Please enter your name, email and password.")
            elif password != confirm_password:
                st.warning("Your passwords do not match.")
            elif len(password) < 8:
                st.warning("Your password must be at least 8 characters.")
            else:
                try:
                    st.session_state.pending_profile = {
                        "full_name": full_name.strip(),
                        "business_name": business_name.strip(),
                        "location": location.strip(),
                        "registration_number": registration_number.strip()
                    }

                    response = supabase.auth.sign_up({
                        "email": email.strip(),
                        "password": password
                    })

                    if response.session:
                        save_auth_session(response)
                    else:
                        st.success(
                            "Your account has been created. "
                            "Check your email to confirm it, then sign in."
                        )
                except Exception as error:
                    show_error(error)

    st.stop()


# --------------------------------------------------
# LOGGED-IN USER
# --------------------------------------------------

user = st.session_state.user
user_id = user.id
profile = get_profile(user_id)

if not profile:
    profile = {
        "full_name": user.email or "GET member",
        "business_name": "",
        "location": "",
        "registration_number": ""
    }

st.caption(
    "Signed in as " + profile.get("full_name", "GET member")
)


# --------------------------------------------------
# NAVIGATION
# --------------------------------------------------

page = st.radio(
    "Navigation",
    ["Home", "Search", "Sell", "Requests", "Messages", "Profile"],
    horizontal=True,
    label_visibility="collapsed",
    key="bottom_nav"
)

st.divider()


# --------------------------------------------------
# HOME
# --------------------------------------------------

if page == "Home":

    st.title("Discover agriculture")
    st.write("Explore products and opportunities from suppliers.")

    products = (
        supabase.table("products")
        .select("*")
        .order("created_at", desc=True)
        .limit(30)
        .execute()
        .data or []
    )

    profiles = get_profiles()
    profile_map = {p["id"]: p for p in profiles if p.get("id")}

    if not products:
        st.info("There are no products listed yet. Be the first to sell.")
    else:
        for product in products:
            seller = profile_map.get(product.get("seller_id"), {})
            seller_name = (
                seller.get("business_name")
                or seller.get("full_name")
                or "GET supplier"
            )

            with st.container(border=True):
                st.subheader(product.get("title", "Product"))
                st.markdown(
                    f'<div class="get-price">₦{float(product.get("price") or 0):,.2f}</div>',
                    unsafe_allow_html=True
                )
                st.write(
                    f"Available: {product.get('quantity', '')} "
                    f"{product.get('unit', '')}"
                )
                st.write("Category: " + str(product.get("category", "")))
                st.write("Location: " + str(product.get("location", "")))
                st.caption("Supplier: " + seller_name)

                if product.get("description"):
                    st.write(product["description"])

                st.caption(
                    "Product ID: " + str(product.get("id", ""))
                )


# --------------------------------------------------
# SEARCH
# --------------------------------------------------

elif page == "Search":

    st.title("Search products")

    search_term = st.text_input(
        "What agricultural product are you looking for?",
        placeholder="e.g. rice, maize, tomatoes"
    )

    category_filter = st.selectbox(
        "Category",
        [
            "All categories",
            "Grains",
            "Fruits",
            "Vegetables",
            "Livestock",
            "Poultry",
            "Fish",
            "Seeds",
            "Fertilizer",
            "Farm equipment",
            "Other"
        ]
    )

    products = (
        supabase.table("products")
        .select("*")
        .order("created_at", desc=True)
        .execute()
        .data or []
    )

    profiles = get_profiles()
    profile_map = {p["id"]: p for p in profiles if p.get("id")}

    for product in products:
        title = str(product.get("title", ""))
        category = str(product.get("category", ""))

        if search_term and search_term.lower() not in title.lower():
            continue

        if (
            category_filter != "All categories"
            and category.lower() != category_filter.lower()
        ):
            continue

        seller = profile_map.get(product.get("seller_id"), {})
        seller_name = (
            seller.get("business_name")
            or seller.get("full_name")
            or "GET supplier"
        )

        with st.container(border=True):
            st.subheader(title)
            st.markdown(
                f'<div class="get-price">₦{float(product.get("price") or 0):,.2f}</div>',
                unsafe_allow_html=True
            )
            st.write(
                f"{product.get('quantity', '')} "
                f"{product.get('unit', '')}"
            )
            st.write("Location: " + str(product.get("location", "")))
            st.caption("Supplier: " + seller_name)

            if product.get("description"):
                st.write(product["description"])


# --------------------------------------------------
# SELL
# --------------------------------------------------

elif page == "Sell":

    st.title("List a product")
    st.write("Add an agricultural product to the GET marketplace.")

    with st.form("product_form"):

        title = st.text_input("Product name")

        category = st.selectbox(
            "Category",
            [
                "Grains",
                "Fruits",
                "Vegetables",
                "Livestock",
                "Poultry",
                "Fish",
                "Seeds",
                "Fertilizer",
                "Farm equipment",
                "Other"
            ]
        )

        quantity = st.number_input(
            "Amount available",
            min_value=0.0,
            step=1.0
        )

        unit = st.selectbox(
            "Unit",
            [
                "kg",
                "tonnes",
                "bags",
                "crates",
                "pieces",
                "litres",
                "animals",
                "other"
            ]
        )

        price = st.number_input(
            "Price (₦)",
            min_value=0.0,
            step=100.0
        )

        location = st.text_input(
            "Product location",
            value=profile.get("location", "")
        )

        description = st.text_area(
            "Description (optional)",
            placeholder="Add useful details about your product."
        )

        submit_product = st.form_submit_button(
            "Publish product",
            use_container_width=True
        )

    if submit_product:
        if not title.strip() or quantity <= 0 or not location.strip():
            st.warning("Enter a product name, amount and location.")
        else:
            try:
                supabase.table("products").insert({
                    "seller_id": user_id,
                    "title": title.strip(),
                    "category": category,
                    "quantity": quantity,
                    "unit": unit,
                    "price": price,
                    "location": location.strip(),
                    "description": description.strip()
                }).execute()

                st.success("Your product has been published.")
                st.rerun()
            except Exception as error:
                show_error(error)


# --------------------------------------------------
# BUYER REQUESTS
# --------------------------------------------------

elif page == "Requests":

    st.title("Buyer requests")
    st.write("See what buyers are looking for, or post your own request.")

    with st.expander("Post a buyer request"):
        with st.form("request_form"):

            request_title = st.text_input("What do you need?")
            request_category = st.selectbox(
                "Category",
                [
                    "Grains",
                    "Fruits",
                    "Vegetables",
                    "Livestock",
                    "Poultry",
                    "Fish",
                    "Seeds",
                    "Fertilizer",
                    "Farm equipment",
                    "Other"
                ],
                key="request_category"
            )
            request_quantity = st.number_input(
                "Amount needed",
                min_value=0.0,
                step=1.0
            )
            request_unit = st.selectbox(
                "Unit",
                ["kg", "tonnes", "bags", "crates", "pieces", "litres", "other"],
                key="request_unit"
            )
            request_location = st.text_input("Delivery or collection location")
            request_description = st.text_area("Additional details (optional)")

            submit_request = st.form_submit_button(
                "Publish request",
                use_container_width=True
            )

        if submit_request:
            if not request_title.strip() or request_quantity <= 0:
                st.warning("Enter what you need and the amount.")
            else:
                try:
                    supabase.table("buyer_requests").insert({
                        "buyer_id": user_id,
                        "title": request_title.strip(),
                        "category": request_category,
                        "quantity": request_quantity,
                        "unit": request_unit,
                        "location": request_location.strip(),
                        "description": request_description.strip()
                    }).execute()

                    st.success("Your request has been published.")
                    st.rerun()
                except Exception as error:
                    show_error(error)

    st.subheader("Latest requests")

    requests = (
        supabase.table("buyer_requests")
        .select("*")
        .order("created_at", desc=True)
        .limit(50)
        .execute()
        .data or []
    )

    profiles = get_profiles()
    profile_map = {p["id"]: p for p in profiles if p.get("id")}

    if not requests:
        st.info("There are no buyer requests yet.")
    else:
        for request in requests:
            buyer = profile_map.get(request.get("buyer_id"), {})
            buyer_name = (
                buyer.get("business_name")
                or buyer.get("full_name")
                or "GET member"
            )

            with st.container(border=True):
                st.subheader(request.get("title", "Buyer request"))
                st.write(
                    f"Amount: {request.get('quantity', '')} "
                    f"{request.get('unit', '')}"
                )
                st.write("Category: " + str(request.get("category", "")))
                st.write("Location: " + str(request.get("location", "")))
                st.caption("Posted by: " + buyer_name)

                if request.get("description"):
                    st.write(request["description"])


# --------------------------------------------------
# MESSAGES
# --------------------------------------------------

elif page == "Messages":

    st.title("Messages")
    st.write("Connect with other members of the GET marketplace.")

    try:
        profiles = get_profiles()
        other_profiles = [
            p for p in profiles
            if p.get("id") and p["id"] != user_id
        ]

        if not other_profiles:
            st.info("Other members will appear here when they join GET.")
        else:
            profile_options = {
                (
                    p.get("business_name")
                    or p.get("full_name")
                    or "GET member"
                ) + " — " + str(p.get("location", "")): p
                for p in other_profiles
            }

            selected_name = st.selectbox(
                "Choose a member",
                list(profile_options.keys())
            )

            selected_profile = profile_options[selected_name]
            recipient_id = selected_profile["id"]

            messages = (
                supabase.table("messages")
                .select("*")
                .or_(f"sender_id.eq.{user_id},recipient_id.eq.{user_id}")
                .order("created_at")
                .execute()
                .data or []
            )

            conversation = [
                m for m in messages
                if (
                    m.get("sender_id") == user_id
                    and m.get("recipient_id") == recipient_id
                ) or (
                    m.get("sender_id") == recipient_id
                    and m.get("recipient_id") == user_id
                )
            ]

            st.subheader("Conversation")

            if not conversation:
                st.caption("No messages with this member yet.")

            for message in conversation:
                if message.get("sender_id") == user_id:
                    st.markdown("**You:** " + str(message.get("content", "")))
                else:
                    st.markdown(
                        "**" + selected_name + ":** "
                        + str(message.get("content", ""))
                    )

            with st.form("send_message_form"):
                message_text = st.text_area(
                    "Write a message",
                    max_chars=2000
                )
                send_message = st.form_submit_button("Send message")

            if send_message:
                if not message_text.strip():
                    st.warning("Write a message first.")
                else:
                    supabase.table("messages").insert({
                        "sender_id": user_id,
                        "recipient_id": recipient_id,
                        "content": message_text.strip()
                    }).execute()

                    st.rerun()

    except Exception as error:
        show_error(error)


# --------------------------------------------------
# PROFILE
# --------------------------------------------------

elif page == "Profile":

    st.title("My profile")

    with st.form("profile_form"):
        full_name = st.text_input(
            "Full name",
            value=profile.get("full_name", "")
        )

        business_name = st.text_input(
            "Business or farm name",
            value=profile.get("business_name", "")
        )

        location = st.text_input(
            "Location",
            value=profile.get("location", "")
        )

        registration_number = st.text_input(
            "CAC or business registration number (optional)",
            value=profile.get("registration_number", "")
        )

        save_profile = st.form_submit_button(
            "Save profile",
            use_container_width=True
        )

    if save_profile:
        try:
            supabase.table("profiles").upsert({
                "id": user_id,
                "full_name": full_name.strip(),
                "business_name": business_name.strip(),
                "location": location.strip(),
                "registration_number": registration_number.strip()
            }).execute()

            st.success("Your profile has been updated.")
            st.rerun()
        except Exception as error:
            show_error(error)

    st.divider()
    st.subheader("Account")
    st.write("Email: " + str(user.email or ""))

    if st.button("Sign out", use_container_width=True):
        try:
            supabase.auth.sign_out()
        except Exception:
            pass

        st.session_state.access_token = None
        st.session_state.refresh_token = None
        st.session_state.user = None
        st.session_state.pending_profile = None
        st.rerun()
