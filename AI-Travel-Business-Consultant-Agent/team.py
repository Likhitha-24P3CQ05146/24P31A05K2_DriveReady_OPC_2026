# "team.py implements a Supervisor-based multi-agent workflow using LangGraph.
# It analyzes the user's question, selects the appropriate specialized agent, executes that agent, and returns its response."
from agents import (
    travel_agent,
    finance_agent,
    marketing_agent,
    booking_agent
)

from langgraph.graph import StateGraph, START, END
from typing import TypedDict


# Shared state
class TravelState(TypedDict):
    user_input: str
    selected_agent: str
    response: str


# Supervisor decides which agent should work
def supervisor(state: TravelState):

    question = state["user_input"].lower()

    if any(word in question for word in [
        "marketing", "competitor", "promotion",
        "trends", "tourism", "ideas", "attract"
    ]):
        agent = "marketing"

    elif any(word in question for word in [
        "profit", "revenue", "break-even", "finance",
        "expense", "expenses"
    ]):
        agent = "finance"

    elif any(word in question for word in [
        "book", "booking", "reserve",
        "approve", "reject", "pending"
    ]):
        agent = "booking"

    else:
        agent = "travel"

    print("Selected Agent:", agent)

    return {"selected_agent": agent}


# Agent execution functions
def run_travel(state):
    result = travel_agent.invoke({
        "messages": [
            {"role": "user", "content": state["user_input"]}
        ]
    })
    return {"response": result["messages"][-1].content}


def run_finance(state):
    result = finance_agent.invoke({
        "messages": [
            {"role": "user", "content": state["user_input"]}
        ]
    })
    return {"response": result["messages"][-1].content}


def run_marketing(state):
    result = marketing_agent.invoke({
        "messages": [
            {"role": "user", "content": state["user_input"]}
        ]
    })
    return {"response": result["messages"][-1].content}


def run_booking(state):
    result = booking_agent.invoke({
        "messages": [
            {"role": "user", "content": state["user_input"]}
        ]
    })
    return {"response": result["messages"][-1].content}


# Create supervisor workflow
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

for agent in ["travel", "finance", "marketing", "booking"]:
    workflow.add_edge(agent, END)


# Compile supervisor
travel_supervisor = workflow.compile()


# Get response
def get_supervisor_response(user_input):

    result = travel_supervisor.invoke({
        "user_input": user_input,
        "selected_agent": "",
        "response": ""
    })

    return result["response"]
