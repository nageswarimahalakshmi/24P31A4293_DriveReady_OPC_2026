# Day 7: Human-in-the-Loop (HITL) Approval, Role-Split Graph & Local CLI Deployment

> **Drive Ready – AI Agents | One Person Company (OPC) Initiative**  
> *Department of Technical Training, Aditya University*  
> *Enterprise Adaptation: Varadaivam Botanical & Ayurvedic Hair Wellness*

---

## Overview

Day 7 transitions from single-script experiments to a modular, production-structured Python application (`app.py`, `graph.py`, `schemas.py`, `tools.py`) for **Varadaivam Botanical & Ayurvedic Hair Wellness**. It implements a role-split **LangGraph** workflow with **Human-in-the-Loop (HITL)** founder approval via `interrupt()` and `Command(resume=...)`, ensuring structured customer inquiries and bottle orders are validated and priced before pausing for human sign-off and persisting approved records to `data/varadaivam_inquiries.csv`.

---

## Tasks Covered

### Task 1: Project Setup, Secrets & GitHub Verification
* **Project Structure:**
  ```text
  24P31A4293_DriveReady_OPC_2026/
  ├── .env                         # Local API secret (GEMINI_API_KEY) — gitignored
  ├── .gitignore                   # Excludes secrets, virtualenvs, cache, and runtime data
  ├── .venv/                       # Local Python virtual environment — gitignored
  └── Day-7/
      ├── README.md                # Day 7 project documentation
      ├── app.py                   # Interactive CLI runner & HITL interrupt/resume loop
      ├── graph.py                 # LangGraph StateGraph, nodes, and InMemorySaver checkpointer
      ├── schemas.py               # Pydantic VaradaivamInquiry hand-off schema & VaradaivamState TypedDict
      ├── tools.py                 # LLM client, VARADAIVAM_TIERS pricing & CSV persistence helper
      ├── __pycache__/             # Compiled Python bytecode — gitignored
      └── data/
          └── varadaivam_inquiries.csv  # Founder-approved inquiry log — gitignored
  ```
* **Secrets & `.gitignore` Hygiene:** `.gitignore` excludes `.env`, `.venv/`, `__pycache__/`, `*.pyc`, `data/`, and `credentials.json`. Verification confirms `.env` (containing `GEMINI_API_KEY`) is never committed or pushed to GitHub.

### Task 2: Agent Role Split
* **Intake & Wellness Support (`intake_support`):** Talks to customers and wellness seekers to extract and validate structured inquiry details and calculate pack totals without writing to disk.
* **OPC Operations (`opc_operations`):** Records only founder-approved inquiries into `data/varadaivam_inquiries.csv` and returns the official confirmation.

### Task 3: Hand-Off Schema (`schemas.py`)
* **`VaradaivamInquiry` (Pydantic `BaseModel`):**
  * `name: Optional[str] = None` — Full name **only** if explicitly stated by the user; otherwise `None`.
  * `email: Optional[str] = None` — Contact email **only** if explicitly stated by the user; otherwise `None`.
  * `category: Literal["scalp_consultation", "trial_pack_100ml", "therapy_pack_200ml", "family_pack_500ml"]` — Type of Varadaivam request.
  * `topic: str` — Hair concern, botanical herb question, or order notes.
  * `quantity: int = Field(default=1, ge=1)` — Number of bottles or consultation slots.
  * `language: Literal["English", "Telugu"] = "English"` — Preferred language.
* **`VaradaivamState` (`TypedDict`, `total=False`):**
  * Shared state fields: `message: str`, `inquiry: dict`, `approved: bool`, and `reply: str`.

### Task 4: Tools, Pricing & Human-in-the-Loop Graph (`tools.py` & `graph.py`)
* **Tools & Tier Pricing (`tools.py`):**
  * Loads `.env` via `load_dotenv()` and initializes `ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0.2, max_retries=3)`.
  * `VARADAIVAM_TIERS`: `scalp_consultation` (`Rs 0`), `trial_pack_100ml` (`Rs 399`), `therapy_pack_200ml` (`Rs 699`), `family_pack_500ml` (`Rs 1499`).
  * `save_inquiry(inquiry, path="data/varadaivam_inquiries.csv")`: Creates `data/` if needed and appends approved rows with headers `["name", "email", "category", "topic", "quantity", "language", "total_inr"]`.
