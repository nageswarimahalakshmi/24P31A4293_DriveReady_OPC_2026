# -*- coding: utf-8 -*-
"""Day1.ipynb

Adapted for Varadaivam Botanical & Ayurvedic Hair Wellness
"""

import os
from dotenv import load_dotenv
load_dotenv()

try:
    from google.colab import userdata
    os.environ["GEMINI_API_KEY"] = userdata.get("GEMINI_API_KEY")
except Exception:
    pass

from langchain_google_genai import ChatGoogleGenerativeAI

"""Task-1 : Temperature at 0.2"""

llm_low = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    temperature=0.2
)

SYSTEM = """You are the assistant for Varadaivam Botanical & Ayurvedic Hair Oil.
Facts: our oil is slow-cooked with 24 herbs in cold-pressed coconut and sesame oil; 0% mineral oil and parabens; consultation is free.
Rules: never promise overnight baldness cures; if you do not know, say: "I'll check with the Varadaivam Ayurvedic wellness team."
Format: reply politely in under 60 words, English or Telugu matching the user."""

def ask_low(question):
    return llm_low.invoke([("system", SYSTEM), ("human", question)]).content

print("--- Low Temperature (0.2) ---")
print(ask_low("Write a tagline for Varadaivam Hair Oil"))
print(ask_low("Write a tagline for Varadaivam Hair Oil"))

"""Task-1 : Temperature at 1.2"""

llm_high = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    temperature=1.2
)

def ask_high(question):
    return llm_high.invoke([("system", SYSTEM), ("human", question)]).content

print("\n--- High Temperature (1.2) ---")
print(ask_high("Write a tagline for Varadaivam Hair Oil"))
print(ask_high("Write a tagline for Varadaivam Hair Oil"))

"""Task-2 : Grounding & Preventing Hallucination"""

print("\n--- Grounding Test ---")
print(ask_low("Do you sell chemical hair dye or synthetic shampoos?"))

"""Task-3 : Stateless Nature vs Full History"""

print("\n--- Stateless Conversation ---")
print(ask_low("My name is Rajesh Sharma and I have dry scalp."))
print(ask_low("What is my name and scalp concern?"))
