from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import interrupt
from schemas import VaradaivamInquiry, VaradaivamState
from tools import llm, VARADAIVAM_TIERS, save_inquiry

extractor = llm.with_structured_output(VaradaivamInquiry)


def intake_support(state: VaradaivamState) -> dict:
    parsed = extractor.invoke(
        "Extract inquiry fields ONLY from the user's message. "
        "Never invent or guess a missing name or email.\n\n"
        f"User message: {state['message']}"
    )
    if not parsed.name or not parsed.email:
        raise ValueError("Missing required customer name or email.")
    unit_fee = VARADAIVAM_TIERS[parsed.category]
    total_inr = unit_fee if parsed.category == "scalp_consultation" else unit_fee * parsed.quantity
    return {"inquiry": {**parsed.model_dump(), "total_inr": total_inr}}


def owner_approval(state: VaradaivamState) -> dict:
    decision = interrupt({"question": "Approve this Varadaivam record?", "inquiry": state["inquiry"]})
    return {"approved": str(decision).strip().lower() in ("yes", "y")}


def opc_operations(state: VaradaivamState) -> dict:
    inq = state["inquiry"]
    save_inquiry(inq)
    return {
        "reply": (
            f"Confirmed, {inq['name']}! Your {inq['category']} for '{inq['topic']}' "
            f"({inq['quantity']} unit(s), {inq['language']}, Rs {inq['total_inr']}) "
            "has been approved and logged by Varadaivam Botanical Hair Wellness."
        )
    }


def decline(state: VaradaivamState) -> dict:
    inq = state.get("inquiry", {})
    return {
        "reply": (
            f"Thank you, {inq.get('name', 'Customer')}. We cannot confirm this request automatically right now—"
            "the Varadaivam Ayurvedic wellness team will reach out to you directly."
        )
    }


def after_approval(state: VaradaivamState) -> str:
    return "opc_operations" if state["approved"] else "decline"


builder = StateGraph(VaradaivamState)
builder.add_node("intake_support", intake_support)
builder.add_node("owner_approval", owner_approval)
builder.add_node("opc_operations", opc_operations)
builder.add_node("decline", decline)

builder.add_edge(START, "intake_support")
builder.add_edge("intake_support", "owner_approval")
builder.add_conditional_edges(
    "owner_approval",
    after_approval,
    {"opc_operations": "opc_operations", "decline": "decline"},
)
builder.add_edge("opc_operations", END)
builder.add_edge("decline", END)

graph = builder.compile(checkpointer=InMemorySaver())
