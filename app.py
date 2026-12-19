
import streamlit as st
import uuid
from datetime import datetime
from supabase import create_client

# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="GET | Agricultural Marketplace",
    page_icon="G",
    layout="centered",
    initial_sidebar_state="collapsed"
)

GREEN = "#00B85A"
DARK_GREEN = "#008F46"
GOLD = "#D6AE50"
CREAM = "#FFF9E9"
WHITE = "#FFFFFF"

st.markdown(f"""
<style>
.stApp {{
    background: {CREAM};
}}
header[data-testid="stHeader"] {{
    background: {CREAM};
}}
.block-container {{
    max-width: 850px;
    padding: 1rem 1rem 5rem 1rem;
}}
h1, h2, h3 {{
    color: #183B2A;
}}
.get-logo {{
    color: {GREEN};
    font-size: 36px;
    font-weight: 900;
    letter-spacing: -2px;
}}
.get-logo span {{
    color: {GOLD};
}}
.get-subtitle {{
    color: #66736A;
    font-size: 14px;
}}
div.stButton > button,
div.stFormSubmitButton > button {{
    background: {GREEN};
    color: white;
    border: none;
    border-radius: 10px;
    min-height: 44px;
    font-weight: 650;
}}
div.stButton > button:hover,
div.stFormSubmitButton > button:hover {{
    background: {DARK_GREEN};
    color: white;
    border: none;
}}
input, textarea, [data-baseweb="select"] {{
    border-radius: 9px !important;
}}
div[data-testid="stMetric"] {{
    background: white;
    border: 1px solid #EEE4CB;
    padding: 12px;
    border-radius: 12px;
}}
.get-card {{
    background: white;
    border: 1px solid #EEE4CB;
    border-radius: 14px;
    padding: 14px;
    margin-bottom: 12px;
}}
.get-gold {{
    color: {GOLD};
}}
[data-testid="stFileUploader"] {{
    background: white;
    border-radius: 10px;
}}
footer {{
    visibility: hidden;
}}
@media (max-width: 600px) {{
    .block-container {{
        padding: 0.8rem 0.7rem 5rem 0.7rem;
    }}
    h1 {{ font-size: 27px; }}
}}
</style>
""", unsafe_allow_html=True)


# ---------------- SUPABASE CONNECTION ----------------

try:
    SUPABASE_URL = st.secrets["SUPABASE_URL"]
    SUPABASE_KEY = st.secrets["SUPABASE_KEY"]
    supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
except Exception:
    st.error("GET could not connect to Supabase. Check your Streamlit Secrets.")
    st.stop()


# ---------------- SESSION ----------------

