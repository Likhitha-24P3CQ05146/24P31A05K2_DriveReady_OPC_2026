
import os
import smtplib
import logging

from pathlib import Path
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


def resolve_credentials_path():
    """Resolve Google credentials path relative to the project if needed."""

    if os.path.exists(GOOGLE_CREDENTIALS):
        return GOOGLE_CREDENTIALS

    project_relative = Path(__file__).resolve().parent / GOOGLE_CREDENTIALS
    if project_relative.exists():
        return str(project_relative)

    return GOOGLE_CREDENTIALS


def get_worksheet():
    """Connect to the separate Travel Google Sheet."""

    if not SHEET_ID:
        raise ValueError("Travel Google Sheet ID is missing.")

    creds_path = resolve_credentials_path()

    if not os.path.exists(creds_path):
        raise FileNotFoundError(
            "Travel Google credentials file not found."
        )

    import gspread
    from google.oauth2.service_account import Credentials

    scopes = [
        "https://www.googleapis.com/auth/spreadsheets"
    ]

    credentials = Credentials.from_service_account_file(
        creds_path,
        scopes=scopes
    )

    client = gspread.authorize(credentials)
    spreadsheet = client.open_by_key(SHEET_ID)

    worksheet = spreadsheet.sheet1

    all_values = worksheet.get_all_values()
    if not all_values:
        worksheet.append_row(SHEET_HEADERS)
    elif not all_values[0] or all_values[0][0].strip().lower() != "booking id":
        worksheet.insert_row(SHEET_HEADERS, 1)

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


def process_approved_booking(booking_id: str) -> dict:
    """Sync an approved booking to Google Sheets and send confirmation email."""

    from tools import read_booking_records, write_booking_records

    fieldnames, bookings = read_booking_records()

    booking = next(
        (
            item for item in bookings
            if item.get("booking_id", "").strip().lower()
            == booking_id.strip().lower()
        ),
        None
    )

    if booking is None:
        return {
            "found": False,
            "sheet_ok": False,
            "sheet_message": "Booking record not found.",
            "email_ok": False,
            "email_message": "Booking record not found."
        }

    # 1. Google Sheets sync
    sheet_ok = False
    try:
        sheet_result = sync_booking_to_sheet(booking)
        sheet_ok = True
        sheet_message = "Google Sheets: Successfully synchronized."
        logger.info(sheet_result)
    except Exception as exc:
        logger.exception("Google Sheets synchronization failed")
        sheet_message = (
            f"Google Sheets: Synchronization failed ({exc})."
        )

    # 2. Gmail confirmation
    email_ok = False
    if booking.get("confirmation_email_sent") == "Yes":
        email_ok = True
        email_message = "Gmail: Confirmation email was already sent."
    else:
        try:
            email_sent = send_booking_confirmation_email(booking)
            if email_sent:
                booking["confirmation_email_sent"] = "Yes"
                write_booking_records(fieldnames, bookings)
                email_ok = True
                email_message = "Gmail: Customer confirmation email sent."
            else:
                email_message = (
                    "Gmail: Email was not sent. Check the customer email."
                )
        except Exception:
            logger.exception("Confirmation email failed")
            email_message = (
                "Gmail: Email sending failed. Check Gmail configuration."
            )

    return {
        "found": True,
        "booking": booking,
        "sheet_ok": sheet_ok,
        "sheet_message": sheet_message,
        "email_ok": email_ok,
        "email_message": email_message
    }
