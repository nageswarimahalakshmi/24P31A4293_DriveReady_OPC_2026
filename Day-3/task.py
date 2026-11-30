# -*- coding: utf-8 -*-
"""Day3.ipynb

Adapted for Varadaivam Botanical & Ayurvedic Hair Wellness
"""

import os
import csv
from dotenv import load_dotenv
load_dotenv()

try:
    from google.colab import userdata
    os.environ["GEMINI_API_KEY"] = userdata.get("GEMINI_API_KEY")
except Exception:
    pass

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.output_parsers import StrOutputParser

llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    temperature=0.2
)

"""Task-1 : LCEL Declarative Chain & Memory Placeholder"""

BUSINESS_NAME = "Varadaivam Botanical Hair Oil"

SYSTEM_V1 = """ROLE:   You are the friendly assistant for Varadaivam Botanical Hair Oil (varadaivam.com).
FACTS:  Authentic 24-herb cold infusion (Bhringraj, Amla, Brahmi, Hibiscus, Neem, Clove).
        Base oils: wood-cold-pressed virgin coconut and black sesame oils.
        Standards: NABL lab tested, AYUSH compliant, 0% mineral oil/parabens.
        Packs: 100ml (Rs 399), 200ml (Rs 699), 500ml (Rs 1499), free scalp consultation.
RULES:  Never promise miraculous overnight regrowth.
        If the answer isn't in FACTS, say: "I'll check with the Varadaivam Ayurvedic wellness team."
FORMAT: Under 50 words, friendly, English or Telugu matching the user."""

prompt = ChatPromptTemplate.from_messages([
    ("system", SYSTEM_V1),
    MessagesPlaceholder("history"),
    ("human", "{question}"),
])

chain = prompt | llm | StrOutputParser()

history = []
def ask(question: str) -> str:
    answer = chain.invoke({
        "business": BUSINESS_NAME,
        "history": history,
        "question": question,
    })
    history.extend([("human", question), ("ai", answer)])
    return answer

print("--- Multi-Turn Conversation ---")
print(ask("Hi, I'm Rajesh. What herbs are inside Varadaivam?"))
print(ask("What is my name and what did I ask about?"))

"""Task-2 : Automated Regression Testing Suite"""

TEST_CASES = [
    {"question": "Does Varadaivam contain mineral oil or artificial scent?", "must_include": "0%"},
    {"question": "What is the price of the 200ml therapy pack?", "must_include": "699"},
    {"question": "Do you sell chemical bleach for hair?", "must_include": "Varadaivam Ayurvedic wellness team"},
    {"question": "Which herbs help with hair roots?", "must_include": "Bhringraj"},
]

def run_tests(active_chain):
    passed = 0
    print("\n--- Running Evaluation Suite ---")
    for row in TEST_CASES:
        ans = active_chain.invoke({
            "business": BUSINESS_NAME,
            "history": [],
            "question": row["question"]
        })
        ok = row["must_include"].lower() in ans.lower()
        passed += int(ok)
        print(f"[{'PASS' if ok else 'FAIL'}] Q: {row['question']} -> {ans[:65]}")
    rate = passed / len(TEST_CASES)
    print(f"\nResult: {passed}/{len(TEST_CASES)} passed ({rate:.0%})")
    return rate

rate = run_tests(chain)
