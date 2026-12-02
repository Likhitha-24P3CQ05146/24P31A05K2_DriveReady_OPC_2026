
# ==========================================
# AI TRAVEL BUSINESS CONSULTANT AGENT
# TELEGRAM BOOKING BOT
# ==========================================

import os
import re
import logging
from datetime import datetime

from dotenv import load_dotenv

from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup
)

from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ConversationHandler,
    ContextTypes,
    filters
)

from tools import (
    save_travel_booking,
    update_booking_status,
    read_booking_records,
    write_booking_records
)

from integrations import (
    sync_booking_to_sheet,
    send_booking_confirmation_email
)


# ==========================================
# CONFIGURATION
# ==========================================

load_dotenv()

BOT_TOKEN = os.getenv("TRAVEL_TELEGRAM_BOT_TOKEN")
OWNER_CHAT_ID = os.getenv("TRAVEL_OWNER_CHAT_ID")

if not BOT_TOKEN:
    raise ValueError("TRAVEL_TELEGRAM_BOT_TOKEN is missing in .env")

if not OWNER_CHAT_ID:
    raise ValueError("TRAVEL_OWNER_CHAT_ID is missing in .env")

OWNER_CHAT_ID = int(OWNER_CHAT_ID)


logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)

logger = logging.getLogger(__name__)


# ==========================================
# CONVERSATION STATES
# ==========================================

NAME, EMAIL, PACKAGE, TRAVELERS, DATE = range(5)


# ==========================================
# START COMMAND
# ==========================================

