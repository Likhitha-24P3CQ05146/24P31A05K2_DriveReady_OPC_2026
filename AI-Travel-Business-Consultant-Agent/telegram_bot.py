
# ==========================================
# AI TRAVEL BUSINESS CONSULTANT AGENT
# TELEGRAM BOOKING BOT
# ==========================================

import os
import re
import asyncio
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

from team import get_supervisor_response
from tools import (
    save_travel_booking,
    update_booking_status,
    read_booking_records,
    read_travel_data
)

from integrations import process_approved_booking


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
        "You can ask me any question about destinations, tour packages, "
        "trip cost estimates, or travel business advice.\n\n"
        "Commands:\n"
        "/packages - View available tour packages\n"
        "/destinations - View available destinations\n"
        "/book - Start a guided travel booking request\n"
        "/cancel - Cancel the current booking\n"
        "/help - Show help"
    )


async def help_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    help_text = (
        "AI Travel Business Consultant Bot\n\n"
        "Customer commands:\n"
        "/packages - List tour packages and prices\n"
        "/destinations - List tourist destinations\n"
        "/book - Submit a new booking request\n"
        "/cancel - Cancel booking steps\n\n"
        "Or simply send a message to chat with the AI consultant!"
    )

    if update.effective_user and update.effective_user.id == OWNER_CHAT_ID:
        help_text += "\n\nOwner command:\n/pending - Review pending booking requests"

    await update.message.reply_text(help_text)


