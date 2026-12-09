
# =====================================
# AI TRAVEL BUSINESS CONSULTANT AGENT
# TEAM.PY
# =====================================

from agents import (
    travel_agent,
    finance_agent,
    marketing_agent,
    booking_agent,
    customer_booking_agent
)

from langgraph.graph import StateGraph, START, END
from typing import TypedDict


# =====================================
# SHARED STATE
# =====================================

class TravelState(TypedDict):
    user_input: str
    selected_agent: str
    response: str


# =====================================
# EXTRACT LATEST MESSAGE
# =====================================

def get_latest_message(user_input):

    marker = "LATEST MESSAGE FROM "

    if marker in user_input:
        return user_input.rsplit(marker, 1)[-1].strip()

    return user_input.strip()


def get_last_assistant_message(user_input):
    """Return the most recent assistant message from formatted conversation context."""

    before_latest = user_input.rsplit("LATEST MESSAGE FROM ", 1)[0]
    marker = "Assistant:"

    if marker not in before_latest:
        return ""

    return before_latest.rsplit(marker, 1)[-1].strip()


# =====================================
# CHECK PREVIOUS BOOKING CONTEXT
# =====================================

def has_booking_context(user_input):

    last_assistant = get_last_assistant_message(user_input).lower()

    if not last_assistant:
        return False

    # Do not stay stuck in booking mode if the booking was already saved.
    if "booking request saved" in last_assistant or "booking id:" in last_assistant and "pending approval" in last_assistant:
        return False

    booking_prompt_words = [
        "booking",
        "book a tour",
        "book a trip",
        "reservation",
        "reserve",
        "package id",
        "travel date",
        "customer name",
        "customer email",
        "number of travelers",
        "booking summary",
        "please confirm",
        "explicit confirmation",
        "confirm your booking"
    ]

    return any(word in last_assistant for word in booking_prompt_words)


# =====================================
# SUPERVISOR
# =====================================

def supervisor(state: TravelState):

    latest_message = get_latest_message(
        state["user_input"]
    ).lower()

    booking_context = has_booking_context(state["user_input"])

    # 1. Marketing Agent
    if any(word in latest_message for word in [
        "marketing",
        "competitor",
        "promotion",
        "promotional",
        "trends",
        "attract customers",
        "campaign",
        "business improvements"
    ]):
        agent = "marketing"

    # 2. Finance Agent
    elif any(word in latest_message for word in [
        "profit",
        "revenue",
        "break-even",
        "break even",
        "finance",
        "expense",
        "expenses",
        "financial report"
    ]):
        agent = "finance"

    # 3. Explicit Booking Agent
    elif any(word in latest_message for word in [
        "book",
        "booking",
        "reserve",
        "reservation",
        "approve",
        "approved",
        "reject",
        "rejected",
        "pending"
    ]):
        agent = "booking"

    # 4. Explicit Travel Research / Cost / Package Lookup
    elif any(word in latest_message for word in [
        "destination",
        "destinations",
        "attraction",
        "attractions",
        "itinerary",
        "custom trip",
        "trip cost",
        "travel cost",
        "places",
        "tourist",
        "best season",
        "packages"
    ]):
        agent = "travel"

    # 5. Active multi-turn booking follow-up (details or confirmation)
    elif booking_context:
        agent = "booking"

    # 6. Default Travel Agent
    else:
        agent = "travel"

    print("Selected Agent:", agent)

    return {
        "selected_agent": agent
    }


# =====================================
# GET AGENT RESPONSE
# =====================================

def get_agent_response(agent, user_input):

    result = agent.invoke({
        "messages": [
            {
                "role": "user",
                "content": user_input
            }
        ]
    })

    messages = result.get("messages", [])

    if not messages:
        return "The agent did not return a response."

    return messages[-1].content


# =====================================
# AGENT EXECUTION FUNCTIONS
# =====================================

def run_travel(state):

    response = get_agent_response(
        travel_agent,
        state["user_input"]
    )

    return {"response": response}


def run_finance(state):

    response = get_agent_response(
        finance_agent,
        state["user_input"]
    )

    return {"response": response}


def run_marketing(state):

    response = get_agent_response(
        marketing_agent,
        state["user_input"]
    )

    return {"response": response}


def run_booking(state):

    user_input = state["user_input"]
    active_booking_agent = (
        customer_booking_agent
        if "LATEST MESSAGE FROM CUSTOMER:" in user_input
        else booking_agent
    )

    response = get_agent_response(
        active_booking_agent,
        user_input
    )

    return {"response": response}


# =====================================
# CREATE SUPERVISOR WORKFLOW
# =====================================

workflow = StateGraph(TravelState)

workflow.add_node("supervisor", supervisor)

workflow.add_node("travel", run_travel)
workflow.add_node("finance", run_finance)
workflow.add_node("marketing", run_marketing)
workflow.add_node("booking", run_booking)

workflow.add_edge(START, "supervisor")

workflow.add_conditional_edges(
    "supervisor",
    lambda state: state["selected_agent"],
    {
        "travel": "travel",
        "finance": "finance",
        "marketing": "marketing",
        "booking": "booking"
    }
)

for agent in [
    "travel",
    "finance",
    "marketing",
    "booking"
]:
    workflow.add_edge(agent, END)


# =====================================
# COMPILE SUPERVISOR
# =====================================

travel_supervisor = workflow.compile()


# =====================================
# GET FINAL RESPONSE
# =====================================

def get_supervisor_response(user_input):

    result = travel_supervisor.invoke({

        "user_input": user_input,

        "selected_agent": "",

        "response": ""

    })

    return result["response"]