async def start(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    await update.message.reply_text(
        "Welcome to AI Travel Business Consultant!\n\n"
        "I can help you submit a travel booking request.\n\n"
        "Use /book to start a new booking."
    )


# ==========================================
# START BOOKING
# ==========================================

async def book(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    context.user_data.clear()

    await update.message.reply_text(
        "Let's create your travel booking!\n\n"
        "Please enter your full name:"
    )

    return NAME


# ==========================================
# GET CUSTOMER NAME
# ==========================================

async def get_name(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    name = update.message.text.strip()

    if not name:
        await update.message.reply_text(
            "Please enter a valid name."
        )
        return NAME

    context.user_data["customer_name"] = name

    await update.message.reply_text(
        "Please enter your email address:"
    )

    return EMAIL


# ==========================================
# GET CUSTOMER EMAIL
# ==========================================

async def get_email(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    email = update.message.text.strip()

    if not re.fullmatch(
        r"[^@\s]+@[^@\s]+\.[^@\s]+",
        email
    ):
        await update.message.reply_text(
            "Please enter a valid email address."
        )
        return EMAIL

    context.user_data["customer_email"] = email

    await update.message.reply_text(
        "Enter your travel package ID.\n\n"
        "Example: P001\n\n"
        "Use /cancel to stop booking."
    )

    return PACKAGE


# ==========================================
# GET PACKAGE ID
# ==========================================

async def get_package(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    package_id = update.message.text.strip().upper()

    context.user_data["package_id"] = package_id

    await update.message.reply_text(
        "How many travelers are going?"
    )

    return TRAVELERS


# ==========================================
# GET NUMBER OF TRAVELERS
# ==========================================

async def get_travelers(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    try:

        travelers = int(update.message.text.strip())

        if travelers <= 0:
            raise ValueError

    except ValueError:

        await update.message.reply_text(
            "Please enter a valid positive number of travelers."
        )

        return TRAVELERS

    context.user_data["travelers"] = travelers

    await update.message.reply_text(
        "Enter your travel date in YYYY-MM-DD format.\n\n"
        "Example: 2027-01-15"
    )

    return DATE


# ==========================================
# GET DATE AND SAVE BOOKING
# ==========================================

async def get_date(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    travel_date = update.message.text.strip()

    try:

        datetime.strptime(travel_date, "%Y-%m-%d")

    except ValueError:

        await update.message.reply_text(
            "Invalid date format.\n"
            "Please enter the date as YYYY-MM-DD."
        )

        return DATE

    context.user_data["travel_date"] = travel_date

    booking_details = {
        "customer_name": context.user_data["customer_name"],
        "customer_email": context.user_data["customer_email"],
        "package_id": context.user_data["package_id"],
        "travelers": context.user_data["travelers"],
        "travel_date": context.user_data["travel_date"]
    }

    try:

        result = save_travel_booking.invoke(booking_details)

    except Exception:

        logger.exception("Unable to save booking")

        await update.message.reply_text(
            "Sorry, the booking could not be saved. Please try again later."
        )

        return ConversationHandler.END

    if str(result).startswith("Error:"):

        await update.message.reply_text(str(result))

        return ConversationHandler.END

    booking_match = re.search(
        r"Booking ID:\s*(B\d+)",
        str(result)
    )

    if not booking_match:

        await update.message.reply_text(
            "Booking could not be completed. Please contact the travel agency."
        )

        return ConversationHandler.END

    booking_id = booking_match.group(1)

    # Notify the owner with approval buttons
    keyboard = [
        [
            InlineKeyboardButton(
                "Approve",
                callback_data=f"approve:{booking_id}"
            ),
            InlineKeyboardButton(
                "Reject",
                callback_data=f"reject:{booking_id}"
            )
        ]
    ]

    reply_markup = InlineKeyboardMarkup(keyboard)

    owner_message = (
        "NEW TRAVEL BOOKING REQUEST\n\n"
        f"Booking ID: {booking_id}\n"
        f"Customer: {booking_details['customer_name']}\n"
        f"Email: {booking_details['customer_email']}\n"
        f"Package ID: {booking_details['package_id']}\n"
        f"Travelers: {booking_details['travelers']}\n"
        f"Travel Date: {booking_details['travel_date']}\n\n"
        "Please approve or reject this booking."
    )

    try:

        await context.bot.send_message(
            chat_id=OWNER_CHAT_ID,
            text=owner_message,
            reply_markup=reply_markup
        )

        owner_notified = True

    except Exception:

        logger.exception("Could not notify owner")

        owner_notified = False

    customer_message = (
        f"{result}\n\n"
        "Your request has been submitted."
    )

    if owner_notified:

        customer_message += (
            "\nThe travel agency owner has been notified. "
            "Your booking is not confirmed yet."
        )

    else:

        customer_message += (
            "\nHowever, the owner notification failed. "
            "Please contact the travel agency."
        )

    await update.message.reply_text(customer_message)

    context.user_data.clear()

    return ConversationHandler.END


# ==========================================
# OWNER APPROVAL / REJECTION
# ==========================================

async def owner_decision(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    query = update.callback_query

    await query.answer()

    # Only the configured owner can make decisions
    if query.from_user.id != OWNER_CHAT_ID:

        await query.answer(
            "You are not authorized to make this decision.",
            show_alert=True
        )

        return

    action, booking_id = query.data.split(":", 1)

    decision = (
        "approved" if action == "approve"
        else "rejected"
    )

    try:

        result = update_booking_status.invoke({
            "booking_id": booking_id,
            "decision": decision
        })

    except Exception:

        logger.exception("Booking status update failed")

        await query.edit_message_text(
            "Unable to update this booking. Please try again."
        )

        return

    # Read the latest booking record
    fieldnames, bookings = read_booking_records()

    booking = next(
        (
            item for item in bookings
            if item.get("booking_id") == booking_id
        ),
        None
    )

    if booking is None:

        await query.edit_message_text(
            "Booking record not found."
        )

        return

    actual_status = booking.get("status", "")

    if actual_status == "Rejected":

        await query.edit_message_text(
            f"Booking {booking_id} has been rejected.\n\n"
            "The booking record has been updated."
        )

        return

    if actual_status != "Approved":

        await query.edit_message_text(str(result))

        return

    # ======================================
    # APPROVED BOOKING: GOOGLE SHEETS
    # ======================================

    sheet_message = ""

    try:

        sheet_result = sync_booking_to_sheet(booking)

        sheet_message = (
            "\nGoogle Sheets: Successfully synchronized."
        )

        logger.info(sheet_result)

    except Exception:

        logger.exception("Google Sheets synchronization failed")

        sheet_message = (
            "\nGoogle Sheets: Synchronization failed. "
            "Check the configuration."
        )

    # ======================================
    # APPROVED BOOKING: GMAIL
    # ======================================

    email_message = ""

    if booking.get("confirmation_email_sent") == "Yes":

        email_message = (
            "\nGmail: Confirmation email was already sent."
        )

    else:

        try:

            email_sent = send_booking_confirmation_email(booking)

            if email_sent:

                # Mark email as sent in the existing CSV
                booking["confirmation_email_sent"] = "Yes"

                write_booking_records(fieldnames, bookings)

                email_message = (
                    "\nGmail: Customer confirmation email sent."
                )

            else:

                email_message = (
                    "\nGmail: Email was not sent. "
                    "Check the customer email."
                )

        except Exception:

            logger.exception("Confirmation email failed")

            email_message = (
                "\nGmail: Email sending failed. "
                "Check Gmail configuration."
            )

    # ======================================
    # OWNER FINAL MESSAGE
    # ======================================

    await query.edit_message_text(
        f"Booking {booking_id} approved successfully.\n"
        f"{sheet_message}\n"
        f"{email_message}"
    )


# ==========================================
# CANCEL BOOKING
# ==========================================

async def cancel(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    context.user_data.clear()

    await update.message.reply_text(
        "Booking process cancelled.\n"
        "Use /book whenever you want to start again."
    )

    return ConversationHandler.END


# ==========================================
# MAIN FUNCTION
# ==========================================

def main():

    application = (
        Application.builder()
        .token(BOT_TOKEN)
        .build()
    )

    booking_conversation = ConversationHandler(

        entry_points=[
            CommandHandler("book", book)
        ],

        states={

            NAME: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    get_name
                )
            ],

            EMAIL: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    get_email
                )
            ],

            PACKAGE: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    get_package
                )
            ],

            TRAVELERS: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    get_travelers
                )
            ],

            DATE: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    get_date
                )
            ]

        },

        fallbacks=[
            CommandHandler("cancel", cancel)
        ]

    )

    application.add_handler(
        CommandHandler("start", start)
    )

    application.add_handler(
        booking_conversation
    )

    application.add_handler(
        CallbackQueryHandler(
            owner_decision,
            pattern=r"^(approve|reject):"
        )
    )

    print("Travel Telegram bot is running...")

    application.run_polling()


# ==========================================
# RUN BOT
# ==========================================

if __name__ == "__main__":

    main()
