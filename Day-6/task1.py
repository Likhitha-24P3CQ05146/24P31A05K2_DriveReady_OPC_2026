
"""
Task 1 - Day 6: Bakery Workflow using LangGraph
"""

import os
from typing import Literal
from typing_extensions import TypedDict

from pydantic import BaseModel, Field
from langchain_groq import ChatGroq
from langchain.agents import create_agent
from langchain_core.tools import tool
from langgraph.graph import StateGraph, START, END


# --------------------------------------------------
# 1. Get Groq API Key
# --------------------------------------------------

def get_api_key():
    # First, check environment variable (VS Code)
    api_key = os.getenv("GROQ_API_KEY")

    if api_key:
        return api_key

    # If running in Google Colab, check Colab Secrets
    try:
        from google.colab import userdata
        api_key = userdata.get("GROQ_API_KEY")

        if api_key:
            return api_key

    except Exception:
        pass

    raise ValueError(
        "GROQ_API_KEY not found. "
        "Set it as an environment variable or add it to Colab Secrets."
    )


# --------------------------------------------------
# 2. Initialize Groq LLM
# --------------------------------------------------

llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0.3,
    api_key=get_api_key()
)

print("Groq LLM initialized successfully!")


# --------------------------------------------------
# 3. Define Bakery Tools
# --------------------------------------------------

@tool
def search_faq(question: str) -> str:
    """Search bakery policies and frequently asked questions."""

    return (
        "We offer custom cakes. "
        "Please contact the owner for delivery and allergy details."
    )


@tool
def get_price(cake_name: str) -> str:
    """Get the price of a cake."""

    prices = {
        "plum cake": 500,
        "chocolate cake": 400,
        "vanilla cake": 350
    }

    name = cake_name.lower()

    for cake, price in prices.items():
        if cake in name:
            return f"{cake_name} price: ₹{price}"

    return f"Price for {cake_name} is not available."


@tool
def is_open() -> str:
    """Check bakery opening hours."""

    return "Sweet Crumbs is open from 9 AM to 8 PM."


@tool
def log_order(
    name: str,
    item: str,
    quantity: int,
    pickup_date: str
) -> str:
    """Save a customer's cake order."""

    return (
        f"Order saved! Name: {name}, Item: {item}, "
        f"Quantity: {quantity}, Pickup date: {pickup_date}"
    )


print("All four bakery tools created successfully!")


# --------------------------------------------------
# 4. Define Workflow State and Intent
# --------------------------------------------------

class BakeryState(TypedDict):
    message: str
    intent: str
    reply: str


class Intent(BaseModel):
    intent: Literal["order", "faq", "other"] = Field(
        description=(
            "order = wants to buy or book cakes; "
            "faq = asks about prices, timings or policies; "
            "other = greetings or anything unrelated to the bakery"
        )
    )


classifier = llm.with_structured_output(Intent)

print("Bakery state and intent classifier created!")


# --------------------------------------------------
# 5. Create FAQ and Order Agents
# --------------------------------------------------

FAQ_PROMPT = """You answer questions for Sweet Crumbs Home Bakery.
Use get_price for prices, is_open for timings and search_faq for policies.
Never guess. If the answer isn't found, say "I'll check with the owner."
Under 50 words."""

ORDER_PROMPT = """You take cake orders for Sweet Crumbs Home Bakery.
Use get_price for totals. Before log_order, make sure you have name,
item, quantity and pickup date; ask for anything missing.
After saving, read the order back. Under 60 words."""

faq_agent = create_agent(
    model=llm,
    tools=[search_faq, get_price, is_open],
    system_prompt=FAQ_PROMPT
)

order_agent = create_agent(
    model=llm,
    tools=[get_price, log_order],
    system_prompt=ORDER_PROMPT
)

print("FAQ agent and Order agent created successfully!")


# --------------------------------------------------
# 6. Define Workflow Functions
# --------------------------------------------------

def classify(state: BakeryState) -> dict:
    result = classifier.invoke(state["message"])
    return {"intent": result.intent}


def ask_agent(agent, message: str) -> str:
    result = agent.invoke({
        "messages": [
            {"role": "user", "content": message}
        ]
    })

    return result["messages"][-1].content


def answer_faq(state: BakeryState) -> dict:
    return {
        "reply": ask_agent(faq_agent, state["message"])
    }


def take_order(state: BakeryState) -> dict:
    return {
        "reply": ask_agent(order_agent, state["message"])
    }


def other(state: BakeryState) -> dict:
    return {
        "reply": (
            "Hello from Sweet Crumbs! I can help with cakes, "
            "prices, orders and our policies."
        )
    }


def route(state: BakeryState) -> str:
    return state["intent"]


print("All workflow functions created successfully!")


# --------------------------------------------------
# 7. Build LangGraph Workflow
# --------------------------------------------------

builder = StateGraph(BakeryState)

builder.add_node("classify", classify)
builder.add_node("faq", answer_faq)
builder.add_node("order", take_order)
builder.add_node("other", other)

builder.add_edge(START, "classify")

builder.add_conditional_edges(
    "classify",
    route,
    {
        "order": "order",
        "faq": "faq",
        "other": "other"
    }
)

builder.add_edge("faq", END)
builder.add_edge("order", END)
builder.add_edge("other", END)

graph = builder.compile()

print("Bakery LangGraph workflow created successfully!")


# --------------------------------------------------
# 8. Display Workflow Diagram (Optional)
# --------------------------------------------------

def display_workflow():
    try:
        from IPython.display import Image, display

        diagram = graph.get_graph().draw_mermaid_png()
        display(Image(diagram))

    except Exception as error:
        print("Workflow diagram could not be displayed.")
        print("The workflow can still run.")
        print("Details:", error)


# --------------------------------------------------
# 9. Test the Workflow
# --------------------------------------------------

def run_tests():

    tests = [
        "Do you deliver to my area?",
        "I'm Ravi, book 2 eggless plum cakes for 24 Dec",
        "Good morning!",
        "Is the plum cake nut-free?"
    ]

    for msg in tests:

        print("\nCustomer:", msg)

        try:
            for step in graph.stream(
                {"message": msg},
                stream_mode="updates"
            ):
                print("  ", step)

        except Exception as error:
            print("Error:", error)


# --------------------------------------------------
# 10. Main Function
# --------------------------------------------------

def main():

    print("\nWelcome to Sweet Crumbs Home Bakery!")

    display_workflow()

    run_tests()

    print("\nBakery workflow execution completed!")


if __name__ == "__main__":
    main()
