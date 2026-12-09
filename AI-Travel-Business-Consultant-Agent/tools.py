
# =====================================
# AI TRAVEL BUSINESS CONSULTANT AGENT
# TOOLS.PY
# =====================================

import csv
from pathlib import Path
from langchain_core.tools import tool


# =====================================
# DATA DIRECTORY AND BOOKING FILE
# =====================================

DATA_DIR = Path(__file__).resolve().parent / "data"

BOOKINGS_FILE = DATA_DIR / "travel_bookings.csv"

BOOKING_COLUMNS = [
    "booking_id",
    "customer_name",
    "customer_email",
    "package_id",
    "package_name",
    "travelers",
    "travel_date",
    "estimated_total_amount",
    "status",
    "confirmation_email_sent"
]


# =====================================
# READ CSV DATA
# =====================================

def read_travel_data(filename):

    file_path = DATA_DIR / filename

    if not file_path.exists():
        return None

    with open(
        file_path,
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        return list(csv.DictReader(file))


# =====================================
# CHECK KEYWORD
# =====================================

def matches_keyword(row, keyword):

    return keyword.lower() in repr(row).lower()


# =====================================
# READ BOOKING RECORDS
# =====================================

def read_booking_records():

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    if not BOOKINGS_FILE.exists():

        with open(
            BOOKINGS_FILE,
            "w",
            encoding="utf-8",
            newline=""
        ) as file:

            writer = csv.DictWriter(
                file,
                fieldnames=BOOKING_COLUMNS
            )

            writer.writeheader()

        return BOOKING_COLUMNS.copy(), []

    with open(
        BOOKINGS_FILE,
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        reader = csv.DictReader(file)

        original_headers = reader.fieldnames or []

        fieldnames = [
            str(name).strip().replace("\ufeff", "")
            for name in original_headers
            if name is not None
        ]

        if "booking_id" not in fieldnames:

            raise ValueError(
                "Incorrect booking CSV file or column headings. "
                f"File being read: {BOOKINGS_FILE}"
            )

        bookings = []

        for row in reader:

            row.pop(None, None)

            clean_row = {}

            for key, value in row.items():

                if key is not None:

                    clean_key = (
                        str(key).strip().replace("\ufeff", "")
                    )

                    clean_row[clean_key] = value

            booking = {
                column: clean_row.get(column, "")
                for column in BOOKING_COLUMNS
            }

            for key, value in clean_row.items():

                if key not in booking:
                    booking[key] = value

            if not booking["status"].strip():
                booking["status"] = "Pending Approval"

            if not booking["confirmation_email_sent"].strip():
                booking["confirmation_email_sent"] = "No"

            bookings.append(booking)

    for column in BOOKING_COLUMNS:

        if column not in fieldnames:
            fieldnames.append(column)

    with open(
        BOOKINGS_FILE,
        "w",
        encoding="utf-8",
        newline=""
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames,
            extrasaction="ignore"
        )

        writer.writeheader()
        writer.writerows(bookings)

    return fieldnames, bookings


# =====================================
# GET A BOOKING BY ID
# =====================================

def get_booking_by_id(booking_id):

    fieldnames, bookings = read_booking_records()

    return next(
        (
            booking for booking in bookings
            if booking.get("booking_id", "").strip().lower()
            == booking_id.strip().lower()
        ),
        None
    )


# =====================================
# SAVE BOOKING RECORDS
# =====================================

def write_booking_records(fieldnames, bookings):

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    with open(
        BOOKINGS_FILE,
        "w",
        encoding="utf-8",
        newline=""
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames,
            extrasaction="ignore"
        )

        writer.writeheader()
        writer.writerows(bookings)


# =====================================
# 1. GET TRAVEL DESTINATIONS
# =====================================

@tool
def get_travel_destinations(keyword: str = "") -> str:
    """Find tourist destinations and attractions."""

    rows = read_travel_data("travel_destinations.csv")

    if rows is None:
        return "Destination dataset not found."

    results = [
        row for row in rows
        if matches_keyword(row, keyword)
    ] if keyword else rows

    if not results:
        return "No matching destinations found."

    return "\n".join(str(row) for row in results)


# =====================================
# 2. GET TOUR PACKAGES
# =====================================

@tool
def get_tour_packages(keyword: str = "") -> str:
    """Display available tour packages and prices."""

    rows = read_travel_data("tour_packages.csv")

    if rows is None:
        return "Tour package dataset not found."

    results = [
        row for row in rows
        if matches_keyword(row, keyword)
    ] if keyword else rows

    if not results:
        return "No matching tour packages found."

    return "\n".join(str(row) for row in results)


# =====================================
# 3. GET TRAVEL COSTS
# =====================================

@tool
def get_travel_costs(keyword: str = "") -> str:
    """Provide estimated transport, hotel, food and other expenses."""

    rows = read_travel_data("travel_costs.csv")

    if rows is None:
        return "Travel cost dataset not found."

    results = [
        row for row in rows
        if matches_keyword(row, keyword)
    ] if keyword else rows

    if not results:
        return "No matching travel costs found."

    return "\n".join(str(row) for row in results)


# =====================================
# 4. CUSTOM TRIP COST CALCULATOR
# =====================================

@tool
def calculate_custom_trip_cost(
    travelers: int,
    days: int,
    nights: int,
    transport_type: str,
    accommodation_type: str,
    meal_plan: str
) -> str:
    """
    Calculate a custom trip estimate using available CSV rates.

    Missing transport, accommodation or meal rates are
    reported instead of being invented.
    """

    if travelers <= 0 or days <= 0 or nights < 0:
        return "Error: Enter valid travelers, days and nights."

    if nights > days:
        return "Error: Nights cannot be greater than days."

    preferences = {
        "transport": transport_type.strip().lower(),
        "hotel": accommodation_type.strip().lower(),
        "meal": meal_plan.strip().lower()
    }

    if not all(preferences.values()):
        return "Error: All travel preferences are required."

    rows = read_travel_data("travel_costs.csv")

    if rows is None:
        return "Error: Travel cost dataset not found."

    def find_rate(cost_type, requested_words):

        for row in rows:

            row_type = row.get("cost_type", "").strip().lower()
            description = row.get("description", "").strip().lower()

            if row_type != cost_type:
                continue

            if all(word in description for word in requested_words):

                try:
                    rate = float(row.get("estimated_cost", ""))

                    if rate >= 0:
                        return rate, description

                except (ValueError, TypeError):
                    continue

        return None, None

    breakdown = []
    missing = []
    total = 0.0

    # Transport
    transport_words = [
        word for word in preferences["transport"].split()
        if word not in ["travel", "transport"]
    ]

    transport_rate, transport_description = find_rate(
        "transport",
        transport_words
    )

    if transport_rate is not None:

        transport_total = transport_rate * days
        total += transport_total

        breakdown.append(
            f"Transport ({transport_description}): "
            f"Rs. {transport_total:,.2f}"
        )

    else:

        missing.append(
            f"Transport rate for {transport_type}"
        )

    # Accommodation
    hotel_words = [
        word for word in preferences["hotel"].split()
        if word not in ["hotel", "accommodation"]
    ]

    hotel_rate, hotel_description = find_rate(
        "hotel",
        hotel_words
    )

    if hotel_rate is not None:

        hotel_total = hotel_rate * nights
        total += hotel_total

        breakdown.append(
            f"Accommodation ({hotel_description}): "
            f"Rs. {hotel_total:,.2f}"
        )

    else:

        missing.append(
            f"Accommodation rate for {accommodation_type}"
        )

    # Meals
    meal_words = [
        word for word in preferences["meal"].split()
        if word not in ["meal", "meals", "plan"]
    ]

    meal_rate, meal_description = find_rate(
        "food",
        meal_words
    )

    if meal_rate is not None:

        meal_total = meal_rate * travelers * days
        total += meal_total

        breakdown.append(
            f"Food ({meal_description}): "
            f"Rs. {meal_total:,.2f}"
        )

    else:

        missing.append(
            f"Meal rate for {meal_plan}"
        )

    # Final report
    report = "CUSTOM TRIP COST ESTIMATE\n\n"

    report += f"Travelers: {travelers}\n"
    report += f"Trip Duration: {days} days / {nights} nights\n"
    report += f"Transport: {transport_type}\n"
    report += f"Accommodation: {accommodation_type}\n"
    report += f"Meal Plan: {meal_plan}\n\n"

    report += "AVAILABLE COST DETAILS:\n"

    if breakdown:

        report += "\n".join(breakdown)
        report += f"\nAvailable subtotal: Rs. {total:,.2f}\n"

    else:

        report += "No matching cost rates found.\n"

    if missing:

        report += "\nMISSING COST INFORMATION:\n"

        for item in missing:
            report += f"- {item}\n"

        report += (
            "\nA reliable final trip total cannot be calculated "
            "until all required rates are available."
        )

    else:

        report += (
            f"\nEstimated Total Cost: Rs. {total:,.2f}"
            f"\nEstimated Cost Per Person: "
            f"Rs. {total / travelers:,.2f}"
        )

    report += (
        "\n\nNote: This estimate uses only matching rates "
        "from the travel_costs.csv dataset."
    )

    return report


# =====================================
# 5. CALCULATE TOUR PACKAGE PROFIT
# =====================================

@tool
def calculate_tour_profit(
    travelers: int,
    selling_price_per_person: float,
    transport_cost: float,
    hotel_cost: float,
    food_cost: float,
    activities_cost: float,
    guide_cost: float,
    other_cost: float = 0
) -> str:
    """Calculate revenue, total cost, profit and profit margin."""

    if travelers <= 0:
        return "Error: Number of travelers must be greater than zero."

    costs = [
        selling_price_per_person,
        transport_cost,
        hotel_cost,
        food_cost,
        activities_cost,
        guide_cost,
        other_cost
    ]

    if any(cost < 0 for cost in costs):
        return "Error: Costs and selling price cannot be negative."

    total_cost = (
        transport_cost
        + hotel_cost
        + food_cost
        + activities_cost
        + guide_cost
        + other_cost
    )

    revenue = travelers * selling_price_per_person

    profit = revenue - total_cost

    cost_per_person = total_cost / travelers

    profit_margin = (
        profit / revenue * 100
    ) if revenue else 0

    status = (
        "Profitable" if profit > 0
        else "Loss" if profit < 0
        else "Break-even"
    )

    return f"""
TOUR PACKAGE FINANCIAL REPORT

Number of Travelers: {travelers}
Total Package Cost: Rs. {total_cost:,.2f}
Cost Per Person: Rs. {cost_per_person:,.2f}
Selling Price Per Person: Rs. {selling_price_per_person:,.2f}
Total Revenue: Rs. {revenue:,.2f}
Total Profit: Rs. {profit:,.2f}
Profit Margin: {profit_margin:.2f}%
Status: {status}
"""


# =====================================
# 6. CALCULATE BREAK-EVEN PRICE
# =====================================

@tool
def calculate_break_even_price(
    travelers: int,
    total_package_cost: float
) -> str:
    """Calculate minimum selling price per person."""

    if travelers <= 0 or total_package_cost < 0:
        return "Error: Enter valid traveler count and package cost."

    price = total_package_cost / travelers

    return (
        f"Break-even selling price per person: "
        f"Rs. {price:,.2f}"
    )


# =====================================
# 7. SEARCH TRAVEL MARKET
# =====================================

@tool
def search_travel_market(
    query: str,
    max_results: int = 5
) -> str:
    """Search online for tourism trends and competitors."""

    from ddgs import DDGS

    if max_results < 1 or max_results > 10:
        return "Please choose between 1 and 10 search results."

    try:

        results = DDGS().text(
            query,
            max_results=max_results
        )

        if not results:
            return "No relevant search results found."

        report = "TRAVEL MARKET RESEARCH RESULTS\n\n"

        for i, result in enumerate(results, start=1):

            report += f"Result {i}\n"

            report += (
                f"Title: {result.get('title', 'Not available')}\n"
            )

            report += (
                f"Information: {result.get('body', 'Not available')}\n"
            )

            report += (
                f"Source: {result.get('href', 'Not available')}\n\n"
            )

        return report

    except Exception as e:

        return f"Search unavailable: {str(e)}"


# =====================================
# 8. SAVE CUSTOMER TRAVEL BOOKING
# =====================================

@tool
def save_travel_booking(
    customer_name: str,
    customer_email: str,
    package_id: str,
    travelers: int,
    travel_date: str
) -> str:
    """Save a customer booking request after customer confirmation."""

    if not customer_name.strip():
        return "Error: Customer name is required."

    if (
        not customer_email.strip()
        or "@" not in customer_email
        or "." not in customer_email.split("@")[-1]
    ):
        return "Error: Please enter a valid customer email."

    if travelers <= 0:
        return "Error: Number of travelers must be greater than zero."

    if not travel_date.strip():
        return "Error: Travel date is required."

    packages = read_travel_data("tour_packages.csv")

    if packages is None:
        return "Error: Tour package dataset not found."

    package = next(
        (
            p for p in packages
            if p.get("package_id", "").strip().lower()
            == package_id.strip().lower()
        ),
        None
    )

    if package is None:
        return "Error: Invalid package ID."

    try:

        total_amount = (
            float(package["estimated_cost_per_person"]) * travelers
        )

    except (ValueError, KeyError):

        return "Error: Invalid package cost in the dataset."

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    fieldnames, existing_bookings = read_booking_records()

    booking_numbers = []

    for booking in existing_bookings:

        booking_id = booking.get("booking_id", "")

        if booking_id.startswith("B"):

            try:
                booking_numbers.append(int(booking_id[1:]))

            except ValueError:
                pass

    booking_number = max(booking_numbers, default=0) + 1

    booking_id = f"B{booking_number:03d}"

    new_booking = {
        "booking_id": booking_id,
        "customer_name": customer_name.strip(),
        "customer_email": customer_email.strip(),
        "package_id": package["package_id"],
        "package_name": package["package_name"],
        "travelers": travelers,
        "travel_date": travel_date.strip(),
        "estimated_total_amount": f"{total_amount:.2f}",
        "status": "Pending Approval",
        "confirmation_email_sent": "No"
    }

    existing_bookings.append(new_booking)

    write_booking_records(fieldnames, existing_bookings)

    return f"""
Booking request saved successfully!

Booking ID: {booking_id}
Customer: {customer_name}
Email: {customer_email}
Package: {package["package_name"]}
Travelers: {travelers}
Travel Date: {travel_date}
Estimated Total Amount: Rs. {total_amount:,.2f}

Status: Pending Approval

Waiting for travel agency owner approval.
"""


# =====================================
# 9. VIEW PENDING TRAVEL BOOKINGS
# =====================================

@tool
def get_pending_bookings() -> str:
    """Display booking requests waiting for owner approval."""

    fieldnames, bookings = read_booking_records()

    if not bookings:
        return "No booking records found."

    pending = [
        booking for booking in bookings
        if booking.get("status", "").strip().lower()
        in ["booking request", "pending approval"]
    ]

    if not pending:
        return "No pending bookings found."

    return "\n".join(
        str(booking) for booking in pending
    )


# =====================================
# 10. APPROVE OR REJECT BOOKING
# =====================================

@tool
def update_booking_status(
    booking_id: str,
    decision: str
) -> str:
    """Approve or reject a customer booking request."""

    decision = decision.strip().lower()

    if decision not in ["approved", "rejected"]:
        return "Error: Decision must be Approved or Rejected."

    fieldnames, bookings = read_booking_records()

    if not bookings:
        return "No booking records found."

    booking = next(
        (
            b for b in bookings
            if b.get("booking_id", "").strip().lower()
            == booking_id.strip().lower()
        ),
        None
    )

    if booking is None:
        return "Booking ID not found."

    if booking.get("status", "").strip().lower() not in [
        "booking request",
        "pending approval"
    ]:
        return (
            "This booking has already been processed. "
            f"Status: {booking.get('status', 'Unknown')}"
        )

    booking["status"] = decision.capitalize()

    write_booking_records(fieldnames, bookings)

    return (
        f"Booking {booking_id} successfully "
        f"{decision.capitalize()}."
    )


# =====================================
# 11. REGISTER ALL TOOLS
# =====================================

travel_tools = [
    get_travel_destinations,
    get_tour_packages,
    get_travel_costs,
    calculate_custom_trip_cost,
    calculate_tour_profit,
    calculate_break_even_price,
    search_travel_market,
    save_travel_booking,
    get_pending_bookings,
    update_booking_status
]
