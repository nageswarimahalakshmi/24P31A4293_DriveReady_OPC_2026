# Day 8: Supervisor Multi-Agent Team, Role Cards, Persistent RAG & Recursion Guardrails

> **Drive Ready – AI Agents | One Person Company (OPC) Initiative**  
> *Department of Technical Training, Aditya University*  
> *Enterprise Adaptation: Varadaivam Botanical & Ayurvedic Hair Wellness*

---

## Overview

Day 8 scales the **Varadaivam Botanical & Ayurvedic Hair Wellness** OPC assistant into a **Supervisor-coordinated multi-agent team** built with **LangGraph**. Instead of fixed linear edges, a central `supervisor` node dynamically routes requests across specialized worker nodes (`botanical_marketing`, `ayurvedic_support`, and `opc_operations`) defined by explicit [ROLE_CARDS.md](ROLE_CARDS.md) contracts, backed by persistent ChromaDB FAQ retrieval, human-in-the-loop (`interrupt()`) founder approval, structured logging (`team.log`), and `GraphRecursionError` safeguards.

---

## Tasks Covered

### Task 1: Project Architecture & Role Contracts (`ROLE_CARDS.md`)
* **Directory Structure:**
  ```text
  24P31A4293_DriveReady_OPC_2026/
  ├── .env                         # Local API secret (GEMINI_API_KEY) — gitignored
  ├── .gitignore                   # Excludes .env, .venv/, __pycache__/, data/, team.log
  └── Day-8/
      ├── README.md                # Day 8 project documentation
      ├── ROLE_CARDS.md            # Explicit job, tool, read/write & guardrail contracts
      ├── app.py                   # Interactive CLI, logging setup & HITL resume loop
      ├── team.py                  # Supervisor StateGraph, TeamState & routing edges
      ├── agents.py                # Worker nodes, Inquiry schemas & owner_approval
      ├── tools.py                 # LLM client, TIERS, persistent ChromaDB & CSV logger
      ├── team.log                 # Runtime execution trace log — gitignored
      ├── __pycache__/             # Compiled bytecode — gitignored
      └── data/
          ├── chroma/              # Persistent ChromaDB vector store — gitignored
          └── inquiries.csv        # Founder-approved inquiry log — gitignored
  ```
* **Role Split (`ROLE_CARDS.md`):**
  * **`botanical_marketing`:** Drafts 24-herb highlights and seasonal Ayurvedic hair-care posts for founder review (no tools; never invents lab numbers, cure guarantees, or prices).
  * **`ayurvedic_support`:** Answers FAQs using `get_pack_fee`, `check_desk_status`, and `search_varadaivam_faq` and collects complete customer order/consultation inquiries without writing to disk.
  * **`opc_operations`:** Saves only founder-approved inquiries to `data/inquiries.csv` via `save_inquiry` and issues official confirmation receipts.

### Task 2: Persistent RAG, Domain Tools & CSV Persistence (`tools.py`)
* **LLM Setup:** Loads `.env` with `load_dotenv()` and initializes `ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0)`.
* **Persistent Vector FAQ Store:** Initializes `chromadb.PersistentClient(path="data/chroma")` with collection `varadaivam_faq` and upserts 6 core facts (`f1`–`f6`) covering the 24 botanical herbs, 72-hour *Taila Paka Vidhi* slow infusion, Shiroabhyanga usage routines, 90-day follicular cycle disclaimers, NABL/AYUSH/GMP compliance with 0% mineral oil, and express pan-India delivery.
* **Domain Tools (`@tool`) & Pricing (`TIERS`):**
  * `get_pack_fee(tier)`: Returns prices for `"100ml trial pack"` (`Rs 399`), `"200ml therapy pack"` (`Rs 699`), and `"500ml family pack"` (`Rs 1499`).
  * `check_desk_status()`: Reports `varadaivam.com` 24/7 order portal availability and live consultation hours (`9 AM - 7 PM IST`, Mon–Sat).
  * `search_varadaivam_faq(query)`: Queries top-2 matching facts from the persistent ChromaDB `varadaivam_faq` collection.
  * `save_inquiry(inquiry)`: Ensures `data/` exists and appends approved rows to `data/inquiries.csv` (`name,tier,packs,date,consultation,total`).

### Task 3: Specialized Workers & Structured Validation (`agents.py`)
* **Pydantic Schemas:**
  * `Inquiry`: `name`, `tier` (`Literal["100ml trial pack", "200ml therapy pack", "500ml family pack"]`), `packs` (`ge=1`), `date`, and `consultation: bool`.
  * `InquiryCheck`: `complete: bool` and `inquiry: Optional[Inquiry]` populated only when all 5 required details are provided or inferable.
