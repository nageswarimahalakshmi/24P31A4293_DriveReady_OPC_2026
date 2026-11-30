"""Varadaivam LangGraph Multi-Agent Architecture & Conversational Engine.

Features:
- StateGraph with typed VaradaivamState
- Structured Intent Classifier (product_kb, consultation_order, greeting_general)
- Semantic RAG Knowledge Retrieval with SentenceTransformers and word-overlap fallback
- Dedicated Specialized Sub-Agents:
    * FAQ Sub-Agent (search_varadaivam_kb, get_pack_pricing, get_consultation_hours)
    * Consultation & Order Sub-Agent (get_pack_pricing, log_consultation_or_order)
    * Greeting / General Politeness Fallback Node
- Pydantic VaradaivamInquiry validation
- Safe Google Sheets logging via gspread (with in-memory fallback if credentials are absent)
- LangGraph InMemorySaver thread isolation
"""

import os
import warnings
from typing import Literal, Dict, Any, Optional
from datetime import datetime
from typing_extensions import TypedDict
from pydantic import BaseModel, Field

from dotenv import load_dotenv
load_dotenv()

warnings.filterwarnings("ignore", category=UserWarning, module="langchain_google_genai")

# LLM Initialization
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.tools import tool
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from langchain.agents import create_agent

from varadaivam_kb import retrieve_varadaivam_kb

# Pricing catalogue and operational schedule
CATALOGUE: Dict[str, int] = {
    "100ml pack": 399,
    "200ml pack": 699,
    "500ml pack": 1499,
    "scalp consultation": 0,
}

HOURS: Dict[str, str] = {
    "monday": "9:00 AM to 7:00 PM IST",
    "tuesday": "9:00 AM to 7:00 PM IST",
    "wednesday": "9:00 AM to 7:00 PM IST",
    "thursday": "9:00 AM to 7:00 PM IST",
    "friday": "9:00 AM to 7:00 PM IST",
    "saturday": "9:00 AM to 6:00 PM IST",
    "sunday": "Closed (Online orders & AI assistance available 24/7)",
}

# --- Google Sheets Logging Setup with Fallback ---
logged_inquiries_store = []
ws = None

try:
    import gspread
    from google.auth import default
    creds, _ = default()
    gc = gspread.authorize(creds)
    try:
        sh = gc.open("Varadaivam Inquiries and Orders")
    except gspread.SpreadsheetNotFound:
        sh = gc.create("Varadaivam Inquiries and Orders")
        sh.sheet1.append_row([
            "customer_name", "contact_info", "hair_concern",
            "preferred_pack_size", "inquiry_type", "total_price", "timestamp"
        ])
    ws = sh.sheet1
except Exception:
    # Safe fallback storage when Google Sheets credentials are not active in local env
    ws = None


# --- Pydantic Schemas ---

class VaradaivamInquiry(BaseModel):
    """Pydantic model validating a customer consultation booking or bottle order inquiry."""
    customer_name: str = Field(description="Customer's full name")
    contact_info: str = Field(description="Phone number, email, or city for dispatch/consultation contact")
    hair_concern: str = Field(description="Primary scalp or hair issue, e.g., hair thinning, dandruff, dry scalp, split ends")
    preferred_pack_size: Literal["100ml pack", "200ml pack", "500ml pack", "scalp consultation"] = Field(
        description="Selected pack size or complimentary consultation"
    )
    inquiry_type: Literal["consultation", "bottle_order", "wholesale"] = Field(
        default="consultation",
        description="Type of inquiry: consultation booking, individual bottle order, or wholesale bulk order"
    )
    timestamp: Optional[str] = Field(
        default=None,
        description="Timestamp of the inquiry logging"
    )


class Intent(BaseModel):
    """Intent classification model for routing user queries."""
    intent: Literal["product_kb", "consultation_order", "greeting_general"] = Field(
        description=(
            "product_kb = asks about Varadaivam 24 botanical ingredients (Bhringraj, Clove, Amla, etc.), "
            "hair fall/dandruff benefits, oil usage/application instructions, lab testing, AYUSH compliance, shelf life, or FAQs; "
            "consultation_order = wants to book a hair/scalp consultation, purchase bottles, check prices, or inquire about wholesale orders; "
            "greeting_general = greetings, brand origin overview, or general salutations"
        )
    )


# --- LangGraph Shared State ---

class VaradaivamState(TypedDict):
    """State schema passed across all nodes in the Varadaivam LangGraph workflow."""
    message: str
    intent: str
    reply: str


# --- Domain Tools ---

