
import logging
from typing_extensions import TypedDict

from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver

from agents import sales, marketing, owner_approval, operations, decline

log = logging.getLogger("team")


class TeamState(TypedDict, total=False):
    message: str
    reply: str
    order: dict
    approved: bool
    invoice: str
    post: str
    done: list
    next: str


def supervisor(state: TeamState) -> dict:
    done = state.get("done", [])
    message = state.get("message", "").lower()

    if "approved" in state:
        nxt = "FINISH"

    elif "marketing" in done:
        nxt = "FINISH"

    elif "sales" in done and not state.get("order"):
        nxt = "FINISH"

    elif state.get("order") and "operations" not in done:
        nxt = "operations"

    else:
        sales_words = [
            "order", "cake", "cupcake", "plum",
            "chocolate", "pickup", "eggless",
            "price", "menu", "available", "open", "kg"
        ]

        marketing_words = [
            "instagram post", "social media post",
            "caption", "promotion", "promotional",
            "advertisement", "marketing",
            "write a post", "draft a post",
            "create a post", "offer text"
        ]

        if any(word in message for word in sales_words):
            nxt = "sales"
        elif any(word in message for word in marketing_words):
            nxt = "marketing"
        else:
            nxt = "sales"

    log.info("supervisor -> %s", nxt)
    return {"next": nxt}



def route(state: TeamState) -> str:
    return state["next"]


def after_approval(state: TeamState) -> str:
    return "operations" if state["approved"] else "decline"


builder = StateGraph(TeamState)

for name, fn in [
    ("supervisor", supervisor),
    ("sales", sales),
    ("marketing", marketing),
    ("owner_approval", owner_approval),
    ("operations", operations),
    ("decline", decline)
]:
    builder.add_node(name, fn)


builder.add_edge(START, "supervisor")

builder.add_conditional_edges(
    "supervisor",
    route,
    {
        "sales": "sales",
        "marketing": "marketing",
        "operations": "owner_approval",
        "FINISH": END
    }
)

builder.add_conditional_edges(
    "owner_approval",
    after_approval,
    {
        "operations": "operations",
        "decline": "decline"
    }
)

for name in ["sales", "marketing", "operations", "decline"]:
    builder.add_edge(name, "supervisor")


graph = builder.compile(checkpointer=InMemorySaver())