* **Worker Nodes:**
  * `ayurvedic_support`: Runs `support_agent = create_agent(...)` with the 3 domain tools, validates completeness via `checker = llm.with_structured_output(InquiryCheck)`, computes `total = TIERS[inq["tier"]] * inq["packs"]`, and appends `"ayurvedic_support"` to `done`.
  * `botanical_marketing`: Generates a founder-review promo post under 40 words without inventing prices, lab figures, or cure claims.
  * `owner_approval`: Pauses execution with `interrupt({"question": "Approve this inquiry?", "inquiry": state["inquiry"]})` and sets `approved` from `"yes"` / `"y"`.
  * `opc_operations` & `decline`: `opc_operations` saves the record via `save_inquiry(inq)` and formats the `CONFIRMATION · Varadaivam Botanical Hair Wellness OPC` receipt; `decline` returns a polite fallback reply without writing to disk.

### Task 4: Supervisor StateGraph & Loop Prevention (`team.py`)
* **Shared State (`TeamState`):** Tracks `message`, `reply`, `inquiry`, `approved`, `receipt`, `post`, `done`, and `next` with explicit single-writer ownership documented per field.
* **Supervisor Routing (`supervisor` + `Decision`):**
  * Deterministic short-circuit guards prevent infinite loops (`"approved" in state` $\rightarrow$ `FINISH`, `"botanical_marketing" in done` $\rightarrow$ `FINISH`, `"ayurvedic_support" in done and not state.get("inquiry")` $\rightarrow$ `FINISH`).
  * Otherwise invokes `decider = llm.with_structured_output(Decision)` with `SUPERVISOR_PROMPT` to select `"botanical_marketing"`, `"ayurvedic_support"`, `"opc_operations"`, or `"FINISH"`.
* **Graph Topology:**
  ```text
  [ START ] ──▶ [ supervisor ] ──▶ ◇ route(next) ◇
                     ▲        ┌──────┼────────┬──────────┐
                     │        ▼      ▼        ▼          ▼
                     │  [ayurvedic] [mktg] [owner_approval] [ END ]
                     │     │         │        │
                     │     │         │   ◇ after_approval ◇
                     │     │         │    ┌───┴───┐
                     │     │         │    ▼       ▼
                     │     │         │ [opc_ops] [decline]
                     │     │         │    │       │
                     └─────┴─────────┴────┴───────┘
  ```
  Compiled with `InMemorySaver()` checkpointer to support `interrupt()` and `Command(resume=...)`.

### Task 5: CLI Runner, Observability & Safeguards (`app.py`, `team.log`, `data/inquiries.csv`)
* **CLI & Logging (`app.py`):**
  * Configures dual logging (`team.log` file + console stream) via `logging.basicConfig`.
  * Prompts for customer messages (or `Owner:` prompts for founder posts), creates a fresh `thread_id` per run with `recursion_limit: 15`, handles `__interrupt__` (`OWNER, approve? ...`), and catches `GraphRecursionError` gracefully.
* **Expected Execution Traces (`team.log` & `data/inquiries.csv`):**
  * **FAQ Inquiry:** `supervisor -> ayurvedic_support (inquiry=None) -> supervisor -> FINISH`.
  * **Approved Order:** Ravi (`2 x 200ml therapy pack`, `24 Dec`, `consultation=True`, `Rs 1398`) routes `ayurvedic_support -> opc_operations -> owner_approval (approved=True) -> opc_operations` and records in `data/inquiries.csv`.
  * **Declined Order:** Priya (`1 x 100ml trial pack`, `28 Dec`, `consultation=False`, `Rs 399`) pauses at `owner_approval (approved=False)` $\rightarrow$ `decline` $\rightarrow$ `FINISH` without writing to CSV.
  * **Owner Marketing Post:** `Owner:` message routes directly to `botanical_marketing` $\rightarrow$ drafted post $\rightarrow$ `FINISH`.

---

## Tech Stack & Setup

### Required Libraries
```bash
pip install -q langgraph langchain langchain-google-genai chromadb pydantic python-dotenv typing-extensions
```

### Environment Variable Setup
Ensure `.env` at the repository root (excluded by `.gitignore`) contains:
```env
GEMINI_API_KEY=your-gemini-api-key
```

---

## How to Run

### Windows PowerShell (Local Virtual Environment)
```powershell
# From the repository root
.\.venv\Scripts\Activate.ps1

# Navigate to Day-8 and launch the multi-agent team CLI
cd Day-8
python app.py
```
* Prefix prompts with `Owner:` to test `botanical_marketing` drafts, or enter customer questions and pack orders to test `ayurvedic_support`, `owner_approval`, and `opc_operations`.

---

## Key Observations & Learnings

1. **Role Cards Prevent Agent Drift:** Documenting explicit reads, writes, tools, and "Never" rules in `ROLE_CARDS.md` keeps each worker focused and prevents overlapping responsibilities.
2. **Hybrid Deterministic + LLM Supervision:** Combining an LLM `Decision` router with deterministic `supervisor` short-circuit checks (`"approved" in state`, `"botanical_marketing" in done`) eliminates redundant LLM hops and prevents infinite supervisor-worker cycles.
3. **Recursion Limits as Safety Nets:** Setting `recursion_limit: 15` and catching `GraphRecursionError` in `app.py` guarantees graceful degradation if routing logic ever loops unexpectedly.
4. **Persistent Vector Storage:** Using `chromadb.PersistentClient(path="data/chroma")` preserves the FAQ index on disk across CLI restarts rather than rebuilding embeddings on every run.
