# -*- coding: utf-8 -*-
"""Day2.ipynb

Adapted for Varadaivam Botanical & Ayurvedic Hair Wellness
"""

import os
import json
from dotenv import load_dotenv
load_dotenv()

try:
    from google.colab import userdata
    os.environ["GEMINI_API_KEY"] = userdata.get("GEMINI_API_KEY")
except Exception:
    pass

from langchain_google_genai import ChatGoogleGenerativeAI

llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    temperature=0.2
)

"""Task-1 : Prompt Parts & Rules"""

SYSTEM = """You are the assistant for Varadaivam Botanical Hair Oil (varadaivam.com).
FACTS:  24 herbs (Bhringraj, Amla, Brahmi, Hibiscus, Neem, Clove, Fenugreek) infused in cold-pressed coconut & sesame oils.
        0% mineral oil, parabens, silicones, and synthetic fragrance.
        Complimentary 1-on-1 Ayurvedic scalp consultations available.
RULES:  Never promise instant overnight regrowth; explain natural 90-day follicular cycles.
        If the answer isn't in FACTS, say "I'll check with the Varadaivam Ayurvedic wellness team."
FORMAT: Under 50 words, friendly, English or Telugu matching the customer."""

def ask(question):
    return llm.invoke([("system", SYSTEM), ("human", question)]).content

print("--- Rules & Grounding ---")
print(ask("Can Varadaivam cure baldness in 2 days?"))

"""Task-2 : Few-shot Intent Classification"""

shots = [
    {"role": "user", "content": "What are the 24 herbs inside Varadaivam oil?"},
    {"role": "assistant", "content": "ingredients"},
    {"role": "user", "content": "How do I apply the oil for severe dandruff?"},
    {"role": "assistant", "content": "usage"},
    {"role": "user", "content": "I received a leaked bottle in courier dispatch"},
    {"role": "assistant", "content": "complaint"},
]

five_messages = [
    "Does Bhringraj in Varadaivam help with premature grey hair?",
    "Should I leave the oil on my scalp overnight or wash after 1 hour?",
    "My order tracking status shows pending for 4 days",
    "Is this oil safe for color-treated and keratin-treated hair?",
    "The cap was broken when the delivery executive handed it over",
]

print("\n--- Few-Shot Classification ---")
FEW_SHOT_SYSTEM = "Label the message with one word: ingredients, usage, or complaint."
for msg in five_messages:
    messages = [("system", FEW_SHOT_SYSTEM)]
    for s in shots:
        messages.append((s["role"], s["content"]))
    messages.append(("human", msg))
    res = llm.invoke(messages).content.strip()
    print(f"{msg} -> {res}")

"""Task-3 : JSON Extraction"""

JSON_SYSTEM = """Extract customer inquiry details into strict JSON with keys:
customer_name (string), contact_phone (string or null), hair_concern (string), preferred_pack (100ml, 200ml, 500ml, or null)."""

sample_inquiry = "Hi, I am Rajesh from Vijayawada (9876543210). I am suffering from hair thinning and want the 200ml therapy pack."
print("\n--- Structured JSON Extraction ---")
json_res = llm.invoke([("system", JSON_SYSTEM), ("human", sample_inquiry)]).content
print(json_res)
