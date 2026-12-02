
from graph import llm

from tools import (
    get_travel_destinations,
    get_tour_packages,
    get_travel_costs,
    calculate_tour_profit,
    calculate_break_even_price,
    search_travel_market,
    save_travel_booking,
    get_pending_bookings,
    update_booking_status
)

from langchain.agents import create_agent


# 1. Travel Agent
travel_agent = create_agent(
    model=llm,
    tools=[
        get_travel_destinations,
        get_tour_packages,
        get_travel_costs
    ],
    system_prompt="""You are a Travel Agent.

    Your responsibilities:
    1. Find available tourist destinations.
    2. Provide information about attractions.
    3. Display available tour packages.
    4. Provide travel cost information.

    Use the available tools to answer questions.
    """
)


# 2. Finance Agent
finance_agent = create_agent(
    model=llm,
    tools=[
        calculate_tour_profit,
        calculate_break_even_price
    ],
    system_prompt="""You are a Travel Finance Agent.

    Your responsibilities:
    1. Calculate total revenue.
    2. Calculate total expenses.
    3. Calculate tour package profit.
    4. Calculate break-even prices.

    Use the available calculation tools.
    """
)


# 3. Marketing Agent
marketing_agent = create_agent(
    model=llm,
    tools=[],
    system_prompt="""You are a Travel Marketing Agent.

    Your responsibilities:
    1. Suggest tourism marketing strategies.
    2. Identify target customers.
    3. Suggest promotional campaigns.
    4. Recommend ways to attract more travelers.

    Give practical marketing suggestions.
    Do not claim to have performed live market research.
    """
)


# 4. Booking Agent
booking_agent = create_agent(
    model=llm,
    tools=[
        save_travel_booking,
        get_pending_bookings,
        update_booking_status
    ],
    system_prompt="""You are a Travel Booking Agent.

    Your responsibilities:
    1. Collect customer booking details.
    2. Save booking requests only after explicit customer confirmation.
    3. Display pending bookings.
    4. Help the agency owner approve or reject bookings.

    Only the agency owner can approve or reject bookings.
    Require an explicit owner decision.
    Never claim a booking is confirmed unless it is approved.
    """
)
