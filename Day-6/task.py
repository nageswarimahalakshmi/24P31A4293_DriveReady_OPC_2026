# -*- coding: utf-8 -*-
"""Day6.ipynb

Varadaivam Multi-Agent Routing with LangGraph, Specialized Sub-Agents & Conditional Graph Streaming
"""

import os
import time
import warnings
from typing import Literal
from typing_extensions import TypedDict
import numpy as np
from pydantic import BaseModel, Field
from dotenv import load_dotenv
load_dotenv()

try:
    from google.colab import userdata, auth
    auth.authenticate_user()
    os.environ["GEMINI_API_KEY"] = userdata.get("GEMINI_API_KEY")
except Exception:
    pass

warnings.filterwarnings("ignore", category=UserWarning, module="langchain_google_genai")

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.tools import tool
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from langchain.agents import create_agent

# Initialize LLM
llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    temperature=0.2,
    max_retries=3
)

"""Task-2 : State"""

class VaradaivamState(TypedDict):
    message: str
    intent: str
    reply: str

class Intent(BaseModel):
    intent: Literal["booking", "faq", "other"] = Field(
        description=(
            "booking = wants to book a free scalp/hair consultation or purchase Varadaivam bottle packs; "
            "faq = asks about 24 botanical herbs (Bhringraj, Amla, Clove, Neem), hair fall/dandruff benefits, "
            "application instructions (overnight vs pre-wash, massage), NABL lab tests, 0% mineral oil purity, pack pricing, or hours; "
            "other = greetings or anything unrelated to Varadaivam Botanical Hair Oil"
        )
    )

classifier = llm.with_structured_output(Intent)

"""Task-3 : Router & Tools"""

# External Google Sheets setup with in-memory fallback
logged_inquiries = []
ws = None
try:
    import gspread
    from google.auth import default
    creds, _ = default()
    gc = gspread.authorize(creds)
    try:
        sh = gc.open("Varadaivam Bookings and Orders")
    except gspread.SpreadsheetNotFound:
        sh = gc.create("Varadaivam Bookings and Orders")
        sh.sheet1.append_row(["name", "item", "qty", "date", "language", "total"])
    ws = sh.sheet1
except Exception:
    ws = None

FAQ_PROMPT = """You answer questions for Varadaivam Botanical Hair Oil (varadaivam.com).
Use get_access_fee for bottle pack prices, is_open for consultation desk hours, and search_varadaivam_kb for herbs,
formulation benefits, usage routines, NABL lab tests, and clean-beauty policies. Never guess.
If the answer isn't found, say "I'll check with the Varadaivam Ayurvedic wellness team." Under 50 words, English or Telugu matching the user."""

BOOKING_PROMPT = """You handle scalp consultation bookings and bottle orders for Varadaivam Hair Oil (varadaivam.com).
Use get_access_fee for totals. Before calling log_booking, make sure you have name, item, quantity, and date;
ask for anything missing. After saving, read the booking back with the total. Under 60 words."""

CATALOGUE = {
    "100ml pack": 399,
    "200ml pack": 699,
    "500ml pack": 1499,
    "scalp consultation": 0,
}

HOURS = {
    "monday": "9 am to 7 pm",
    "tuesday": "9 am to 7 pm",
    "wednesday": "9 am to 7 pm",
    "thursday": "9 am to 7 pm",
    "friday": "9 am to 7 pm",
    "saturday": "9 am to 6 pm",
    "sunday": "Closed (Digital App & Website Available 24/7)",
}

class VaradaivamBooking(BaseModel):
    """A consultation booking or bottle order request from a user's message."""
    name: str = Field(description="Customer's first name")
    item: Literal["100ml pack", "200ml pack", "500ml pack", "scalp consultation"] = Field(
        description="Requested pack size or scalp consultation"
    )
    qty: int = Field(description="Number of packs requested", ge=1)
    date: str = Field(description="Preferred delivery or consultation date")
    language: Literal["English", "Telugu"] = Field(
        default="English",
        description="Preferred consultation language ('English' or 'Telugu')"
    )

