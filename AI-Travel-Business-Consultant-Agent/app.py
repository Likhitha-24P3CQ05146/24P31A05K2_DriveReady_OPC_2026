
import sys
import ast
import streamlit as st
from team import get_supervisor_response
from tools import get_pending_bookings, update_booking_status


# =====================================
# TERMINAL APPROVAL MODE
# =====================================

def terminal_approval():

    print("\n===== TRAVEL BOOKING APPROVAL =====")

    result = get_pending_bookings.invoke({})

    if result in [
        "No pending bookings found.",
        "No booking records found."
    ]:
        print("\nNo pending bookings.")
        return

    bookings = [
        ast.literal_eval(line)
        for line in result.splitlines()
        if line.strip()
    ]

    for booking in bookings:

        print("\n------------------------------")
        print("Booking ID:", booking["booking_id"])
        print("Customer:", booking["customer_name"])
        print("Package:", booking["package_name"])
        print("Travelers:", booking["travelers"])
        print("Travel Date:", booking["travel_date"])
        print("Total Amount: Rs.", booking["estimated_total_amount"])
        print("Status:", booking["status"])

        while True:
            choice = input(
                "\nDo you want to approve this booking? (Yes/No): "
            ).strip().lower()

            if choice in ["yes", "y"]:
                decision = "Approved"
                break

            elif choice in ["no", "n"]:
                decision = "Rejected"
                break

            else:
                print("Please enter Yes or No.")

        response = update_booking_status.invoke({
            "booking_id": booking["booking_id"],
            "decision": decision
        })

        print("\n", response)

    print("\n===== APPROVAL PROCESS COMPLETED =====")


# Run terminal mode when requested
if "--terminal-approval" in sys.argv:
    terminal_approval()

else:

    # =====================================
    # STREAMLIT APPLICATION
    # =====================================

    st.set_page_config(
        page_title="AI Travel Business Consultant",
        page_icon="✈️",
        layout="wide"
    )

    st.title("✈️ AI Travel Business Consultant Agent")

    st.write(
        "Your intelligent business assistant for travel "
        "planning, tourism analysis and business growth."
    )

    st.divider()

    # Initialize chat history
    if "messages" not in st.session_state:
        st.session_state.messages = []

    # Display previous messages
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Chat input
    user_input = st.chat_input(
        "Ask your travel business question..."
    )

    if user_input:

        st.session_state.messages.append({
            "role": "user",
            "content": user_input
        })

        with st.chat_message("user"):
            st.markdown(user_input)

        with st.chat_message("assistant"):
            with st.spinner("Analyzing your travel business question..."):
                try:
                    response = get_supervisor_response(user_input)
                    st.markdown(response)

                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": response
                    })

                except Exception as e:
                    st.error(f"Something went wrong: {e}")

    # Sidebar
    with st.sidebar:

        st.header("About the Agent")

        st.write(
            "An AI-powered travel business consultant "
            "for tourism entrepreneurs and travel agencies."
        )

        st.subheader("Available Capabilities")
        st.write("✓ Tour package financial calculations")
        st.write("✓ Profit and revenue estimation")
        st.write("✓ Travel business recommendations")
        st.write("✓ Customer booking requests")
        st.write("✓ Owner booking approval")

        st.divider()

        st.header("🔐 Owner Booking Approval")

        if st.button("View Pending Bookings"):
            st.session_state.show_pending = True

        if st.session_state.get("show_pending", False):

            try:
                result = get_pending_bookings.invoke({})

                if result in [
                    "No pending bookings found.",
                    "No booking records found."
                ]:
                    st.info("No pending bookings.")

                else:
                    bookings = [
                        ast.literal_eval(line)
                        for line in result.splitlines()
                        if line.strip()
                    ]

                    for booking in bookings:

                        st.divider()

                        st.write("**Booking ID:**", booking["booking_id"])
                        st.write("**Customer:**", booking["customer_name"])
                        st.write("**Package:**", booking["package_name"])
                        st.write("**Travelers:**", booking["travelers"])
                        st.write("**Travel Date:**", booking["travel_date"])
                        st.write(
                            "**Estimated Total:** ₹",
                            booking["estimated_total_amount"]
                        )

                        booking_id = booking["booking_id"]

                        col1, col2 = st.columns(2)

                        with col1:
                            if st.button(
                                "Yes - Approve",
                                key=f"approve_{booking_id}"
                            ):
                                response = update_booking_status.invoke({
                                    "booking_id": booking_id,
                                    "decision": "Approved"
                                })
                                st.success(response)
                                st.rerun()

                        with col2:
                            if st.button(
                                "No - Reject",
                                key=f"reject_{booking_id}"
                            ):
                                response = update_booking_status.invoke({
                                    "booking_id": booking_id,
                                    "decision": "Rejected"
                                })
                                st.warning(response)
                                st.rerun()

            except Exception as e:
                st.error(f"Could not load bookings: {e}")

        st.divider()

        if st.button("Clear Chat"):
            st.session_state.messages = []
            st.rerun()
