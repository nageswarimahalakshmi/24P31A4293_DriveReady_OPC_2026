# Drive Ready – AI Agents | One Person Company (OPC) Initiative

> **Department of Technical Training, Aditya University**  
> *Hands-on Curriculum: Building Production-Grade AI Agents and LLM Applications for One Person Companies (OPC)*  
> *Enterprise Domain: **Varadaivam** (Botanical & Ayurvedic Hair Wellness)*

---

## 📌 Repository Overview

This repository houses the complete practical coursework and implementation artifacts for the **Drive Ready – AI Agents | One Person Company (OPC) Initiative** at **Aditya University (Department of Technical Training)**.

The program guides engineers from foundational LLM mechanics (temperature, prompt engineering, tokenization, grounding, stateless APIs) to building real-world, enterprise-ready AI agents for an autonomous **One Person Company (OPC)**: **Varadaivam** ([varadaivam.com](https://varadaivam.com)), a botanical and Ayurvedic hair wellness enterprise preserving traditional cold-infused slow-cooked herbal formulations, 24-herb infusion philosophy, scalp nourishment, lab-tested purity, AYUSH compliance, and direct customer consultations/orders.

---

## 📂 Repository Structure

```text
.
├── README.md                      # Global repository documentation
│
├── Day-1/
│   ├── README.md                  # Comprehensive documentation for Day 1
│   └── task.py                    # Implementation: Prompting, temperature, tokens & grounding
│
├── Day-2/
│   ├── README.md                  # Comprehensive documentation for Day 2
│   └── task.py                    # Implementation: Few-shot, JSON parsing & memory buffers
│
├── Day-3/
│   ├── README.md                  # Comprehensive documentation for Day 3
│   └── task.py                    # Implementation: LCEL chains, automated testing & agent architecture
│
├── Day-4/
│   ├── README.md                  # Comprehensive documentation for Day 4
│   └── task.py                    # Implementation: Tools, Pydantic, Google Sheets & agent tracing
│
├── Day-5/
│   ├── README.md                  # Comprehensive documentation for Day 5
│   └── task.py                    # Implementation: RAG (SentenceTransformers), LangGraph checkpointing & multi-session agent
│
├── Day-6/
│   ├── README.md                  # Comprehensive documentation for Day 6
│   └── task.py                    # Implementation: Multi-agent routing with LangGraph, specialized sub-agents & streaming
│
├── varadaivam_kb.py               # Standalone 24-herb knowledge base & semantic retrieval engine
├── app.py                         # Production multi-agent LangGraph application
├── test_varadaivam.py             # 6-scenario end-to-end evaluation harness
└── requirements.txt               # Pinned dependencies
```

---

## 🗓️ Curriculum & Day-by-Day Roadmap

| Day | Topic | Highlights & Practical Implementations | Task Implementation | Documentation |
| :--- | :--- | :--- | :--- | :--- |
| **Day 1** | **LLM Foundations & Prompt Engineering** | • Temperature tuning (`0.2` vs `1.2`)<br>• Grounding & hallucination prevention<br>• Statelessness vs. full conversation history<br>• Token efficiency: English vs Telugu<br>• Varadaivam OPC botanical domain adaptation | [`Day-1/task.py`](Day-1/task.py) | [**Day-1 Documentation**](Day-1/README.md) |
| **Day 2** | **Few-Shot, Structured Outputs & State** | • Negative constraint enforcement (90-day cycle vs instant cure)<br>• Few-shot intent classification (`ingredients`, `usage`, `complaint`)<br>• Zero-shot structured JSON extraction<br>• Sliding window buffer comparison | [`Day-2/task.py`](Day-2/task.py) | [**Day-2 Documentation**](Day-2/README.md) |
| **Day 3** | **LCEL, Automated Evaluation & Agents** | • Declarative chains with LCEL (`prompt \| llm \| parser`)<br>• Multi-turn `MessagesPlaceholder` state management<br>• Automated testing harness (`run_tests`) with pass rate reporting<br>• Prompt iteration benchmarking<br>• System architecture: *Plain Code vs Single LLM vs AI Agent* | [`Day-3/task.py`](Day-3/task.py) | [**Day-3 Documentation**](Day-3/README.md) |
| **Day 4** | **Tool Calling, Integrations & Agent Tracing** | • Custom `@tool` definition (`get_pack_pricing`, `is_open`)<br>• Pydantic extraction with `with_structured_output`<br>• External Google Sheets persistence via `gspread`<br>• Autonomous agent tracing (`create_agent`) & validation error recovery | [`Day-4/task.py`](Day-4/task.py) | [**Day-4 Documentation**](Day-4/README.md) |
| **Day 5** | **RAG, LangGraph Checkpointing & Multi-Session Agents** | • Vector knowledge ingestion with `SentenceTransformer('all-MiniLM-L6-v2')`<br>• RAG search tool (`search_varadaivam_kb`) with keyword fallback<br>• LangGraph `InMemorySaver` memory checkpointing<br>• Multi-tenant session isolation (Rajesh vs Priya)<br>• Full regression sign-off suite | [`Day-5/task.py`](Day-5/task.py) | [**Day-5 Documentation**](Day-5/README.md) |
| **Day 6** | **Multi-Agent Routing & Graph Streaming** | • Workflow blueprint & decision diamond design<br>• Intent classification node (`Intent` schema)<br>• Specialized sub-agents (`faq_agent` & `booking_agent`)<br>• LangGraph `StateGraph` with conditional routing<br>• Streaming 6-scenario trace evaluation | [`Day-6/task.py`](Day-6/task.py) | [**Day-6 Documentation**](Day-6/README.md) |

---

## 🛠️ Global Tech Stack & Prerequisites

* **Python:** 3.10+
* **LLM Model:** Google Gemini (`gemini-2.5-flash` / `gemini-3.5-flash-lite`)
* **Frameworks & SDKs:**
  * `langgraph`
  * `langchain` / `langchain-core`
  * `langchain-google-genai`
  * `sentence-transformers` & `numpy`
  * `pydantic`
  * `gspread` & `google-auth`

### Installation

```bash
pip install -q langgraph langchain langchain-core langchain-google-genai pydantic gspread google-auth sentence-transformers numpy python-dotenv
```

### Environment Variable Setup

Set your Gemini API key in `.env` or your terminal:

```bash
# On Windows (PowerShell):
$env:GEMINI_API_KEY="your-gemini-api-key"
```

---

## 🌿 The OPC Enterprise Context: Varadaivam

Throughout this repository, all tasks apply real-world enterprise engineering principles to build AI capabilities for **Varadaivam** ([varadaivam.com](https://varadaivam.com)):

* **Domain Facts:**
  * **24 Herbs Formulation:** Bhringraj, Amla, Brahmi, Hibiscus, Neem, Fenugreek (Methi), Clove, Shikakai, Jatamansi, Mulethi, Kalonji, etc.
  * **Base Oils:** Wood-cold-pressed virgin coconut and unrefined black sesame oil.
  * **Quality Standards:** NABL accredited laboratory heavy-metal tested, AYUSH compliant, 0% mineral oil/parabens guarantee.
  * **Packs & Services:** 100ml trial (Rs 399), 200ml regular therapy (Rs 699), 500ml family wellness (Rs 1499), and free personalized Ayurvedic scalp consultation.
* **Agent Capabilities:**
  * Deterministic pricing and consultation slot booking.
  * Guardrails declining unverified claims (*"I'll check with the Varadaivam Ayurvedic wellness team"*).
  * Seamless bilingual engagement in English and Telugu.
  * Complete multi-turn context retention via `InMemorySaver`.

---

## 🚀 Running the Tasks

1. **Run Any Specific Day:**
   ```bash
   cd Day-6
   python task.py
   ```

2. **Run the Complete Multi-Agent Evaluation Suite:**
   ```bash
   python test_varadaivam.py
   ```

---

## 📜 Acknowledgements

Developed as part of the **Drive Ready – AI Agents | One Person Company (OPC) Initiative** at **Aditya University – Department of Technical Training**.
