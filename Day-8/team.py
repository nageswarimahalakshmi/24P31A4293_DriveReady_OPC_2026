import json
import logging
from typing import Literal
from typing_extensions import TypedDict
from pydantic import BaseModel, Field
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from tools import llm
from agents import ayurvedic_support, botanical_marketing, owner_approval, opc_operations, decline

log = logging.getLogger("team")


class TeamState(TypedDict, total=False):
    message: str      # written by: app.py                 | read by: supervisor, ayurvedic_support, botanical_marketing
    reply: str        # written by: active worker agent    | read by: app.py
    inquiry: dict     # written by: ayurvedic_support ONLY | read by: owner_approval, opc_operations
    approved: bool    # written by: owner_approval ONLY    | read by: supervisor, after_approval
    receipt: str      # written by: opc_operations ONLY    | read by: app.py
    post: str         # written by: botanical_marketing ONLY | read by: app.py
    done: list        # written by: each worker (append)   | read by: supervisor
    next: str         # written by: supervisor ONLY        | read by: route edge


class Decision(BaseModel):
    next: Literal["botanical_marketing", "ayurvedic_support", "opc_operations", "FINISH"]
    reason: str = Field(description="One short reason")


SUPERVISOR_PROMPT = """You manage the Varadaivam Botanical Hair Wellness team. Choose who works next.
- botanical_marketing: the OWNER asks for a post, 24-herb highlight promo, or announcement (messages starting "Owner:").
- ayurvedic_support: a CUSTOMER asks a botanical/usage/lab question or submits an order/consultation inquiry.
- opc_operations: a complete inquiry exists (has_inquiry is true) and hasn't been processed.
- FINISH: the request has been fully handled.
Each worker acts at most once per request."""

decider = llm.with_structured_output(Decision)


def supervisor(state: TeamState) -> dict:
    done = state.get("done", [])
    if "approved" in state:
        nxt, why = "FINISH", "inquiry handled"
    elif "botanical_marketing" in done:
        nxt, why = "FINISH", "post drafted"
    elif "ayurvedic_support" in done and not state.get("inquiry"):
        nxt, why = "FINISH", "customer answered"
    else:
        summary = {"message": state["message"], "done": done, "has_inquiry": "inquiry" in state}
        d = decider.invoke([("system", SUPERVISOR_PROMPT), ("human", json.dumps(summary))])
        nxt, why = d.next, d.reason
    log.info("supervisor -> %s (%s)", nxt, why)
    return {"next": nxt}


def route(state: TeamState) -> str:
    return state["next"]


def after_approval(state: TeamState) -> str:
    return "opc_operations" if state["approved"] else "decline"


builder = StateGraph(TeamState)
for name, fn in [
    ("supervisor", supervisor),
    ("ayurvedic_support", ayurvedic_support),
    ("botanical_marketing", botanical_marketing),
    ("owner_approval", owner_approval),
    ("opc_operations", opc_operations),
    ("decline", decline),
]:
    builder.add_node(name, fn)

builder.add_edge(START, "supervisor")
builder.add_conditional_edges("supervisor", route, {
    "ayurvedic_support": "ayurvedic_support",
    "botanical_marketing": "botanical_marketing",
    "opc_operations": "owner_approval",
    "FINISH": END,
})
builder.add_conditional_edges("owner_approval", after_approval, {
    "opc_operations": "opc_operations",
    "decline": "decline",
})
for name in ["ayurvedic_support", "botanical_marketing", "opc_operations", "decline"]:
    builder.add_edge(name, "supervisor")

graph = builder.compile(checkpointer=InMemorySaver())
