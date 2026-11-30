# -*- coding: utf-8 -*-
"""Day5.ipynb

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

"""Task-1 : Knowledge Retrieval & Embeddings"""

import numpy as np

VARADAIVAM_FACTS = {
    "overview":       "Varadaivam is an institutional botanical hair wellness brand formulating traditional slow-cooked hair oils.",
    "herbs_24":       "Varadaivam contains 24 cold-infused herbs including Bhringraj, Amla, Brahmi, Hibiscus, Neem, Clove, and Fenugreek.",
    "base_oils":      "Base oils are wood-cold-pressed virgin coconut oil and unrefined black sesame oil rich in fatty acids.",
    "bhringraj":      "Bhringraj stimulates scalp microcirculation, extends anagen growth phase, and delays premature greying.",
    "clove_neem":     "Clove and Neem provide antifungal eugenol and azadirachtin compounds that eradicate dandruff flakes.",
    "usage":          "Apply 8-12 ml with circular fingertip massage (Shiroabhyanga) 2-3 times weekly for 90 days.",
    "overnight":      "Leave overnight for dry scalp and root nourishment; apply 45 mins prior to wash for oily scalp.",
    "quality_nabl":   "Every batch is tested by an accredited NABL lab for heavy metals and pesticides with zero tolerance.",
    "compliance":     "Manufactured in an AYUSH-licensed and GMP-certified facility with zero mineral oil, parabens, or silicones.",
    "shelf_life":     "Certified shelf life is 24 months from the manufacturing date.",
    "pricing_100ml":  "The 100ml trial pack costs Rs 399.",
    "pricing_200ml":  "The 200ml regular therapy pack costs Rs 699.",
    "pricing_500ml":  "The 500ml family wellness pack costs Rs 1499.",
    "consultation":   "Personalized 1-on-1 Ayurvedic hair & scalp consultation is completely free of charge.",
    "hours":          "Consultation desk operates Monday through Saturday 9:00 AM to 7:00 PM; closed Sundays.",
    "bilingual":      "Varadaivam AI assistant natively supports queries in English and Telugu.",
    "fallback_rule":  "If an inquiry falls outside verified Varadaivam facts, reply: I'll check with the Varadaivam Ayurvedic wellness team."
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

print(f"Loaded {len(_fact_docs)} Varadaivam facts.")
print("Retrieval test:", _retrieve_top_k("Does it contain Clove for dandruff?")[0])

"""Task-2 : Search Tool & Checkpointed Agent"""

from langchain.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.checkpoint.memory import InMemorySaver
from langchain.agents import create_agent

llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    temperature=0.2,
    max_retries=3
)

@tool
def search_varadaivam_kb(question: str) -> str:
    """Search Varadaivam 24-herb formulation, usage routines, NABL lab tests, and clean-beauty policies."""
    return "\n".join(_retrieve_top_k(question, k=3))

SYSTEM = """ROLE:   You are the friendly Ayurvedic assistant for Varadaivam Hair Oil (varadaivam.com).
RULES:  Use search_varadaivam_kb for all formulation, ingredient, usage, and quality questions.
        If an answer is not found, reply: "I'll check with the Varadaivam Ayurvedic wellness team."
FORMAT: Under 60 words, friendly, English or Telugu matching the user."""

agent = create_agent(
    model=llm,
    tools=[search_varadaivam_kb],
    system_prompt=SYSTEM,
    checkpointer=InMemorySaver()
)

def chat(thread_id: str, text: str) -> str:
    config = {"configurable": {"thread_id": thread_id}}
    res = agent.invoke({"messages": [{"role": "user", "content": text}]}, config)
    raw = res["messages"][-1].content
    if isinstance(raw, list) and len(raw) > 0 and isinstance(raw[0], dict) and "text" in raw[0]:
        return raw[0]["text"]
    return str(raw)

print("\n--- Thread 1: Rajesh (Dry scalp inquiry) ---")
print("Turn 1:", chat("rajesh_thread", "Hi, I am Rajesh. Can I leave the oil overnight for dry scalp?"))
print("Turn 2:", chat("rajesh_thread", "What is my name and what scalp issue did I mention?"))

print("\n--- Thread 2: Priya (Isolated thread) ---")
print("Turn 1:", chat("priya_thread", "Hello, does Varadaivam contain any mineral oil or parabens?"))
print("Turn 2:", chat("priya_thread", "Do you know who Rajesh is?"))