@tool
def search_varadaivam_kb(question: str) -> str:
    """Search Varadaivam Botanical Hair Oil knowledge base: 24 herbal ingredients (Bhringraj, Amla,
    Brahmi, Clove, Neem, etc.), application routines, overnight vs pre-wash oiling, NABL lab tests,
    AYUSH certification, 0% mineral oil guarantee, shelf life, and brand heritage.
    Use for any informational or botanical question, not for live price calculations or booking."""
    return "\n".join(retrieve_varadaivam_kb(question, k=3))


@tool
def get_pack_pricing(item: str, qty: int = 1) -> str:
    """Get the official price in INR for a Varadaivam bottle pack or complimentary consultation.

    Args:
        item: Catalogue pack, e.g. '100ml pack', '200ml pack', '500ml pack', or 'scalp consultation'
        qty: Number of packs requested (defaults to 1)
    """
    normalized_item = item.lower().strip()
    price = CATALOGUE.get(normalized_item)
    if price is None:
        return f"'{item}' is not in our catalogue. Available options: {', '.join(CATALOGUE.keys())}."
    total = price * qty
    return f"{qty} x {normalized_item} = Rs {total}"


@tool
def get_consultation_hours(day: str) -> str:
    """Check Varadaivam Ayurvedic doctor consultation and dispatch desk operating hours for any day of the week."""
    hours = HOURS.get(day.lower().strip())
    if hours:
        return f"Varadaivam consultation desk hours on {day.capitalize()}: {hours}."
    return f"'{day}' is not recognized. Please provide a valid day (e.g., 'Monday', 'Saturday')."


@tool
def log_consultation_or_order(
    customer_name: str,
    contact_info: str,
    hair_concern: str,
    preferred_pack_size: str,
    inquiry_type: str = "consultation"
) -> str:
    """Log a confirmed customer consultation appointment or bottle order into Google Sheets.
    Use ONLY when the user has provided their name, contact info/city, hair concern, and preferred pack size."""
    normalized_pack = preferred_pack_size.lower().strip()
    if normalized_pack not in CATALOGUE:
        return f"'{preferred_pack_size}' is invalid. Choose from: {', '.join(CATALOGUE.keys())}."

    inquiry_type_clean = inquiry_type.lower().strip()
    if inquiry_type_clean not in ["consultation", "bottle_order", "wholesale"]:
        inquiry_type_clean = "consultation"

    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    try:
        inquiry = VaradaivamInquiry(
            customer_name=customer_name.strip(),
            contact_info=contact_info.strip(),
            hair_concern=hair_concern.strip(),
            preferred_pack_size=normalized_pack,
            inquiry_type=inquiry_type_clean,
            timestamp=now_str
        )
    except Exception as e:
        return f"Validation error while logging inquiry: {e}. Please ask the user to clarify missing details."

    total_price = CATALOGUE[inquiry.preferred_pack_size]

    # Google Sheets persistence with in-memory fallback
    if ws is not None:
        try:
            ws.append_row([
                inquiry.customer_name,
                inquiry.contact_info,
                inquiry.hair_concern,
                inquiry.preferred_pack_size,
                inquiry.inquiry_type,
                total_price,
                inquiry.timestamp
            ])
        except Exception:
            logged_inquiries_store.append(inquiry.dict())
    else:
        logged_inquiries_store.append(inquiry.dict())

    return (
        f"Successfully logged {inquiry.inquiry_type} for {inquiry.customer_name} "
        f"(Contact: {inquiry.contact_info}, Concern: {inquiry.hair_concern}, Pack: {inquiry.preferred_pack_size}, "
        f"Total: Rs {total_price}). Our Ayurvedic expert team will connect shortly!"
    )


# --- System Prompts ---

FAQ_PROMPT = """You are the knowledgeable Ayurvedic botanical specialist for Varadaivam Hair Oil (varadaivam.com).
Your role is to answer questions about the authentic 24-herb formulation (Bhringraj, Amla, Brahmi, Hibiscus, Neem, Clove, etc.),
scalp benefits (hair fall control, dandruff eradication, root nourishment), application routines (overnight vs pre-wash, massage),
and purity standards (NABL lab testing, AYUSH compliance, zero mineral oil/parabens guarantee).

RULES:
1. Always call `search_varadaivam_kb` to retrieve accurate facts. Answer ONLY from retrieved facts.
2. If the user asks about bottle pricing, call `get_pack_pricing`. For desk hours, call `get_consultation_hours`.
3. If an answer cannot be determined from verified knowledge, say: "I'll check with the Varadaivam Ayurvedic wellness team."
4. Maintain a warm, institutional, Ayurvedic tone. Keep responses under 70 words. Match English or Telugu based on user language."""

