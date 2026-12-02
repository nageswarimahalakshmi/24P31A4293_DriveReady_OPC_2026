import logging
import os
from typing import Literal, Optional
from pydantic import BaseModel, Field
from langchain.agents import create_agent
from langgraph.types import interrupt
from tools import (
    llm,
    TIERS,
    get_pack_fee,
    check_desk_status,
    search_varadaivam_faq,
    save_inquiry,
    send_email,
)

log = logging.getLogger("team")


class Inquiry(BaseModel):
    name: str = Field(description="Customer's first name")
    tier: Literal["100ml trial pack", "200ml therapy pack", "500ml family pack"] = Field(
        description="Selected Varadaivam bottle pack"
    )
    packs: int = Field(description="Number of bottles requested", ge=1)
    date: str = Field(description="Preferred dispatch or consultation date")
    consultation: bool = Field(
        description="True if customer also requests a free 1-on-1 Ayurvedic scalp consultation, False otherwise"
    )


class InquiryCheck(BaseModel):
    complete: bool = Field(
        description=(
            "True when name, tier (100ml trial pack / 200ml therapy pack / 500ml family pack), "
            "packs (>=1), date, and consultation preference are provided or inferable"
        )
    )
    inquiry: Optional[Inquiry] = Field(
        default=None, description="Populate when complete is true"
    )


SUPPORT_PROMPT = """You are Sales & Ayurvedic Support for Varadaivam Botanical Hair Oil.
Use get_pack_fee, check_desk_status, and search_varadaivam_faq; never guess.
If a user wants to order or book a consultation, ensure you have name, tier, packs, date, and consultation preference; ask for anything missing.
When complete, state the total in INR and note that the founder will confirm it. Under 60 words, English or Telugu matching the user."""

support_agent = create_agent(
    model=llm,
    tools=[get_pack_fee, check_desk_status, search_varadaivam_faq],
    system_prompt=SUPPORT_PROMPT,
)
checker = llm.with_structured_output(InquiryCheck)


def ayurvedic_support(state: dict) -> dict:
    result = support_agent.invoke({"messages": [{"role": "user", "content": state["message"]}]})
    raw = result["messages"][-1].content
    if isinstance(raw, list) and len(raw) > 0 and isinstance(raw[0], dict) and "text" in raw[0]:
        reply_text = raw[0]["text"]
    else:
        reply_text = str(raw)
    update = {
        "reply": reply_text,
        "done": state.get("done", []) + ["ayurvedic_support"],
    }
    check = checker.invoke([
        (
            "system",
            "Extract a complete Varadaivam inquiry if name, tier, packs, date, and consultation preference are given. "
            "Map 'no consultation' to consultation=False and normalize pack names to the exact literal.",
        ),
        ("human", state["message"]),
    ])
    if check.complete and check.inquiry:
        inq = check.inquiry.model_dump()
        inq["total"] = TIERS[inq["tier"]] * inq["packs"]
        update["inquiry"] = inq
    log.info("ayurvedic_support: inquiry=%s", update.get("inquiry"))
    return update


def botanical_marketing(state: dict) -> dict:
    res = llm.invoke([
        (
            "system",
            "You write short, compelling social posts for Varadaivam Botanical & Ayurvedic Hair Wellness. "
            "Under 40 words. Never invent prices, lab metrics, or overnight cure claims not given by the owner.",
        ),
        ("human", state["message"]),
    ])
    post = res.content if isinstance(res.content, str) else str(res.content)
    log.info("botanical_marketing: draft post written")
    return {
        "post": post,
        "reply": "Draft post for founder review:\n" + post,
        "done": state.get("done", []) + ["botanical_marketing"],
    }


def owner_approval(state: dict) -> dict:
    decision = interrupt({"question": "Approve this inquiry?", "inquiry": state["inquiry"]})
    approved = str(decision).strip().lower() in ("yes", "y")
    log.info("owner_approval: approved=%s", approved)
    return {"approved": approved}


def opc_operations(state: dict) -> dict:
    inq = state["inquiry"]
    save_inquiry(inq)
    receipt = (
        f"CONFIRMATION · Varadaivam Botanical Hair Wellness OPC\n"
        f"{inq['name']} · {inq['packs']} x {inq['tier']}"
        f"{' (+ Scalp Consultation)' if inq['consultation'] else ''} · date {inq['date']}\n"
        f"Total: Rs {inq['total']}"
    )
    send_email(
        os.environ.get("OWNER_EMAIL", ""),
        f"Varadaivam Confirmation: {inq['name']} · Rs {inq['total']}",
        receipt,
    )
    log.info("opc_operations: saved and issued receipt Rs %s", inq["total"])
    return {
        "receipt": receipt,
        "reply": f"Confirmed, {inq['name']}!\n{receipt}",
        "done": state.get("done", []) + ["opc_operations"],
    }


def decline(state: dict) -> dict:
    log.info("decline: founder declined")
    return {
        "reply": "Sorry, we cannot confirm this request right now. Our Ayurvedic wellness team will reach out personally."
    }