defaults = {
    "user": None,
    "access_token": None,
    "refresh_token": None,
    "page": "Home",
    "selected_product": None,
    "selected_contact": None
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


def restore_session():
    if st.session_state.access_token and st.session_state.refresh_token:
        try:
            result = supabase.auth.set_session(
                st.session_state.access_token,
                st.session_state.refresh_token
            )
            st.session_state.user = result.user
        except Exception:
            st.session_state.user = None
            st.session_state.access_token = None
            st.session_state.refresh_token = None


def save_session(session):
    st.session_state.user = session.user
    st.session_state.access_token = session.access_token
    st.session_state.refresh_token = session.refresh_token


def logout():
    try:
        supabase.auth.sign_out()
    except Exception:
        pass

    for key in [
        "user", "access_token", "refresh_token",
        "selected_product", "selected_contact"
    ]:
        st.session_state[key] = None

    st.session_state.page = "Home"
    st.rerun()


restore_session()


# ---------------- HELPERS ----------------

def get_profile(user_id):
    try:
        result = supabase.table("profiles").select("*").eq(
            "id", user_id
        ).limit(1).execute()
        return result.data[0] if result.data else {}
    except Exception:
        return {}


def get_products(search="", category="All"):
    try:
        query = supabase.table("products").select("*").order(
            "created_at", desc=True
        )

        if category != "All":
            query = query.eq("category", category)

        if search.strip():
            query = query.ilike("title", f"%{search.strip()}%")

        return query.execute().data or []
    except Exception as error:
        st.error(f"Could not load products: {error}")
        return []


def get_images(product):
    images = product.get("image_urls") or []

    if isinstance(images, str):
        import json
        try:
            images = json.loads(images)
        except Exception:
            images = []

    if not images and product.get("image_url"):
        images = [product["image_url"]]

    return [url for url in images if url]


def money(value):
    try:
        return f"₦{float(value):,.2f}"
    except Exception:
        return "Price not available"


def upload_image(bucket, file, folder):
    extension = file.name.rsplit(".", 1)[-1].lower()
    filename = f"{folder}/{uuid.uuid4()}.{extension}"

    supabase.storage.from_(bucket).upload(
        filename,
        file.getvalue(),
        {
            "content-type": file.type,
            "upsert": "false"
        }
    )

    return supabase.storage.from_(bucket).get_public_url(filename)


# ---------------- BRAND HEADER ----------------

def header():
    st.markdown(
        '<div class="get-logo">GET<span>.</span></div>',
        unsafe_allow_html=True
    )
    st.markdown(
        '<div class="get-subtitle">Your agricultural marketplace.</div>',
        unsafe_allow_html=True
    )
    st.divider()


# ---------------- AUTHENTICATION ----------------

def auth_page():
    header()

    st.markdown("## Welcome to GET")
    st.write("Buy and sell agricultural products with ease.")

    login_tab, signup_tab = st.tabs(["Log in", "Create account"])

    with login_tab:
        with st.form("login_form"):
            email = st.text_input("Email address")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Log in", use_container_width=True)

            if submitted:
                try:
                    result = supabase.auth.sign_in_with_password({
                        "email": email.strip(),
                        "password": password
                    })
                    save_session(result.session)
                    st.success("Welcome back.")
                    st.rerun()
                except Exception as error:
                    st.error(f"Login failed: {error}")

    with signup_tab:
        with st.form("signup_form"):
            full_name = st.text_input("Full name")
            business_name = st.text_input("Business name (optional)")
            location = st.text_input("Location")
            email = st.text_input("Email address", key="signup_email")
            password = st.text_input(
                "Create password",
                type="password",
                key="signup_password"
            )
            confirm = st.text_input(
                "Confirm password",
                type="password"
            )

            submitted = st.form_submit_button(
                "Create account",
                use_container_width=True
            )

            if submitted:
                if not full_name.strip() or not location.strip() or not email.strip():
                    st.error("Please fill in your name, location and email.")
                elif len(password) < 6:
                    st.error("Your password must be at least 6 characters.")
                elif password != confirm:
                    st.error("Your passwords do not match.")
                else:
                    try:
                        result = supabase.auth.sign_up({
                            "email": email.strip(),
                            "password": password
                        })

                        if result.session:
                            save_session(result.session)

                            supabase.table("profiles").upsert({
                                "id": result.user.id,
                                "full_name": full_name.strip(),
                                "business_name": business_name.strip(),
                                "location": location.strip()
                            }).execute()

                            st.success("Your GET account has been created.")
                            st.rerun()
                        else:
                            st.warning(
                                "Account created. If email confirmation is enabled "
                                "in Supabase, you must confirm your email before logging in."
                            )
                    except Exception as error:
                        st.error(f"Could not create account: {error}")


# ---------------- PRODUCT CARD ----------------

def product_card(product):
    images = get_images(product)

    with st.container(border=True):
        if images:
            st.image(images[0], use_container_width=True)

        st.markdown(f"### {product.get('title', 'Product')}")
        st.markdown(
            f"**{money(product.get('price'))}** / {product.get('unit', '')}"
        )
        st.caption(
            f"{product.get('location', 'Location not provided')} · "
            f"{product.get('quantity', 0)} {product.get('unit', '')} available"
        )

        if st.button(
            "See details",
            key=f"product_{product.get('id')}",
            use_container_width=True
        ):
            st.session_state.selected_product = product.get("id")
            st.rerun()


# ---------------- PRODUCT DETAILS AND ORDERING ----------------

def product_details(product):
    if st.button("← Back"):
        st.session_state.selected_product = None
        st.rerun()

    images = get_images(product)
    if images:
        st.image(images, use_container_width=True)

    st.markdown(f"## {product.get('title', 'Product')}")
    st.markdown(
        f"### {money(product.get('price'))} / {product.get('unit', '')}"
    )
    st.write(f"**Category:** {product.get('category', '')}")
    st.write(f"**Available:** {product.get('quantity', '')} {product.get('unit', '')}")
    st.write(f"**Location:** {product.get('location', '')}")
    st.write(product.get("description") or "No description provided.")

    seller_id = product.get("seller_id")
    current_id = st.session_state.user.id

    if seller_id == current_id:
        st.info("This is your listing.")
        return

    st.divider()
    st.markdown("### Contact the seller")

    with st.form("contact_seller_form"):
        message = st.text_area("Write a message")
        send = st.form_submit_button("Send message")

        if send:
            if message.strip():
                try:
                    supabase.table("messages").insert({
                        "sender_id": current_id,
                        "recipient_id": seller_id,
                        "content": message.strip()
                    }).execute()
                    st.success("Message sent.")
                except Exception as error:
                    st.error(f"Could not send message: {error}")

    st.markdown("### Order this product")

    with st.form("place_order_form"):
        quantity = st.number_input(
            "Quantity",
            min_value=0.01,
            value=1.0,
            step=1.0
        )
        note = st.text_area("Order note (optional)")
        submit = st.form_submit_button("Order now", use_container_width=True)

        if submit:
            available = float(product.get("quantity") or 0)

            if quantity > available:
                st.error("That quantity is not currently available.")
            else:
                try:
                    price = float(product.get("price") or 0)

                    supabase.table("orders").insert({
                        "buyer_id": current_id,
                        "seller_id": seller_id,
                        "product_id": product.get("id"),
                        "product_title": product.get("title"),
                        "quantity": quantity,
                        "unit": product.get("unit"),
                        "unit_price": price,
                        "total_price": quantity * price,
                        "note": note.strip(),
                        "status": "Pending"
                    }).execute()

                    st.success("Your order has been sent to the seller.")
                except Exception as error:
                    st.error(f"Could not place order: {error}")


# ---------------- HOME ----------------

def home_page():
    st.markdown("## Welcome to GET")
    st.write("Discover agricultural products and connect with suppliers.")

    st.markdown("### Recently listed")

    products = get_products()

    if not products:
        st.info("No products have been listed yet.")
        return

    for product in products:
        product_card(product)


# ---------------- SEARCH ----------------

def search_page():
    st.markdown("## Search products")

    search = st.text_input(
        "What are you looking for?",
        placeholder="Try ginger, rice, maize..."
    )

    category = st.selectbox(
        "Category",
        [
            "All", "Grains", "Tubers", "Fruits",
            "Vegetables", "Spices", "Livestock", "Other"
        ]
    )

    products = get_products(search, category)

    if not products:
        st.info("No matching products found.")
    else:
        for product in products:
            product_card(product)


# ---------------- SELL ----------------

def sell_page():
    st.markdown("## Sell on GET")
    st.write("Create a listing for your agricultural products.")

    with st.form("sell_form"):
        title = st.text_input("Product name")

        category = st.selectbox(
            "Category",
            [
                "Grains", "Tubers", "Fruits", "Vegetables",
                "Spices", "Livestock", "Other"
            ]
        )

        quantity = st.number_input(
            "Quantity available",
            min_value=0.01,
            value=1.0
        )

        unit = st.selectbox(
            "Unit",
            ["kg", "bags", "cartons", "crates", "tonnes", "pieces", "litres", "other"]
        )

        price = st.number_input(
            "Price per unit (₦)",
            min_value=0.0,
            value=0.0
        )

        location = st.text_input("Location")
        description = st.text_area("Description (optional)")

        pictures = st.file_uploader(
            "Product pictures (maximum 4)",
            type=["jpg", "jpeg", "png", "webp"],
            accept_multiple_files=True
        )

        submit = st.form_submit_button(
            "Publish listing",
            use_container_width=True
        )

        if submit:
            if not title.strip() or not location.strip():
                st.error("Enter the product name and location.")
            elif price <= 0:
                st.error("Enter a valid price.")
            elif len(pictures or []) > 4:
                st.error("You can upload up to four pictures.")
            else:
                try:
                    image_urls = []

                    for picture in pictures or []:
                        url = upload_image(
                            "product-images",
                            picture,
                            st.session_state.user.id
                        )
                        image_urls.append(url)

                    supabase.table("products").insert({
                        "seller_id": st.session_state.user.id,
                        "title": title.strip(),
                        "category": category,
                        "quantity": quantity,
                        "unit": unit,
                        "price": price,
                        "location": location.strip(),
                        "description": description.strip(),
                        "image_urls": image_urls,
                        "image_url": image_urls[0] if image_urls else None
                    }).execute()

                    st.success("Your product is now listed on GET.")
                    st.rerun()

                except Exception as error:
                    st.error(f"Could not publish your listing: {error}")


# ---------------- BUYER REQUESTS ----------------

def requests_page():
    st.markdown("## Buyer requests")
    st.write("Tell suppliers what you need.")

    with st.form("request_form"):
        title = st.text_input("Product needed")

        category = st.selectbox(
            "Category",
            [
                "Grains", "Tubers", "Fruits", "Vegetables",
                "Spices", "Livestock", "Other"
            ]
        )

        quantity = st.number_input(
            "Quantity needed",
            min_value=0.01,
            value=1.0
        )

        unit = st.selectbox(
            "Unit",
            ["kg", "bags", "cartons", "crates", "tonnes", "pieces", "other"]
        )

        location = st.text_input("Location")
        description = st.text_area("Additional details")

        submit = st.form_submit_button("Post request")

        if submit:
            if not title.strip() or not location.strip():
                st.error("Enter the product and location.")
            else:
                try:
                    supabase.table("buyer_requests").insert({
                        "buyer_id": st.session_state.user.id,
                        "title": title.strip(),
                        "category": category,
                        "quantity": quantity,
                        "unit": unit,
                        "location": location.strip(),
                        "description": description.strip()
                    }).execute()

                    st.success("Your request has been posted.")
                    st.rerun()
                except Exception as error:
                    st.error(f"Could not post request: {error}")

    st.divider()
    st.markdown("### What buyers are looking for")

    try:
        requests = supabase.table("buyer_requests").select("*").order(
            "created_at", desc=True
        ).execute().data or []

        if not requests:
            st.info("No buyer requests yet.")

        for request in requests:
            with st.container(border=True):
                st.markdown(f"**{request.get('title', 'Request')}**")
                st.write(
                    f"{request.get('quantity', '')} "
                    f"{request.get('unit', '')}"
                )
                st.caption(
                    f"{request.get('category', '')} · "
                    f"{request.get('location', '')}"
                )
                if request.get("description"):
                    st.write(request["description"])

    except Exception as error:
        st.error(f"Could not load requests: {error}")


# ---------------- MESSAGES ----------------

def messages_page():
    st.markdown("## Messages")

    user_id = st.session_state.user.id

    try:
        messages = supabase.table("messages").select("*").or_(
            f"sender_id.eq.{user_id},recipient_id.eq.{user_id}"
        ).order("created_at", desc=True).execute().data or []

        contacts = []

        for message in messages:
            contact = (
                message["recipient_id"]
                if message["sender_id"] == user_id
                else message["sender_id"]
            )
            if contact not in contacts:
                contacts.append(contact)

        if not contacts:
            st.info("You don't have any conversations yet.")
            return

        selected = st.selectbox(
            "Choose a conversation",
            contacts,
            format_func=lambda value: f"Conversation {str(value)[:8]}"
        )

        chat = supabase.table("messages").select("*").or_(
            f"and(sender_id.eq.{user_id},recipient_id.eq.{selected}),"
            f"and(sender_id.eq.{selected},recipient_id.eq.{user_id})"
        ).order("created_at").execute().data or []

        for message in chat:
            if message["sender_id"] == user_id:
                st.markdown(f"**You:** {message.get('content', '')}")
            else:
                st.markdown(f"**Them:** {message.get('content', '')}")

        with st.form("message_form"):
            content = st.text_input("Write a message")
            send = st.form_submit_button("Send")

            if send:
                if content.strip():
                    supabase.table("messages").insert({
                        "sender_id": user_id,
                        "recipient_id": selected,
                        "content": content.strip()
                    }).execute()
                    st.rerun()
                else:
                    st.warning("Type a message first.")

    except Exception as error:
        st.error(f"Could not load messages: {error}")


# ---------------- ORDERS ----------------

def orders_page():
    st.markdown("## My orders")

    user_id = st.session_state.user.id
    buyer_tab, seller_tab = st.tabs(
        ["Orders I've placed", "Orders I've received"]
    )

    with buyer_tab:
        try:
            orders = supabase.table("orders").select("*").eq(
                "buyer_id", user_id
            ).order("created_at", desc=True).execute().data or []

            if not orders:
                st.info("You haven't placed any orders yet.")

            for order in orders:
                with st.container(border=True):
                    st.markdown(f"**{order.get('product_title', 'Product')}**")
                    st.write(f"Quantity: {order.get('quantity')} {order.get('unit', '')}")
                    st.write(f"Total: {money(order.get('total_price'))}")
                    st.caption(f"Status: {order.get('status', 'Pending')}")

        except Exception as error:
            st.error(f"Could not load orders: {error}")

    with seller_tab:
        try:
            orders = supabase.table("orders").select("*").eq(
                "seller_id", user_id
            ).order("created_at", desc=True).execute().data or []

            if not orders:
                st.info("You haven't received any orders yet.")

            for order in orders:
                with st.container(border=True):
                    st.markdown(f"**{order.get('product_title', 'Product')}**")
                    st.write(f"Quantity: {order.get('quantity')} {order.get('unit', '')}")
                    st.write(f"Total: {money(order.get('total_price'))}")

                    statuses = [
                        "Pending", "Accepted", "Processing",
                        "Completed", "Cancelled"
                    ]

                    current = order.get("status", "Pending")
                    index = statuses.index(current) if current in statuses else 0

                    new_status = st.selectbox(
                        "Order status",
                        statuses,
                        index=index,
                        key=f"status_{order.get('id')}"
                    )

                    if st.button(
                        "Save status",
                        key=f"save_{order.get('id')}"
                    ):
                        supabase.table("orders").update({
                            "status": new_status
                        }).eq("id", order["id"]).eq(
                            "seller_id", user_id
                        ).execute()

                        st.success("Order updated.")
                        st.rerun()

        except Exception as error:
            st.error(f"Could not load received orders: {error}")


# ---------------- PROFILE ----------------

def profile_page():
    st.markdown("## My profile")

    user = st.session_state.user
    profile = get_profile(user.id)

    picture_url = profile.get("profile_picture_url")

    if picture_url:
        st.image(picture_url, width=130)

    with st.form("profile_form"):
        full_name = st.text_input(
            "Full name",
            value=profile.get("full_name") or ""
        )

        business_name = st.text_input(
            "Business name",
            value=profile.get("business_name") or ""
        )

        location = st.text_input(
            "Location",
            value=profile.get("location") or ""
        )

        registration_number = st.text_input(
            "Business registration number (optional)",
            value=profile.get("registration_number") or ""
        )

        phone = st.text_input(
            "Phone number (optional)",
            value=profile.get("phone") or ""
        )

        picture = st.file_uploader(
            "Profile picture (optional)",
            type=["jpg", "jpeg", "png", "webp"]
        )

        submit = st.form_submit_button("Save profile")

        if submit:
            try:
                new_picture_url = picture_url

                if picture:
                    new_picture_url = upload_image(
                        "profile-photos",
                        picture,
                        user.id
                    )

                supabase.table("profiles").upsert({
                    "id": user.id,
                    "full_name": full_name.strip(),
                    "business_name": business_name.strip(),
                    "location": location.strip(),
                    "registration_number": registration_number.strip(),
                    "phone": phone.strip(),
                    "profile_picture_url": new_picture_url
                }).execute()

                st.success("Your profile has been updated.")
                st.rerun()

            except Exception as error:
                st.error(f"Could not update profile: {error}")

    st.divider()
    st.caption(f"Account email: {user.email}")

    if st.button("Log out", use_container_width=True):
        logout()


# ---------------- NAVIGATION ----------------

def app_page():
    header()

    pages = [
        "Home",
        "Search",
        "Sell",
        "Requests",
        "Messages",
        "Orders",
        "Profile"
    ]

    if st.session_state.page not in pages:
        st.session_state.page = "Home"

    selected_page = st.radio(
        "Navigation",
        pages,
        index=pages.index(st.session_state.page),
        horizontal=True,
        label_visibility="collapsed"
    )

    st.session_state.page = selected_page

    if st.session_state.selected_product is not None:
        try:
            result = supabase.table("products").select("*").eq(
                "id", st.session_state.selected_product
            ).limit(1).execute()

            if result.data:
                product_details(result.data[0])
            else:
                st.warning("This product is no longer available.")
                st.session_state.selected_product = None
        except Exception as error:
            st.error(f"Could not open product: {error}")

        return

    if selected_page == "Home":
        home_page()
    elif selected_page == "Search":
        search_page()
    elif selected_page == "Sell":
        sell_page()
    elif selected_page == "Requests":
        requests_page()
    elif selected_page == "Messages":
        messages_page()
    elif selected_page == "Orders":
        orders_page()
    elif selected_page == "Profile":
        profile_page()


# ---------------- RUN APP ----------------

if st.session_state.user is None:
    auth_page()
else:
    app_page()

            