ORDER_CONSULTATION_PROMPT = """You handle customer scalp consultations, bottle orders, and bulk inquiries for Varadaivam Hair Oil (varadaivam.com).
Your goal is to guide the user to the right bottle pack (100ml trial Rs 399, 200ml therapy Rs 699, 500ml family Rs 1499, or free consultation).

RULES:
1. Use `get_pack_pricing` to confirm exact pricing and totals.
2. Before calling `log_consultation_or_order`, ensure you have:
   - customer_name
   - contact_info (phone number, email, or delivery city)
   - hair_concern (e.g., hair fall, dandruff, thinning, dry scalp)
   - preferred_pack_size ('100ml pack', '200ml pack', '500ml pack', or 'scalp consultation')
   Ask politely for any missing pieces across turns.
3. Once logged, read back the confirmed order or consultation summary clearly.
4. Keep responses concise (under 75 words), in English or Telugu matching the user."""


# --- Factory Function for Graph Compilation ---

def build_varadaivam_graph(model_name: str = "gemini-2.5-flash"):
    """Constructs and compiles the complete LangGraph workflow with sub-agents and memory."""
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        api_key = "MOCK_KEY_FOR_LOCAL"

    llm = ChatGoogleGenerativeAI(
        model=model_name,
        temperature=0.2,
        max_retries=3,
        google_api_key=api_key
    )

    classifier = llm.with_structured_output(Intent)

    faq_agent = create_agent(
        model=llm,
        tools=[search_varadaivam_kb, get_pack_pricing, get_consultation_hours],
        system_prompt=FAQ_PROMPT
    )

    order_consultation_agent = create_agent(
        model=llm,
        tools=[get_pack_pricing, log_consultation_or_order],
        system_prompt=ORDER_CONSULTATION_PROMPT
    )

    def classify_node(state: VaradaivamState) -> dict:
        try:
            res = classifier.invoke(state["message"])
            return {"intent": res.intent}
        except Exception:
            # Resilient heuristic routing if structured LLM call has transient network issue
            msg = state["message"].lower()
            if any(w in msg for w in ["book", "order", "buy", "consult", "pack", "price", "cost", "rs"]):
                return {"intent": "consultation_order"}
            elif any(w in msg for w in ["hi", "hello", "namaste", "good morning"]):
                return {"intent": "greeting_general"}
            return {"intent": "product_kb"}

    def ask_agent(agent, message: str) -> str:
        try:
            result = agent.invoke({"messages": [{"role": "user", "content": message}]})
            raw = result["messages"][-1].content
            if isinstance(raw, list) and len(raw) > 0:
                if isinstance(raw[0], dict) and "text" in raw[0]:
                    return raw[0]["text"]
            return str(raw)
        except Exception as e:
            return f"Varadaivam wellness advisory: {e}"

    def faq_node(state: VaradaivamState) -> dict:
        return {"reply": ask_agent(faq_agent, state["message"])}

    def consultation_order_node(state: VaradaivamState) -> dict:
        return {"reply": ask_agent(order_consultation_agent, state["message"])}

    def greeting_general_node(state: VaradaivamState) -> dict:
        return {
            "reply": (
                "Namaste! Welcome to Varadaivam Botanical & Ayurvedic Hair Wellness. "
                "Crafted with 24 cold-infused herbs and wood-cold-pressed virgin oils, we help restore "
                "scalp health naturally. How may I assist you with our formulations, usage routines, or consultations today?"
            )
        }

    def route_decision(state: VaradaivamState) -> str:
        return state["intent"]

    # --- Build StateGraph ---
    builder = StateGraph(VaradaivamState)
    builder.add_node("classify", classify_node)
    builder.add_node("product_kb", faq_node)
    builder.add_node("consultation_order", consultation_order_node)
    builder.add_node("greeting_general", greeting_general_node)

    builder.add_edge(START, "classify")
    builder.add_conditional_edges(
        "classify",
        route_decision,
        {
            "product_kb": "product_kb",
            "consultation_order": "consultation_order",
            "greeting_general": "greeting_general"
        }
    )
    builder.add_edge("product_kb", END)
    builder.add_edge("consultation_order", END)
    builder.add_edge("greeting_general", END)

    checkpointer = InMemorySaver()
    graph = builder.compile(checkpointer=checkpointer)
    return graph


# Default application graph instance
graph = build_varadaivam_graph()