VARADAIVAM_FACTS = {
    "overview":        "Varadaivam Botanical Hair Oil is a slow-infused Ayurvedic formulation crafted strictly under classical Taila Paka Vidhi.",
    "herbs_24":        "Varadaivam contains 24 cold-infused herbs including Bhringraj, Amla, Brahmi, Hibiscus, Neem, Clove, and Fenugreek.",
    "base_oils":       "Base oils are wood-cold-pressed virgin coconut oil and unrefined black sesame oil rich in essential fatty acids.",
    "bhringraj":       "Bhringraj stimulates scalp microcirculation, extends anagen growth phase, and delays premature greying.",
    "clove_neem":      "Clove and Neem provide antifungal eugenol and azadirachtin compounds that eradicate Malassezia dandruff flakes.",
    "fenugreek":       "Fenugreek seeds and Kalonji provide phytoestrogens and lecithin to curb DHT and strengthen thinning hair.",
    "usage":           "Apply 8-12 ml with circular fingertip massage (Shiroabhyanga) 2-3 times weekly for a 90-day cycle.",
    "overnight":       "Leave overnight for dry scalp and root nourishment; apply 45 mins prior to wash for oily scalp.",
    "quality_nabl":    "Every production batch is tested by an accredited NABL lab for heavy metals and pesticides with zero tolerance.",
    "ayush_certified": "Manufactured in an AYUSH-licensed and GMP-certified facility with 0% mineral oil, parabens, or synthetic fragrance.",
    "shelf_life":      "Certified shelf life is 24 months from the manufacturing date.",
    "pricing_100ml":   "The 100ml trial pack costs Rs 399.",
    "pricing_200ml":   "The 200ml regular therapy pack costs Rs 699.",
    "pricing_500ml":   "The 500ml family wellness pack costs Rs 1499.",
    "free_consult":    "Personalized 1-on-1 Ayurvedic hair & scalp consultation is completely free of charge.",
    "desk_hours":      "Consultation desk operates Monday through Saturday 9:00 AM to 7:00 PM; closed Sundays.",
    "bilingual":       "Varadaivam AI assistant natively supports bilingual assistance in both English and Telugu.",
    "fallback_rule":   "If an inquiry falls outside verified Varadaivam facts or tools, reply: I'll check with the Varadaivam Ayurvedic wellness team."
}

_fact_docs = list(VARADAIVAM_FACTS.values())

try:
    from sentence_transformers import SentenceTransformer
    _embedder = SentenceTransformer("all-MiniLM-L6-v2")
    _fact_vecs = _embedder.encode(_fact_docs, normalize_embeddings=True)

    def _retrieve_top_k(query: str, k: int = 3) -> list:
        q_vec = _embedder.encode([query], normalize_embeddings=True)[0]
        scores = _fact_vecs @ q_vec
        top_idx = np.argsort(scores)[::-1][:k]
        return [_fact_docs[i] for i in top_idx]
except Exception as e:
    def _retrieve_top_k(query: str, k: int = 3) -> list:
        q_words = set(query.lower().split())
        ranked = sorted(_fact_docs, key=lambda doc: len(q_words & set(doc.lower().split())), reverse=True)
        return ranked[:k]

@tool
def search_varadaivam_kb(question: str) -> str:
    """Search Varadaivam Botanical Hair Oil knowledge base and FAQs: 24 herbs, hair fall/dandruff benefits,
    application routines, NABL lab tests, AYUSH compliance, 0% mineral oil policy, shelf life, and consultation."""
    return "\n".join(_retrieve_top_k(question, k=3))

@tool
def get_access_fee(item: str, qty: int = 1) -> str:
    """Get the total price in rupees for a Varadaivam pack or consultation."""
    norm = item.lower().strip()
    fee = CATALOGUE.get(norm)
    if fee is None:
        return f"'{item}' is not in our catalogue. Available: {', '.join(CATALOGUE)}."
    return f"{qty} x {norm} = Rs {fee * qty}"

@tool
def is_open(day: str) -> str:
    """Check Varadaivam consultation desk and order dispatch hours for a day of the week."""
    hours = HOURS.get(day.lower().strip())
    return f"Varadaivam desk hours on {day}: {hours}." if hours else f"'{day}' is not a valid day of the week."