* **HITL StateGraph (`graph.py`):**
  ```text
  [ START ] ──▶ [ intake_support ] ──▶ [ owner_approval (interrupt) ]
                                                   │
                                      ◇ after_approval(approved) ◇
                                       ┌───────────┴───────────┐
                                (True) ▼                       ▼ (False)
                              [ opc_operations ]           [ decline ]
                                       │                       │
                                       └───────────┬───────────┘
                                                   ▼
                                                [ END ]
  ```
  * `intake_support` extracts `VaradaivamInquiry`, raises `ValueError` if `name` or `email` is missing, and computes `total_inr` (`unit_fee` for `scalp_consultation`, or `unit_fee * quantity` for bottle packs).
  * `owner_approval` pauses via `interrupt({"question": "Approve this Varadaivam record?", "inquiry": state["inquiry"]})` and sets `approved` from `"yes"` / `"y"`.
  * Compiled with `InMemorySaver()` so suspended threads can resume via `Command(resume=...)`.

### Task 5: Interactive CLI Runner (`app.py`), Verified Output & Side-Effect Isolation
* **CLI Runner (`app.py`):**
  * Loops on `Customer / Wellness Seeker (or 'quit'): `, generates a unique `thread_id` per message (`str(uuid.uuid4())`), and invokes `graph.invoke({"message": msg}, config)`.
  * On `"__interrupt__"`, prints `[FOUNDER APPROVAL]` with `name`, `email`, `category`, `topic`, `quantity`, `language`, and `total_inr`, asks `Approve? (yes / no): `, and resumes via `graph.invoke(Command(resume=answer), config)`.
  * Catches validation errors (such as missing `name` or `email`) and prompts for the required fields.
* **Verified Output Format (`data/varadaivam_inquiries.csv`):**
  ```csv
  name,email,category,topic,quantity,language,total_inr
  Ananya,ananya@example.com,therapy_pack_200ml,Hair thinning & dry scalp,2,English,1398
  ```
* **HITL Safety Principle (Side Effects After `interrupt()`):**
  * Placing `save_inquiry` before `interrupt()` causes duplicate writes when `Command(resume=...)` replays the interrupted node from line 1. Keeping `save_inquiry` strictly inside `opc_operations` after the `after_approval` conditional edge guarantees records are written once and only after founder sign-off.

---

## Tech Stack & Setup

### Required Libraries
```bash
pip install -q langgraph langchain-google-genai python-dotenv pydantic typing-extensions
```

### Environment Variable Setup
Create a `.env` file at the repository root (excluded by `.gitignore`) containing your Gemini API key:
```env
GEMINI_API_KEY=your-gemini-api-key
```
`tools.py` automatically loads it at startup via `load_dotenv()`.

---

## How to Run

### Windows PowerShell (Local Virtual Environment)
```powershell
# From the repository root
py -m venv .venv
.\.venv\Scripts\Activate.ps1

# Install dependencies
python -m pip install -r requirements.txt

# Run the Day-7 interactive CLI
cd Day-7
python app.py
```

---

## Key Observations & Learnings

1. **Never Place Side Effects Before `interrupt()`:** LangGraph replays the interrupted node from its first line upon `Command(resume=...)`. Any file write, database insert, or API mutation placed above `interrupt()` executes twice—and runs once before human approval is even granted.
2. **Role Separation Enforces Safety:** Keeping `intake_support` strictly read-only/computational and isolating disk persistence inside `opc_operations` guarantees unapproved or declined inquiries never touch `data/varadaivam_inquiries.csv`.
3. **Checkpointer Dependency for HITL:** `InMemorySaver()` (or a persistent checkpointer) is mandatory when compiling a graph with `interrupt()` so thread state survives across pause and resume invocations.
4. **Anti-Hallucination Schema Guardrails:** Setting `name` and `email` to `Optional[str] = None` in `VaradaivamInquiry` with explicit extraction rules prevents the LLM from inventing placeholder contact details.