async def list_packages(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    packages = read_travel_data("tour_packages.csv")
    if not packages:
        await update.message.reply_text("No tour packages are currently available.")
        return

    lines = ["AVAILABLE TOUR PACKAGES\n"]
    for pkg in packages:
        lines.append(
            f"{pkg.get('package_id')} - {pkg.get('package_name')} | "
            f"{pkg.get('starting_city')} to {pkg.get('destination')} | "
            f"{pkg.get('duration_days')} days | Rs. {pkg.get('estimated_cost_per_person')}/person"
        )

    await update.message.reply_text("\n".join(lines))


async def list_destinations(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    destinations = read_travel_data("travel_destinations.csv")
    if not destinations:
        await update.message.reply_text("No destinations are currently available.")
        return

    lines = ["AVAILABLE DESTINATIONS\n"]
    for dest in destinations:
        lines.append(
            f"- {dest.get('destination')} ({dest.get('state')}): "
            f"{dest.get('attractions')} [Best: {dest.get('best_season')}]"
        )

    await update.message.reply_text("\n".join(lines))


async def list_pending_owner(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    if not update.effective_user or update.effective_user.id != OWNER_CHAT_ID:
        await update.message.reply_text("Only the agency owner can view pending bookings.")
        return

    _, bookings = read_booking_records()
    pending = [
        b for b in bookings
        if b.get("status", "").strip().lower() in ["booking request", "pending approval"]
    ]

    if not pending:
        await update.message.reply_text("No pending booking requests found.")
        return

    for booking in pending:
        booking_id = booking.get("booking_id", "")
        keyboard = [
            [
                InlineKeyboardButton("Approve", callback_data=f"approve:{booking_id}"),
                InlineKeyboardButton("Reject", callback_data=f"reject:{booking_id}")
            ]
        ]
        await update.message.reply_text(
            f"PENDING BOOKING: {booking_id}\n"
            f"Customer: {booking.get('customer_name')}\n"
            f"Email: {booking.get('customer_email')}\n"
            f"Package: {booking.get('package_id')} - {booking.get('package_name')}\n"
            f"Travelers: {booking.get('travelers')}\n"
            f"Travel Date: {booking.get('travel_date')}\n"
            f"Estimated Amount: Rs. {booking.get('estimated_total_amount')}",
            reply_markup=InlineKeyboardMarkup(keyboard)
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

    packages = read_travel_data("tour_packages.csv") or []
    package_lines = "\n".join(
        f"- {p.get('package_id')}: {p.get('package_name')} "
        f"({p.get('duration_days')} days, Rs. {p.get('estimated_cost_per_person')}/person)"
        for p in packages
    )

    prompt_text = "Enter your travel package ID (Example: P001).\n"
    if package_lines:
        prompt_text += f"\nAvailable packages:\n{package_lines}\n"
    prompt_text += "\nUse /cancel to stop booking."

    await update.message.reply_text(prompt_text)

    return PACKAGE


# ==========================================
# GET PACKAGE ID
# ==========================================

async def get_package(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    package_id = update.message.text.strip().upper()
    packages = read_travel_data("tour_packages.csv") or []
    matched = next(
        (
            p for p in packages
            if p.get("package_id", "").strip().upper() == package_id
        ),
        None
    )

    if matched is None:
        await update.message.reply_text(
            f"Package ID '{package_id}' was not found. "
            "Please enter a valid Package ID (e.g., P001) or use /cancel."
        )
        return PACKAGE

    context.user_data["package_id"] = matched["package_id"]

    await update.message.reply_text(
        f"Selected: {matched['package_name']} (Rs. {matched['estimated_cost_per_person']}/person)\n\n"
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

    # Only the configured owner can make decisions
    if query.from_user.id != OWNER_CHAT_ID:

        await query.answer(
            "You are not authorized to make this decision.",
            show_alert=True
        )

        return

    await query.answer()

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

    result_text = str(result)
    if (
        result_text.startswith("This booking has already been processed")
        or result_text.startswith("Booking ID not found")
        or result_text.startswith("Error:")
    ):
        await query.edit_message_text(result_text)
        return

    # Read the latest booking record
    _, bookings = read_booking_records()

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

        await query.edit_message_text(result_text)

        return

    # ======================================
    # APPROVED BOOKING: GOOGLE SHEETS & GMAIL
    # ======================================

    integration_summary = process_approved_booking(booking_id)

    # ======================================
    # OWNER FINAL MESSAGE
    # ======================================

    await query.edit_message_text(
        f"Booking {booking_id} approved successfully.\n\n"
        f"{integration_summary['sheet_message']}\n"
        f"{integration_summary['email_message']}"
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
# AI ASSISTANT CHAT HANDLER
# ==========================================

async def handle_chat(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    if not update.message or not update.message.text:
        return

    user_input = update.message.text.strip()
    if not user_input:
        return

    role = (
        "Owner"
        if update.effective_user and update.effective_user.id == OWNER_CHAT_ID
        else "Customer"
    )

    history = context.user_data.setdefault("chat_history", [])
    history.append({"role": "user", "content": user_input})

    conversation_context = "\n\n".join(
        f"{role if item['role'] == 'user' else 'Assistant'}: {item['content']}"
        for item in history[-20:]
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

    await update.message.chat.send_action("typing")

    try:
        response = await asyncio.to_thread(
            get_supervisor_response,
            prompt_with_context
        )
        if not isinstance(response, str):
            response = str(response)
    except Exception:
        logger.exception("Error generating Telegram AI response")
        response = "Sorry, something went wrong while processing your request."

    history.append({"role": "assistant", "content": response})
    context.user_data["chat_history"] = history[-20:]

    # Telegram limits a single message to 4096 characters.
    for i in range(0, len(response), 4000):
        await update.message.reply_text(response[i:i + 4000])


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
        CommandHandler("help", help_command)
    )

    application.add_handler(
        CommandHandler("packages", list_packages)
    )

    application.add_handler(
        CommandHandler("destinations", list_destinations)
    )

    application.add_handler(
        CommandHandler("pending", list_pending_owner)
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

    application.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            handle_chat
        )
    )

    print("Travel Telegram bot is running...")

    application.run_polling()


# ==========================================
# RUN BOT
# ==========================================

if __name__ == "__main__":

    main()