@tool
def log_booking(name: str, item: str, qty: int, date: str, language: str = "English") -> str:
    """Save a confirmed Varadaivam consultation booking or bottle order to Google Sheets."""
    normalized_item = item.lower().strip()
    if normalized_item not in CATALOGUE:
        return f"'{item}' is not in our catalogue. Available: {', '.join(CATALOGUE)}."

    try:
        booking = VaradaivamBooking(
            name=name.strip(),
            item=normalized_item,
            qty=qty,
            date=date.strip(),
            language=language if language in ("English", "Telugu") else "English"
        )
    except Exception as e:
        return f"Could not save booking: {e}. Ask the user to clarify."

    total = CATALOGUE[booking.item] * booking.qty
    if ws is not None:
        try:
            ws.append_row([booking.name, booking.item, booking.qty, booking.date, booking.language, total])
        except Exception:
            logged_inquiries.append(booking.dict())
    else:
        logged_inquiries.append(booking.dict())

    return f"Saved: {booking.qty} x {booking.item} ({booking.language}) for {booking.name} on {booking.date}, Rs {total}."

faq_agent = create_agent(
    model=llm,
    tools=[search_varadaivam_kb, get_access_fee, is_open],
    system_prompt=FAQ_PROMPT
)

booking_agent = create_agent(
    model=llm,
    tools=[get_access_fee, log_booking],
    system_prompt=BOOKING_PROMPT
)

# --- Graph Nodes ---
def classify(state: VaradaivamState) -> dict:
    try:
        res = classifier.invoke(state["message"])
        return {"intent": res.intent}
    except Exception:
        msg = state["message"].lower()
        if any(w in msg for w in ["book", "order", "buy", "consult", "pack"]):
            return {"intent": "booking"}
        elif any(w in msg for w in ["hi", "hello", "namaste", "good morning"]):
            return {"intent": "other"}
        return {"intent": "faq"}

def ask_agent(agent, message: str) -> str:
    result = agent.invoke({"messages": [{"role": "user", "content": message}]})
    raw = result["messages"][-1].content
    if isinstance(raw, list) and len(raw) > 0 and isinstance(raw[0], dict) and "text" in raw[0]:
        return raw[0]["text"]
    return str(raw)

def answer_faq(state: VaradaivamState) -> dict:
    return {"reply": ask_agent(faq_agent, state["message"])}

def take_booking(state: VaradaivamState) -> dict:
    return {"reply": ask_agent(booking_agent, state["message"])}

def other(state: VaradaivamState) -> dict:
    return {
        "reply": (
            "Namaste from Varadaivam Botanical & Ayurvedic Hair Wellness! I can help with our 24-herb "
            "formulation (Bhringraj, Amla, Clove), application routines, lab tests, and consultation bookings. "
            "How may I assist you today?"
        )
    }

def route(state: VaradaivamState) -> str:
    return state["intent"]

# --- Build & Compile Graph ---
builder = StateGraph(VaradaivamState)
builder.add_node("classify", classify)
builder.add_node("faq", answer_faq)
builder.add_node("booking", take_booking)
builder.add_node("other", other)

builder.add_edge(START, "classify")
builder.add_conditional_edges(
    "classify",
    route,
    {"booking": "booking", "faq": "faq", "other": "other"}
)
builder.add_edge("faq", END)
builder.add_edge("booking", END)
builder.add_edge("other", END)

checkpointer = InMemorySaver()
graph = builder.compile(checkpointer=checkpointer)

"""Task-5 : Multi-Scenario Test Stream"""

print("Loaded", len(_fact_docs), "Varadaivam facts.")

tests = [
    ("thread_1", "What herbs are inside Varadaivam oil, and does it contain mineral oil or Clove for dandruff?"),
    ("thread_2", "I am Rajesh, book 2 200ml pack bottles for 24 Dec in English"),
    ("thread_3", "Good morning! Namaste."),
    ("thread_4", "Is Varadaivam tested for heavy metals by an accredited lab, and what is its shelf life?"),
    ("thread_5", "I want to know if 2 packs for scalp consultation are possible tomorrow"),
    ("thread_6", "Varadaivam hair oil vadithe juttu raaladam thagguthunda? Ee oil gurinchi cheppandi"),
]

if __name__ == "__main__":
    for thread_id, msg in tests:
        print("\nUser:", msg)
        config = {"configurable": {"thread_id": thread_id}}
        for step in graph.stream({"message": msg}, config=config, stream_mode="updates"):
            print("  ", step)
        time.sleep(1)
