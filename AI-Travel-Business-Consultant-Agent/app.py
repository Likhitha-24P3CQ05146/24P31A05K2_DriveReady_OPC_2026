
import os
import ast
import streamlit as st
from dotenv import load_dotenv

from team import get_supervisor_response

from tools import (
    get_pending_bookings,
    update_booking_status,
    read_booking_records,
    write_booking_records
)

from integrations import (
    sync_booking_to_sheet,
    send_booking_confirmation_email
)


# --------------------------------------------------
# LOAD ENVIRONMENT VARIABLES
# --------------------------------------------------

load_dotenv()

OWNER_PASSWORD = os.getenv("OWNER_PASSWORD", "")


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="AI Travel Business Consultant",
    page_icon="✈️",
    layout="wide"
)


# --------------------------------------------------
# CUSTOM CSS
# --------------------------------------------------

st.markdown("""
<style>
    .stApp {
        background-color: #F4F8FC;
        color: #172B4D;
    }

    h1, h2, h3 {
        color: #102A43;
    }

    [data-testid="stSidebar"] {
        background-color: #102A43;
    }

    [data-testid="stSidebar"] * {
        color: white !important;
    }

    .main-title {
        color: #102A43;
        font-size: 32px;
        font-weight: bold;
        text-align: center;
    }

    .subtitle {
        color: #486581;
        text-align: center;
        font-size: 16px;
    }

    div.stButton > button {
        background-color: #008C95;
        color: white;
        border-radius: 8px;
        border: none;
        padding: 10px 20px;
        font-weight: bold;
    }

    div.stButton > button:hover {
        background-color: #006D75;
        color: white;
    }

    div[data-testid="stMetric"] {
        background-color: white;
        border: 1px solid #D9E2EC;
        padding: 18px;
        border-radius: 10px;
    }

    .portal-card {
        background-color: white;
        padding: 25px;
        border-radius: 12px;
        border: 1px solid #D9E2EC;
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "portal_choice" not in st.session_state:
    st.session_state.portal_choice = None

if "user_role" not in st.session_state:
    st.session_state.user_role = None

if "owner_login" not in st.session_state:
    st.session_state.owner_login = False

if "messages_customer" not in st.session_state:
    st.session_state.messages_customer = []

if "messages_owner" not in st.session_state:
    st.session_state.messages_owner = []


# --------------------------------------------------
# HEADER
# --------------------------------------------------

def show_header():

    st.markdown(
        '<div class="main-title">✈️ AI Travel Business Consultant</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">Your Smart AI-Powered Travel Business Assistant</div>',
        unsafe_allow_html=True
    )

    st.divider()


# --------------------------------------------------
# LOGOUT
# --------------------------------------------------

def logout():

    st.session_state.portal_choice = None
    st.session_state.user_role = None
    st.session_state.owner_login = False

    st.rerun()


# --------------------------------------------------
# CHAT FUNCTION
# --------------------------------------------------

def show_chat(role):

    if role == "Customer":
        messages = st.session_state.messages_customer
    else:
        messages = st.session_state.messages_owner

    st.subheader("💬 Travel Business Assistant")

    for message in messages:

        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    user_input = st.chat_input(
        "Ask me anything about travel...",
        key=f"chat_input_{role}"
    )

    if user_input:

        messages.append({
            "role": "user",
            "content": user_input
        })

        with st.chat_message("user"):
            st.markdown(user_input)

        with st.chat_message("assistant"):

            with st.spinner("Thinking..."):

                try:

                    response = get_supervisor_response(user_input)

                    if not isinstance(response, str):
                        response = str(response)

                    st.markdown(response)

                except Exception as e:

                    response = f"Sorry, something went wrong: {e}"
                    st.error(response)

        messages.append({
            "role": "assistant",
            "content": response
        })

        st.rerun()


# --------------------------------------------------
# GET PENDING BOOKINGS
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

            try:

                parsed = ast.literal_eval(result)

                if isinstance(parsed, dict):
                    bookings.append(parsed)

                elif isinstance(parsed, list):

                    bookings.extend(
                        item for item in parsed
                        if isinstance(item, dict)
                    )

            except (ValueError, SyntaxError):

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
# APPROVE BOOKING AND RUN INTEGRATIONS
# --------------------------------------------------

def process_approved_booking(booking_id):

    # Update booking status
    result = update_booking_status.invoke({
        "booking_id": booking_id,
        "decision": "Approved"
    })

    # Read the latest booking records
    fieldnames, bookings = read_booking_records()

    booking = next(
        (
            item for item in bookings
            if item.get("booking_id") == booking_id
        ),
        None
    )

    if booking is None:
        return str(result)

    # Stop if booking was rejected or not approved
    if booking.get("status") != "Approved":
        return str(result)

    messages = [str(result)]

    # ----------------------------------------------
    # GOOGLE SHEETS SYNCHRONIZATION
    # ----------------------------------------------

    try:

        sync_result = sync_booking_to_sheet(booking)

        messages.append(
            "Google Sheets: Successfully synchronized."
        )

    except Exception as e:

        messages.append(
            f"Google Sheets synchronization failed: {e}"
        )

    # ----------------------------------------------
    # GMAIL CONFIRMATION
    # ----------------------------------------------

    if booking.get("confirmation_email_sent") == "Yes":

        messages.append(
            "Gmail: Confirmation email was already sent."
        )

    else:

        try:

            email_sent = send_booking_confirmation_email(booking)

            if email_sent:

                booking["confirmation_email_sent"] = "Yes"

                write_booking_records(fieldnames, bookings)

                messages.append(
                    "Gmail: Customer confirmation email sent successfully."
                )

            else:

                messages.append(
                    "Gmail: Confirmation email was not sent."
                )

        except Exception as e:

            messages.append(
                f"Gmail confirmation failed: {e}"
            )

    return "\n\n".join(messages)


# --------------------------------------------------
# CUSTOMER PORTAL
# --------------------------------------------------

def customer_portal():

    show_header()

    st.title("👤 Customer Portal")

    st.write(
        "Welcome! I can help you explore destinations, "
        "find tour packages, and plan your trips."
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Portal", "Customer")

    with col2:
        st.metric("AI Assistant", "Available")

    with col3:
        st.metric("Travel Support", "24/7")

    st.divider()

    show_chat("Customer")

    st.sidebar.title("Customer Menu")

    st.sidebar.write("Welcome, Customer!")

    if st.sidebar.button("Logout"):
        logout()


# --------------------------------------------------
# OWNER DASHBOARD
# --------------------------------------------------

def owner_dashboard():

    show_header()

    st.title("🏢 Business Dashboard")

    st.write(
        "Welcome to your AI Travel Business Management Dashboard."
    )

    bookings = get_bookings()

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Pending Bookings", len(bookings))

    with col2:
        st.metric("Business Assistant", "Active")

    with col3:
        st.metric("AI Support", "Available")

    st.divider()

    st.subheader("Business Overview")

    st.write(
        "Use the sidebar to access your AI Business Assistant "
        "or manage customer booking requests."
    )


# --------------------------------------------------
# OWNER BOOKING MANAGEMENT
# --------------------------------------------------

def show_pending_bookings():

    show_header()

    st.title("📋 Pending Booking Requests")

    bookings = get_bookings()

    if bookings:

        st.success(
            f"{len(bookings)} pending booking request(s) found."
        )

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

                col_approve, col_reject = st.columns(2)

                # ----------------------------------
                # APPROVE BOOKING
                # ----------------------------------

                with col_approve:

                    if st.button(
                        "✅ Approve",
                        key=f"approve_{booking_id}"
                    ):

                        try:

                            result = process_approved_booking(
                                booking_id
                            )

                            st.success(result)

                            st.rerun()

                        except Exception as e:

                            st.error(
                                f"Could not approve booking: {e}"
                            )

                # ----------------------------------
                # REJECT BOOKING
                # ----------------------------------

                with col_reject:

                    if st.button(
                        "❌ Reject",
                        key=f"reject_{booking_id}"
                    ):

                        try:

                            result = update_booking_status.invoke({
                                "booking_id": booking_id,
                                "decision": "Rejected"
                            })

                            st.success(str(result))

                            st.rerun()

                        except Exception as e:

                            st.error(
                                f"Could not reject booking: {e}"
                            )

    else:

        st.info("No pending booking requests.")


# --------------------------------------------------
# OWNER PORTAL
# --------------------------------------------------

def owner_portal():

    st.sidebar.title("🏢 Owner Portal")

    selected_page = st.sidebar.radio(
        "Navigation",
        [
            "Business Dashboard",
            "Business Assistant",
            "View Pending Bookings"
        ]
    )

    if st.sidebar.button("Logout"):
        logout()

    if selected_page == "Business Dashboard":

        owner_dashboard()

    elif selected_page == "Business Assistant":

        show_header()

        show_chat("Owner")

    elif selected_page == "View Pending Bookings":

        show_pending_bookings()


# --------------------------------------------------
# MAIN APPLICATION
# --------------------------------------------------

if st.session_state.user_role is None:

    # STEP 1: PORTAL SELECTION

    if st.session_state.portal_choice is None:

        show_header()

        st.title("Welcome!")

        st.write(
            "Please select how you want to access the "
            "AI Travel Business Consultant."
        )

        col1, col2 = st.columns(2)

        with col1:

            st.markdown("""
            <div class="portal-card">
                <h2>👤 Customer Portal</h2>
                <p>Explore destinations, packages and travel costs.</p>
            </div>
            """, unsafe_allow_html=True)

            if st.button(
                "Enter Customer Portal",
                use_container_width=True
            ):

                st.session_state.user_role = "Customer"
                st.session_state.portal_choice = "Customer"

                st.rerun()

        with col2:

            st.markdown("""
            <div class="portal-card">
                <h2>🏢 Owner Portal</h2>
                <p>Manage your travel business and customer bookings.</p>
            </div>
            """, unsafe_allow_html=True)

            if st.button(
                "Enter Owner Portal",
                use_container_width=True
            ):

                st.session_state.portal_choice = "Owner"

                st.rerun()

    # STEP 2: OWNER LOGIN SCREEN

    elif st.session_state.portal_choice == "Owner":

        show_header()

        st.title("🔐 Owner Login")

        st.write("Please enter your owner password to continue.")

        with st.form("owner_login_form"):

            password = st.text_input(
                "Enter Owner Password",
                type="password"
            )

            login_button = st.form_submit_button("Login")

            if login_button:

                if OWNER_PASSWORD and password == OWNER_PASSWORD:

                    st.session_state.owner_login = True
                    st.session_state.user_role = "Owner"

                    st.success("Login successful!")

                    st.rerun()

                else:

                    st.error(
                        "Incorrect password. Please try again."
                    )

        if st.button("⬅ Back"):

            st.session_state.portal_choice = None

            st.rerun()


# STEP 3: CUSTOMER PORTAL

elif st.session_state.user_role == "Customer":

    customer_portal()


# STEP 4: OWNER PORTAL

elif st.session_state.user_role == "Owner":

    if st.session_state.owner_login:

        owner_portal()

    else:

        st.session_state.user_role = None
        st.session_state.portal_choice = None

        st.rerun()
