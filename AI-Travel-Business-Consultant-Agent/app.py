import os
import ast
import streamlit as st
from dotenv import load_dotenv

from team import get_supervisor_response
from tools import (
    get_pending_bookings,
    read_booking_records,
    update_booking_status,
)
from integrations import process_approved_booking

# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

load_dotenv()
OWNER_PASSWORD = os.getenv("OWNER_PASSWORD", "")

st.set_page_config(
    page_title="AI Travel Business Consultant",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --------------------------------------------------
# STYLING
# --------------------------------------------------

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }

    .stApp {
        background:
            radial-gradient(circle at 8% 5%, rgba(35, 183, 190, .13), transparent 28%),
            radial-gradient(circle at 95% 18%, rgba(69, 120, 210, .12), transparent 25%),
            #F3F7FC;
        color: #18324B;
    }

    h1, h2, h3 {
        color: #142F49;
        font-family: 'Manrope', sans-serif;
        font-weight: 800;
    }

    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #102F49 0%, #174B62 100%);
    }
    [data-testid="stSidebar"] * {
        color: #FFFFFF !important;
    }

    .brand-row {
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 14px;
        margin-top: 12px;
    }
    .brand-icon {
        font-size: 42px;
        background: rgba(255,255,255,.85);
        border-radius: 18px;
        padding: 8px 13px;
        box-shadow: 0 8px 24px rgba(20,47,73,.10);
    }
    .brand-title {
        font-family: 'Manrope', sans-serif;
        font-size: clamp(25px, 3vw, 38px);
        font-weight: 800;
        color: #142F49;
        letter-spacing: -1.2px;
        line-height: 1.2;
    }
    .brand-subtitle {
        text-align: center;
        color: #60758A;
        font-size: 16px;
        margin-top: 8px;
        margin-bottom: 22px;
    }

    .hero {
        background: linear-gradient(115deg, #12334F 0%, #176B78 58%, #21A6A4 100%);
        border-radius: 24px;
        padding: 38px 42px;
        color: white;
        box-shadow: 0 18px 45px rgba(18, 51, 79, .18);
        margin: 22px 0 26px 0;
        position: relative;
        overflow: hidden;
    }
    .hero:after {
        content: "✈";
        position: absolute;
        right: 38px;
        top: 2px;
        font-size: 125px;
        opacity: .13;
        transform: rotate(-12deg);
    }
    .hero-kicker {
        color: #BDEFF0;
        text-transform: uppercase;
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 2px;
    }
    .hero h1 {
        color: white !important;
        font-size: clamp(30px, 4vw, 46px);
        line-height: 1.15;
        margin: 10px 0;
    }
    .hero p {
        color: #E1F4F5;
        font-size: 17px;
        max-width: 690px;
        margin-bottom: 0;
    }

    .section-label {
        color: #16858B;
        font-size: 12px;
        font-weight: 800;
        letter-spacing: 1.8px;
        text-transform: uppercase;
        margin: 18px 0 8px 0;
    }
    .portal-card {
        background: rgba(255,255,255,.94);
        border: 1px solid #DCE7F0;
        border-radius: 20px;
        padding: 26px 24px 22px 24px;
        min-height: 205px;
        box-shadow: 0 10px 28px rgba(27, 58, 85, .07);
        transition: transform .2s ease, box-shadow .2s ease;
    }
    .portal-card:hover {
        transform: translateY(-4px);
        box-shadow: 0 16px 34px rgba(27, 58, 85, .12);
    }
    .portal-icon {
        font-size: 34px;
        margin-bottom: 10px;
    }
    .portal-card h3 {
        font-size: 23px;
        margin: 0 0 8px 0;
    }
    .portal-card p {
        color: #63798D;
        font-size: 14px;
        line-height: 1.6;
        margin: 0;
    }
    .feature-strip {
        background: rgba(255,255,255,.75);
        border: 1px solid #E0E9F1;
        border-radius: 16px;
        padding: 16px 20px;
        color: #526B80;
        text-align: center;
        margin-top: 22px;
        font-size: 14px;
    }

    div.stButton > button {
        background: linear-gradient(100deg, #087F87, #12A3A0);
        color: white;
        border: 0;
        border-radius: 10px;
        padding: 10px 18px;
        font-weight: 700;
        min-height: 44px;
        transition: .2s ease;
    }
    div.stButton > button:hover {
        background: linear-gradient(100deg, #06666D, #0B8584);
        color: white;
        border: 0;
        box-shadow: 0 7px 18px rgba(8,127,135,.20);
    }
    div[data-testid="stMetric"] {
        background: white;
        border: 1px solid #DFE8F0;
        border-radius: 15px;
        padding: 16px;
        box-shadow: 0 5px 18px rgba(27,58,85,.04);
    }
    [data-testid="stChatMessage"] {
        border-radius: 14px;
    }
    .small-note {
        color: #708397;
        font-size: 12px;
        text-align: center;
        margin-top: 24px;
    }
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

defaults = {
    "portal_choice": None,
    "user_role": None,
    "owner_login": False,
    "messages_customer": [],
    "messages_owner": [],
}
for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# --------------------------------------------------
# COMMON UI
# --------------------------------------------------

def show_header():
    st.markdown("""
    <div class="brand-row">
        <div class="brand-icon">✈️</div>
        <div class="brand-title">AI Travel Business Consultant</div>
    </div>
    <div class="brand-subtitle">
        Your smart AI-powered assistant for travel planning and business management
    </div>
    """, unsafe_allow_html=True)
    st.divider()


def logout():
    st.session_state.portal_choice = None
    st.session_state.user_role = None
    st.session_state.owner_login = False
    st.rerun()


# --------------------------------------------------
# CHAT
# --------------------------------------------------

def show_chat(role):
    messages_key = "messages_customer" if role == "Customer" else "messages_owner"
    messages = st.session_state[messages_key]

    st.subheader("💬 Travel Business Assistant")
    st.caption("Ask questions naturally. The assistant can use the conversation above as context.")

    for message in messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    user_input = st.chat_input(
        "Ask about destinations, packages, bookings or business...",
        key=f"chat_input_{role}"
    )

    if user_input:
        messages.append({"role": "user", "content": user_input})

        with st.chat_message("user"):
            st.markdown(user_input)

        # Pass the conversation so follow-up messages such as
        # "Yes, confirm" retain the earlier booking details.
        conversation_context = "\n\n".join(
            f"{role if item['role'] == 'user' else 'Assistant'}: {item['content']}"
            for item in messages[-20:]
        )

        prompt_with_context = (
            "Continue this conversation. Use the previous messages as context. "
            "Do not ask again for information already provided. "
            "For a booking, only save it after the customer clearly confirms. "
            "When confirmed, use the booking-saving tool and report success only "
            "if the tool confirms that it was saved.\n\n"
            "CONVERSATION:\n"
            f"{conversation_context}\n\n"
            f"LATEST MESSAGE FROM {role.upper()}: {user_input}"
        )

        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    response = get_supervisor_response(prompt_with_context)
                    if not isinstance(response, str):
                        response = str(response)
                    st.markdown(response)
                except Exception as e:
                    response = f"Sorry, something went wrong: {e}"
                    st.error(response)

        messages.append({"role": "assistant", "content": response})
        st.rerun()


# --------------------------------------------------
# OWNER BOOKING DATA
# --------------------------------------------------

def get_bookings():
    try:
        result = get_pending_bookings.invoke({})
        bookings = []

        if isinstance(result, list):
            for item in result:
                if isinstance(item, dict):
                    bookings.append(item)
                elif isinstance(item, str):
                    try:
                        parsed = ast.literal_eval(item)
                        if isinstance(parsed, dict):
                            bookings.append(parsed)
                    except (ValueError, SyntaxError):
                        continue

        elif isinstance(result, dict):
            bookings.append(result)

        elif isinstance(result, str):
            # tools.py currently returns one Python-dictionary string per line.
            for line in result.splitlines():
                line = line.strip()
                if not line:
                    continue
                try:
                    parsed = ast.literal_eval(line)
                    if isinstance(parsed, dict):
                        bookings.append(parsed)
                except (ValueError, SyntaxError):
                    continue

        return bookings

    except Exception as e:
        st.error(f"Could not load bookings: {e}")
        return []


# --------------------------------------------------
# CUSTOMER PORTAL
# --------------------------------------------------

def customer_portal():
    show_header()
    st.title("👤 Customer Portal")
    st.write("Explore destinations, compare tour packages and plan your next trip.")

    c1, c2, c3 = st.columns(3)
    c1.metric("Portal", "Customer")
    c2.metric("AI Assistant", "Available")
    c3.metric("Travel Support", "24/7")

    st.divider()
    show_chat("Customer")

    st.sidebar.title("Customer Menu")
    st.sidebar.write("Welcome, Customer!")
    if st.sidebar.button("Clear Chat"):
        st.session_state.messages_customer = []
        st.rerun()
    if st.sidebar.button("Logout"):
        logout()


# --------------------------------------------------
# OWNER DASHBOARD
# --------------------------------------------------

def owner_dashboard():
    show_header()
    st.title("🏢 Business Dashboard")
    st.write("Manage customer booking requests and get support for your travel business.")

    pending_bookings = get_bookings()
    _, all_bookings = read_booking_records()
    approved_count = sum(
        1 for b in all_bookings
        if b.get("status", "").strip().lower() == "approved"
    )

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Pending Bookings", len(pending_bookings))
    c2.metric("Approved Bookings", approved_count)
    c3.metric("Total Bookings", len(all_bookings))
    c4.metric("Business Assistant", "Active")

    st.divider()
    st.subheader("Business Overview")
    st.write("Use the sidebar to chat with your business assistant or review customer booking requests.")

    if st.button("🔄 Refresh booking count"):
        st.rerun()


# --------------------------------------------------
# PENDING BOOKING MANAGEMENT
# --------------------------------------------------

def show_pending_bookings():
    show_header()
    st.title("📋 Pending Booking Requests")
    st.caption("Bookings waiting for owner approval.")

    feedback = st.session_state.pop("booking_action_feedback", None)
    if feedback:
        level, text = feedback
        if level == "success":
            st.success(text)
        elif level == "warning":
            st.warning(text)
        else:
            st.info(text)

    if st.button("🔄 Refresh bookings"):
        st.rerun()

    bookings = get_bookings()

    if not bookings:
        st.info("No pending booking requests.")
        st.caption("Only bookings with status 'Pending Approval' or 'Booking Request' appear here.")
        return

    st.success(f"{len(bookings)} pending booking request(s) found.")

    for booking in bookings:
        booking_id = booking.get("booking_id", "")
        customer_name = booking.get("customer_name", "Unknown")
        package_name = booking.get("package_name", "Unknown")
        travelers = booking.get("travelers", "N/A")
        travel_date = booking.get("travel_date", "N/A")
        amount = booking.get("estimated_total_amount", "N/A")
        status = booking.get("status", "Pending Approval")

        with st.container(border=True):
            st.subheader(f"Booking ID: {booking_id}")
            col1, col2 = st.columns(2)

            with col1:
                st.write(f"**Customer:** {customer_name}")
                st.write(f"**Package:** {package_name}")
                st.write(f"**Travelers:** {travelers}")

            with col2:
                st.write(f"**Travel Date:** {travel_date}")
                st.write(f"**Estimated Amount:** ₹{amount}")
                st.write(f"**Status:** {status}")

            approve_col, reject_col = st.columns(2)

            with approve_col:
                if st.button("✅ Approve", key=f"approve_{booking_id}"):
                    try:
                        result = update_booking_status.invoke({
                            "booking_id": booking_id,
                            "decision": "Approved"
                        })
                        integration_summary = process_approved_booking(booking_id)
                        summary_text = (
                            f"{result}\n\n"
                            f"- {integration_summary['sheet_message']}\n"
                            f"- {integration_summary['email_message']}"
                        )
                        level = (
                            "success"
                            if integration_summary["sheet_ok"] and integration_summary["email_ok"]
                            else "warning"
                        )
                        st.session_state["booking_action_feedback"] = (level, summary_text)
                        st.rerun()
                    except Exception as e:
                        st.error(f"Could not approve booking: {e}")

            with reject_col:
                if st.button("❌ Reject", key=f"reject_{booking_id}"):
                    try:
                        result = update_booking_status.invoke({
                            "booking_id": booking_id,
                            "decision": "Rejected"
                        })
                        st.session_state["booking_action_feedback"] = ("info", str(result))
                        st.rerun()
                    except Exception as e:
                        st.error(f"Could not reject booking: {e}")


# --------------------------------------------------
# OWNER PORTAL
# --------------------------------------------------

def owner_portal():
    st.sidebar.title("🏢 Owner Portal")
    selected_page = st.sidebar.radio(
        "Navigation",
        ["Business Dashboard", "Business Assistant", "View Pending Bookings"]
    )

    if selected_page == "Business Assistant":
        if st.sidebar.button("Clear Chat"):
            st.session_state.messages_owner = []
            st.rerun()

    if st.sidebar.button("Logout", key="owner_logout"):
        logout()

    if selected_page == "Business Dashboard":
        owner_dashboard()
    elif selected_page == "Business Assistant":
        show_header()
        show_chat("Owner")
    elif selected_page == "View Pending Bookings":
        show_pending_bookings()


# --------------------------------------------------
# WELCOME PAGE
# --------------------------------------------------

def welcome_page():
    show_header()

    st.markdown("""
    <div class="hero">
        <div class="hero-kicker">Plan smarter · Travel better</div>
        <h1>Your journey starts here.</h1>
        <p>
            One intelligent assistant for discovering destinations, planning tours,
            managing reservations and supporting your travel business.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="section-label">Choose your experience</div>', unsafe_allow_html=True)
    st.subheader("How would you like to continue?")

    customer_col, owner_col = st.columns(2, gap="large")

    with customer_col:
        st.markdown("""
        <div class="portal-card">
            <div class="portal-icon">🧳</div>
            <h3>Customer Portal</h3>
            <p>Discover destinations, explore tour packages, calculate trip costs
            and get help with your travel booking.</p>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Explore as Customer  →", key="enter_customer", use_container_width=True):
            st.session_state.user_role = "Customer"
            st.session_state.portal_choice = "Customer"
            st.rerun()

    with owner_col:
        st.markdown("""
        <div class="portal-card">
            <div class="portal-icon">🏢</div>
            <h3>Owner Portal</h3>
            <p>Review booking requests, approve or reject reservations and use
            your AI assistant for business support.</p>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Continue as Owner  →", key="enter_owner", use_container_width=True):
            st.session_state.portal_choice = "Owner"
            st.rerun()

    st.markdown("""
    <div class="feature-strip">
        🌍 Destination discovery &nbsp; • &nbsp; 💬 AI travel assistant
        &nbsp; • &nbsp; 📋 Booking management &nbsp; • &nbsp; 📊 Business support
    </div>
    <div class="small-note">AI Travel Business Consultant · Smart support for every journey</div>
    """, unsafe_allow_html=True)


# --------------------------------------------------
# MAIN APPLICATION
# --------------------------------------------------

if st.session_state.user_role is None:

    if st.session_state.portal_choice is None:
        welcome_page()

    elif st.session_state.portal_choice == "Owner":
        show_header()
        st.title("🔐 Owner Login")
        st.write("Please enter your owner password to continue.")

        if not OWNER_PASSWORD:
            st.warning("OWNER_PASSWORD is not configured in .env.")

        with st.form("owner_login_form"):
            password = st.text_input("Enter Owner Password", type="password")
            login_button = st.form_submit_button("Login")

            if login_button:
                if OWNER_PASSWORD and password == OWNER_PASSWORD:
                    st.session_state.owner_login = True
                    st.session_state.user_role = "Owner"
                    st.success("Login successful!")
                    st.rerun()
                else:
                    st.error("Incorrect password. Please try again.")

        if st.button("⬅ Back"):
            st.session_state.portal_choice = None
            st.rerun()

elif st.session_state.user_role == "Customer":
    customer_portal()

elif st.session_state.user_role == "Owner":
    if st.session_state.owner_login:
        owner_portal()
    else:
        st.session_state.user_role = None
        st.session_state.portal_choice = None
        st.rerun()
