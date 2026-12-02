
import csv
from pathlib import Path
from langchain_core.tools import tool

# Location of travel data files
DATA_DIR = Path(__file__).parent / "data"


# Read CSV dataset
def read_travel_data(filename):
    file_path = DATA_DIR / filename

    if not file_path.exists():
        return None

    with open(file_path, "r", encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


# 1. Get travel destinations
@tool
def get_travel_destinations(keyword: str = "") -> str:
    """Find tourist destinations and attractions from the travel dataset."""

    rows = read_travel_data("travel_destinations.csv")

    if rows is None:
        return "Destination dataset not found."

    results = [
        row for row in rows
        if keyword.lower() in " ".join(row.values()).lower()
    ] if keyword else rows

    if not results:
        return "No matching destinations found."

    return "\n".join(str(row) for row in results)


# 2. Get tour packages
@tool
def get_tour_packages(keyword: str = "") -> str:
    """Find available sample tour packages and estimated prices."""

    rows = read_travel_data("tour_packages.csv")

    if rows is None:
        return "Tour package dataset not found."

    results = [
        row for row in rows
        if keyword.lower() in " ".join(row.values()).lower()
    ] if keyword else rows

    if not results:
        return "No matching tour packages found."

    return "\n".join(str(row) for row in results)


# 3. Get travel costs
@tool
def get_travel_costs(keyword: str = "") -> str:
    """Find estimated transport, hotel, food and other travel costs."""

    rows = read_travel_data("travel_costs.csv")

    if rows is None:
        return "Travel cost dataset not found."

    results = [
        row for row in rows
        if keyword.lower() in " ".join(row.values()).lower()
    ] if keyword else rows

    if not results:
        return "No matching travel costs found."

    return "\n".join(str(row) for row in results)


# 4. Calculate tour package profit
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
    """Calculate total cost, revenue, profit and profit margin."""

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
        transport_cost + hotel_cost + food_cost
        + activities_cost + guide_cost + other_cost
    )

    revenue = travelers * selling_price_per_person
    profit = revenue - total_cost
    cost_per_person = total_cost / travelers
    profit_margin = (profit / revenue * 100) if revenue else 0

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


# 5. Calculate break-even price
@tool
def calculate_break_even_price(
    travelers: int,
    total_package_cost: float
) -> str:
    """Calculate minimum selling price per person to cover total cost."""

    if travelers <= 0 or total_package_cost < 0:
        return "Error: Enter valid traveler count and package cost."

    price = total_package_cost / travelers

    return f"Break-even selling price per person: Rs. {price:,.2f}"


# 6. Search travel market information online
@tool
def search_travel_market(query: str, max_results: int = 5) -> str:
    """Search online for travel destinations, tourism trends and competitors."""

    from ddgs import DDGS

    if max_results < 1 or max_results > 10:
        return "Please choose between 1 and 10 search results."

    try:
        results = DDGS().text(query, max_results=max_results)

        if not results:
            return "No relevant search results found. Try a more specific query."

        report = "TRAVEL MARKET RESEARCH RESULTS\n\n"

        for i, result in enumerate(results, start=1):
            report += f"Result {i}\n"
            report += f"Title: {result.get('title', 'Not available')}\n"
            report += f"Information: {result.get('body', 'Not available')}\n"
            report += f"Source: {result.get('href', 'Not available')}\n\n"

        return report

    except Exception as e:
        return f"Search unavailable: {str(e)}"


# 7. Save customer travel booking
@tool
def save_travel_booking(
    customer_name: str,
    package_id: str,
    travelers: int,
    travel_date: str
) -> str:
    """Save a customer booking request after customer confirmation."""

    if not customer_name.strip():
        return "Error: Customer name is required."

    if travelers <= 0:
        return "Error: Number of travelers must be greater than zero."

    if not travel_date.strip():
        return "Error: Travel date is required."

    packages = read_travel_data("tour_packages.csv")

    if packages is None:
        return "Error: Tour package dataset not found."

    package = next(
        (p for p in packages if p["package_id"].lower() == package_id.lower()),
        None
    )

    if package is None:
        return "Error: Invalid package ID."

    total_amount = float(package["estimated_cost_per_person"]) * travelers

    booking_file = DATA_DIR / "travel_bookings.csv"

    file_exists = booking_file.exists() and booking_file.stat().st_size > 0

    if file_exists:
        with open(booking_file, "r", encoding="utf-8-sig", newline="") as file:
            existing = list(csv.DictReader(file))
            booking_number = len(existing) + 1
    else:
        booking_number = 1

    booking_id = f"B{booking_number:03d}"

    with open(booking_file, "a", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)

        if not file_exists:
            writer.writerow([
                "booking_id",
                "customer_name",
                "package_id",
                "package_name",
                "travelers",
                "travel_date",
                "estimated_total_amount",
                "status"
            ])

        writer.writerow([
            booking_id,
            customer_name,
            package_id,
            package["package_name"],
            travelers,
            travel_date,
            f"{total_amount:.2f}",
            "Pending Approval"
        ])

    return f"""
Booking request saved successfully!

Booking ID: {booking_id}
Customer: {customer_name}
Package: {package["package_name"]}
Travelers: {travelers}
Travel Date: {travel_date}
Estimated Total Amount: Rs. {total_amount:,.2f}

Status: Pending Approval
Waiting for travel agency owner approval.
"""


# 8. View pending travel bookings
@tool
def get_pending_bookings() -> str:
    """Allow the travel agency owner to view pending booking requests."""

    booking_file = DATA_DIR / "travel_bookings.csv"

    if not booking_file.exists():
        return "No booking records found."

    with open(booking_file, "r", encoding="utf-8-sig", newline="") as file:
        bookings = list(csv.DictReader(file))

    pending = [
        booking for booking in bookings
        if booking["status"] in ["Booking Request", "Pending Approval"]
    ]

    if not pending:
        return "No pending bookings found."

    return "\n".join(str(booking) for booking in pending)


# 9. Approve or reject a booking
@tool
def update_booking_status(booking_id: str, decision: str) -> str:
    """Update a booking after the travel agency owner makes a decision."""

    if decision.lower() not in ["approved", "rejected"]:
        return "Error: Decision must be Approved or Rejected."

    booking_file = DATA_DIR / "travel_bookings.csv"

    if not booking_file.exists():
        return "No booking records found."

    with open(booking_file, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        fieldnames = reader.fieldnames
        bookings = list(reader)

    if not fieldnames:
        return "Invalid booking file."

    booking = next(
        (b for b in bookings if b["booking_id"].lower() == booking_id.lower()),
        None
    )

    if booking is None:
        return "Booking ID not found."

    if booking["status"] not in ["Booking Request", "Pending Approval"]:
        return f"This booking has already been processed. Status: {booking['status']}"

    booking["status"] = decision.capitalize()

    with open(booking_file, "w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(bookings)

    return f"Booking {booking_id} successfully {decision.capitalize()}."


# Register all tools
travel_tools = [
    get_travel_destinations,
    get_tour_packages,
    get_travel_costs,
    calculate_tour_profit,
    calculate_break_even_price,
    search_travel_market,
    save_travel_booking,
    get_pending_bookings,
    update_booking_status
]
