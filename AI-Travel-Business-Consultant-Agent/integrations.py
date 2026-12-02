
import os
import smtplib
import logging

from email.message import EmailMessage
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

SHEET_ID = os.getenv("TRAVEL_GOOGLE_SHEET_ID")
GOOGLE_CREDENTIALS = os.getenv(
    "TRAVEL_GOOGLE_CREDENTIALS", "credentials.json"
)

GMAIL_ADDRESS = os.getenv("TRAVEL_GMAIL_ADDRESS")
GMAIL_PASSWORD = os.getenv("TRAVEL_GMAIL_APP_PASSWORD")
OWNER_EMAIL = os.getenv("TRAVEL_OWNER_EMAIL")

SHEET_HEADERS = [
    "Booking ID",
    "Customer Name",
    "Customer Email",
    "Package ID",
    "Package Name",
    "Travelers",
    "Travel Date",
    "Estimated Total Amount",
    "Status"
]


def get_worksheet():
    """Connect to the separate Travel Google Sheet."""

    if not SHEET_ID:
        raise ValueError("Travel Google Sheet ID is missing.")

    if not os.path.exists(GOOGLE_CREDENTIALS):
        raise FileNotFoundError(
            "Travel Google credentials file not found."
        )

    import gspread
    from google.oauth2.service_account import Credentials

    scopes = [
        "https://www.googleapis.com/auth/spreadsheets"
    ]

    credentials = Credentials.from_service_account_file(
        GOOGLE_CREDENTIALS,
        scopes=scopes
    )

    client = gspread.authorize(credentials)
    spreadsheet = client.open_by_key(SHEET_ID)

    worksheet = spreadsheet.sheet1

    if not worksheet.get_all_values():
        worksheet.append_row(SHEET_HEADERS)

    return worksheet


def sync_booking_to_sheet(booking):
    """Add or update one travel booking in Google Sheets."""

    worksheet = get_worksheet()

    values = [
        booking.get("booking_id", ""),
        booking.get("customer_name", ""),
        booking.get("customer_email", ""),
        booking.get("package_id", ""),
        booking.get("package_name", ""),
        booking.get("travelers", ""),
        booking.get("travel_date", ""),
        booking.get("estimated_total_amount", ""),
        booking.get("status", "")
    ]

    booking_ids = worksheet.col_values(1)

    if booking["booking_id"] in booking_ids:
        row_number = booking_ids.index(
            booking["booking_id"]
        ) + 1

        if row_number == 1:
            raise ValueError("Invalid booking row.")

        worksheet.update(
            range_name=f"A{row_number}:I{row_number}",
            values=[values]
        )
    else:
        worksheet.append_row(values)

    return "Travel booking synchronized with Google Sheets."


def send_booking_confirmation_email(booking):
    """Email the customer after owner approval."""

    customer_email = booking.get("customer_email", "").strip()

    if not customer_email:
        logger.warning(
            "No customer email for booking %s",
            booking.get("booking_id")
        )
        return False

    if not GMAIL_ADDRESS or not GMAIL_PASSWORD:
        raise ValueError("Travel Gmail settings are missing.")

    message = EmailMessage()

    message["Subject"] = (
        f"Travel Booking Confirmed - {booking['booking_id']}"
    )

    message["From"] = GMAIL_ADDRESS
    message["To"] = customer_email

    if OWNER_EMAIL:
        message["Cc"] = OWNER_EMAIL

    message.set_content(f"""
Dear {booking.get('customer_name', 'Customer')},

Your travel booking has been approved!

BOOKING DETAILS

Booking ID: {booking.get('booking_id')}
Package: {booking.get('package_name')}
Travelers: {booking.get('travelers')}
Travel Date: {booking.get('travel_date')}
Estimated Amount: Rs. {booking.get('estimated_total_amount')}

Status: APPROVED

Thank you for choosing our travel agency.

Regards,
AI Travel Business Consultant Agent
""")

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(GMAIL_ADDRESS, GMAIL_PASSWORD)
        server.send_message(message)

    return True
