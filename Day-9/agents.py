
import logging
import os
import json
from typing import Literal, Optional

from pydantic import BaseModel, Field
from langchain.agents import create_agent
from langgraph.types import interrupt

from tools import llm, MENU, get_price, is_open, search_faq, save_order, send_email


log = logging.getLogger("team")


# Order details
class Order(BaseModel):
    name: str = Field(description="Customer's first name")
    item: Literal["plum cake", "chocolate cake", "cupcake"] = Field(
        description="Menu item"
    )
    qty: int = Field(description="How many", ge=1)
    date: str = Field(description="Pickup date as the customer said it")
    eggless: bool = Field(description="True if the customer asked for eggless")


class OrderCheck(BaseModel):
    complete: bool = Field(
        description="True only when name, item, quantity, pickup date and eggless preference are given"
    )
    order: Optional[Order] = Field(
        default=None,
        description="Fill only when complete is true"
    )


# Sales agent
SALES_PROMPT = """You are Sales & Support for Sweet Crumbs Home Bakery.
Use get_price, is_open and search_faq; never guess.
If the customer wants to order, make sure you have name, item,
quantity, pickup date and eggless preference.
Ask for anything missing.
When an order is complete, tell them the total and that the owner
will confirm it. Under 60 words."""


sales_agent = create_agent(
    model=llm,
    tools=[get_price, is_open, search_faq],
    system_prompt=SALES_PROMPT
)


# JSON mode checker (avoids forced tool calling)
checker = llm.with_structured_output(
    OrderCheck,
    method="json_mode"
)


def sales(state: dict) -> dict:
    result = sales_agent.invoke({
        "messages": [
            {"role": "user", "content": state["message"]}
        ]
    })

    update = {
        "reply": result["messages"][-1].content,
        "done": state.get("done", []) + ["sales"]
    }

    schema = json.dumps(OrderCheck.model_json_schema())

    check = checker.invoke(
        "Extract the order details from the customer message.\n"
        "Return JSON matching this schema:\n"
        + schema
        + "\nIf any required detail is missing, return "
        '{"complete": false, "order": null}.'
        "\nIf all details are present, return complete as true "
        "and fill every order field.\n"
        "Customer message: "
        + state["message"]
    )

    if check.complete and check.order:
        o = check.order.model_dump()
        o["total"] = MENU[o["item"]] * o["qty"]
        update["order"] = o

    log.info("sales: order=%s", update.get("order"))

    return update


# Marketing agent
def marketing(state: dict) -> dict:
    post = llm.invoke([
        (
            "system",
            "You write short, warm Instagram posts for Sweet Crumbs Home Bakery. "
            "Under 40 words. Never invent prices or offers the owner didn't give."
        ),
        ("human", state["message"])
    ]).content

    log.info("marketing: draft post written")

    return {
        "post": post,
        "reply": "Draft post for you to review:\n" + post,
        "done": state.get("done", []) + ["marketing"]
    }


# Owner approval
def owner_approval(state: dict) -> dict:
    decision = interrupt({
        "question": "Approve this order?",
        "order": state["order"]
    })

    approved = str(decision).strip().lower() in ("yes", "y")

    log.info("owner_approval: approved=%s", approved)

    return {"approved": approved}


# Operations: save order and send invoice email
def operations(state: dict) -> dict:
    o = state["order"]

    save_order(o)

    invoice = (
        f"INVOICE · Sweet Crumbs Home Bakery\n"
        f"{o['name']} · {o['qty']} x {o['item']}"
        f"{' (eggless)' if o['eggless'] else ''} · pickup {o['date']}\n"
        f"Total: Rs {o['total']}"
    )

    send_email(
        os.environ["OWNER_EMAIL"],
        f"Invoice: {o['name']} · Rs {o['total']}",
        invoice
    )

    log.info("operations: saved and invoiced Rs %s", o["total"])

    return {
        "invoice": invoice,
        "reply": f"Confirmed, {o['name']}!\n{invoice}",
        "done": state.get("done", []) + ["operations"]
    }


# Decline order
def decline(state: dict) -> dict:
    log.info("decline: owner said no")

    return {
        "reply": "Sorry, we can't confirm this order right now. "
                 "The owner will contact you shortly."
    }
