# Day 6: Multi-Agent Routing with LangGraph, Specialized Sub-Agents & Conditional Graph Streaming

> **Drive Ready – AI Agents | One Person Company (OPC) Initiative**  
> *Department of Technical Training, Aditya University*  
> *Enterprise Adaptation: Varadaivam Botanical & Ayurvedic Hair Wellness*

---

## Overview

Day 6 advances agent architecture from a single monolithic agent to a modular, multi-agent hierarchical graph built with **LangGraph**. The system employs a structured intent classifier node that inspects incoming user queries and conditionally routes execution across specialized sub-agents: a dedicated **FAQ Sub-Agent** (equipped with vector embeddings and research tools), a transactional **Booking & Order Sub-Agent** (equipped with pricing and Google Sheets logging tools), and a deterministic **Greeting/Fallback Node** for out-of-domain inquiries.

---

## Tasks Covered

### Task 1: Draw First (Workflow Blueprint & Decision Diamond)
- Sketched the multi-agent routing workflow before coding, marking every routing decision as a diamond (`<>`) and mapping each node from `START` to `END`:
  ```text
                         [ START ]
                             │
                             ▼
                      [  classify  ]
                             │
                             ▼
                     ◇ route(intent) ◇
               ┌─────────────┼─────────────┐
               │ "booking"   │ "faq"       │ "other"
               ▼             ▼             ▼
        [ booking_node ] [ faq_node ] [ other_node ]
               │             │             │
               └─────────────┼─────────────┘
                             │
                             ▼
                          [ END ]
  ```

### Task 2: Shared Graph State & Structured Intent Classifier
* **Shared State (`VaradaivamState` TypedDict):**
  ```python
  class VaradaivamState(TypedDict):
      message: str
      intent: str
      reply: str
  ```
* **Intent Schema (`Intent` Pydantic Model):**
  Constrains intent classification via `Literal["booking", "faq", "other"]`:
  * `booking`: Requests to book an Ayurvedic scalp consultation or order bottle packs.
  * `faq`: Questions about 24 botanical ingredients, hair fall/dandruff benefits, application instructions, NABL lab testing, or desk hours.
  * `other`: Salutations, greetings, or out-of-domain queries.
* **Classifier:** Built using `llm.with_structured_output(Intent)`.

### Task 3: Specialized Sub-Agents & LangGraph Conditional Router
* **Domain Tools & External Services:**
  * `search_varadaivam_kb(question)`: Semantic similarity retrieval over core Varadaivam facts.
  * `get_access_fee(item, qty)`: Computes order costs (`100ml pack`: Rs 399, `200ml pack`: Rs 699, `500ml pack`: Rs 1499, `scalp consultation`: Rs 0).
  * `is_open(day)`: Returns consultation desk hours across days of the week.
  * `log_booking(name, item, qty, date, language)`: Validates inputs with `VaradaivamBooking` Pydantic model and appends confirmed bookings to Google Sheets via `gspread`.
* **Sub-Agents:**
  * **FAQ Sub-Agent (`faq_agent`):** Specialized for informational queries with tools `[search_varadaivam_kb, get_access_fee, is_open]`.
  * **Booking Sub-Agent (`booking_agent`):** Specialized for transactional bookings with tools `[get_access_fee, log_booking]`.
* **StateGraph Construction:**
  * Nodes: `classify`, `faq`, `booking`, `other`.
  * Flow: `START` $\rightarrow$ `classify` $\rightarrow$ conditional edge (`route`) $\rightarrow$ (`faq` | `booking` | `other`) $\rightarrow$ `END`.

### Task 4: Graph Topology Visualization
* Rendered compiled state graph topology confirming linear intake to `classify`, conditional branching to three handler nodes, and direct termination to `END`.

### Task 5: Embedding Retrieval & Multi-Agent Streaming Evaluation
* **Semantic Embeddings:** Vector representation computed using `SentenceTransformer("all-MiniLM-L6-v2")` with dot-product cosine similarity ranking, with a lexical word-overlap fallback.
* **Stream Evaluation across 6 Distinct User Scenarios (`graph.stream`):**
  1. **Formulation & Purity Query:**
     * *User:* `"What herbs are inside Varadaivam oil, and does it contain mineral oil or Clove for dandruff?"`
     * *Trace:* `classify` $\rightarrow$ `intent: faq` $\rightarrow$ `faq_agent` retrieved botanical formulation $\rightarrow$ Confirmed Clove eugenol antifungal benefits and 0% mineral oil guarantee.
  2. **Direct Booking Reservation:**
     * *User:* `"I am Rajesh, book 2 200ml pack bottles for 24 Dec in English"`
     * *Trace:* `classify` $\rightarrow$ `intent: booking` $\rightarrow$ `booking_agent` called `log_booking` $\rightarrow$ Saved to Google Sheets, confirmed Rs 1398 total.
  3. **Greeting:**
     * *User:* `"Good morning! Namaste."`
     * *Trace:* `classify` $\rightarrow$ `intent: other` $\rightarrow$ `other` node responded with a welcoming overview of Varadaivam Ayurvedic Hair Wellness.
  4. **Domain Factual & Quality Inquiry:**
     * *User:* `"Is Varadaivam tested for heavy metals by an accredited lab, and what is its shelf life?"`
     * *Trace:* `classify` $\rightarrow$ `intent: faq` $\rightarrow$ `faq_agent` returned NABL accredited lab batch testing reports and 24-month shelf life.
  5. **Borderline Intent Disambiguation:**
     * *User:* `"I want to know if 2 packs for scalp consultation are possible tomorrow"`
     * *Trace:* `classify` $\rightarrow$ `intent: booking` $\rightarrow$ `booking_agent` confirmed complimentary consultation availability and guided the user to reserve an appointment slot.
  6. **Bilingual Telugu Inquiry:**
     * *User:* `"Varadaivam hair oil vadithe juttu raaladam thagguthunda? Ee oil gurinchi cheppandi"`
     * *Trace:* `classify` $\rightarrow$ `intent: faq` $\rightarrow$ `faq_agent` synthesized a response in fluent Telugu detailing hair root nourishment and herbal benefits.

---

## Tech Stack & Setup

```bash
pip install -q langgraph langchain langchain-core langchain-google-genai pydantic gspread google-auth sentence-transformers numpy
```

---

## How to Run

```bash
cd Day-6
python task.py
```
