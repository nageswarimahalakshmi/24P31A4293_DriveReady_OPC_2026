# -*- coding: utf-8 -*-
"""Day4.ipynb

Adapted for Varadaivam Botanical & Ayurvedic Hair Wellness
"""

import os
from typing import Literal
from dotenv import load_dotenv
load_dotenv()

try:
    from google.colab import userdata, auth
    auth.authenticate_user()
    os.environ["GEMINI_API_KEY"] = userdata.get("GEMINI_API_KEY")
except Exception:
    pass

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.tools import tool
from pydantic import BaseModel, Field

llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    temperature=0.2,
    max_retries=3
)

"""Task-1 : Domain Tools"""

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
    "sunday": "Closed (Digital inquiries active 24/7)",
}

@tool
def get_pack_pricing(item: str, qty: int = 1) -> str:
    """Get the official price in rupees for a Varadaivam pack."""
    norm = item.lower().strip()
    fee = CATALOGUE.get(norm)
    if fee is None:
        return f"'{item}' is not in catalogue. Available: {', '.join(CATALOGUE)}."
    return f"{qty} x {norm} = Rs {fee * qty}"

@tool
def is_open(day: str) -> str:
    """Check Varadaivam consultation desk hours for a day."""
    hours = HOURS.get(day.lower().strip())
    return f"Varadaivam desk hours on {day}: {hours}." if hours else f"'{day}' is invalid."

print("--- Testing Tools Directly ---")
print(get_pack_pricing.invoke({"item": "200ml pack", "qty": 2}))
print(is_open.invoke({"day": "sunday"}))

"""Task-2 : Structured Pydantic Extraction"""

class VaradaivamInquiry(BaseModel):
    """Customer consultation or bottle order inquiry."""
    customer_name: str = Field(description="Customer's full name")
    contact_phone: str = Field(description="Phone number or city")
    hair_concern: str = Field(description="Primary scalp issue, e.g., hair thinning, dandruff")
    preferred_pack: Literal["100ml pack", "200ml pack", "500ml pack", "scalp consultation"] = Field(
        description="Preferred bottle pack size or free consultation"
    )

extractor = llm.with_structured_output(VaradaivamInquiry)

messy_messages = [
    "hi rajesh here 9876543210, need 200ml pack for thinning hair",
    "Sravani from Kakinada (9123456780), severe dandruff, want scalp consultation",
    "Priya (Hyderabad), 100ml pack, dry damaged hair"
]

print("\n--- Pydantic Structured Extraction ---")
for m in messy_messages:
    try:
        inq = extractor.invoke(m)
        print(inq)
    except Exception as e:
        print("Extraction error:", e)
