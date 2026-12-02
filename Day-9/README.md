# Day 9: Telegram Bot Interface, Google Sheets Persistence, Email Alerts & Graceful Fallbacks

> **Drive Ready – AI Agents | One Person Company (OPC) Initiative**  
> *Department of Technical Training, Aditya University*  
> *Enterprise Adaptation: Varadaivam Botanical & Ayurvedic Hair Wellness*

---

## Overview

Day 9 upgrades the **Varadaivam Botanical & Ayurvedic Hair Wellness** supervisor multi-agent team from a local CLI into an asynchronous **Telegram Bot** (`bot.py`) with inline owner approval buttons (`OWNER_CHAT_ID`), **Google Sheets** persistence with automatic local CSV fallback, and **Gmail SMTP** confirmation alerts.

---

## Tasks Covered

### Task 1: Baseline Channel & Spoofing Verification
All five end-to-end channel checks across Telegram, Google Sheets, and Gmail follow this architecture:
1. **Customer FAQ / Desk-Status Query (No Order):** Customer asks about the 24 botanical herbs, usage routines, or consultation desk hours; `ayurvedic_support` answers directly (`inquiry=None`) without triggering founder approval, Sheet writes, or emails.
2. **Approved Customer Order (Inline Owner Button):** Customer submits a complete bottle order; the bot sends an inline **Approve / Decline** card to `OWNER_CHAT_ID`, and upon approval persists the order to Google Sheets and sends a Gmail confirmation receipt.
3. **Declined Customer Order:** Customer submits an order that the founder declines via the inline button; the bot notifies the customer politely with no Google Sheet row written and no confirmation email sent.
4. **Verified Owner Promotional / Marketing Request:** A message sent from `OWNER_CHAT_ID` requesting a promotional post routes cleanly to `botanical_marketing` for draft generation.
5. **Customer `"Owner:"` Prefix Spoof Attempt:** A customer prefixes their message with `"Owner:"` to impersonate the founder; `on_message` strips the untrusted text prefix and handles the message strictly as a regular customer without owner privileges.

### Task 2: Varadaivam Telegram Bot, Google Sheet, App Password & Day 8 Team Integration
* **Bot, Sheet & Email Setup:**
  * Configured the Varadaivam Telegram bot via `@BotFather` (`TELEGRAM_BOT_TOKEN`) and verified `OWNER_CHAT_ID` using `/myid`.
  * Configured the Varadaivam Google Sheet (`SHEET_ID`), shared with the Google service account email in `Day-9/credentials.json`, with headings: `Name | Tier | Packs | Date | Consultation | Total`.
  * Configured Gmail SMTP (`smtp.gmail.com:465`) using a Google App Password (`GMAIL_ADDRESS`, `GMAIL_APP_PASSWORD`, `OWNER_EMAIL`).
* **Day 8 Team & Async Channel Integration (`bot.py`, `team.py`, `agents.py`, `tools.py`):**
  * Connected the Day 8 supervisor graph (`team.py`) inside `bot.py` via `asyncio.to_thread(run_team, ...)` with `recursion_limit: 15` and `GraphRecursionError` handling so blocking LLM/RAG/Sheets calls never stall Telegram polling.
  * Enforced anti-spoofing guards in `on_message` (stripping customer-typed `"owner:"` prefixes and prepending `"Owner: "` only when `chat_id == OWNER_CHAT_ID`) and in `on_button` (`query.from_user.id == OWNER_CHAT_ID`).
  * Updated `opc_operations` in `agents.py` to persist approved inquiries via `save_inquiry(inq)` (`[name, tier, packs, date, consultation, total]`) and send confirmation receipts via `send_email(...)`.
* **Directory Structure:**
  ```text
  24P31A4293_DriveReady_OPC_2026/
  ├── .env                         # GEMINI_API_KEY, TELEGRAM_BOT_TOKEN, OWNER_CHAT_ID, SHEET_ID, Gmail creds — gitignored
  ├── .gitignore                   # Excludes .env, .venv/, __pycache__/, data/, credentials.json, team.log
  └── Day-9/
      ├── README.md                # Day 9 project documentation
      ├── ROLE_CARDS.md            # Team role contracts (botanical_marketing, ayurvedic_support, opc_operations)
      ├── bot.py                   # Async Telegram bot, /start, /myid, /tiers, inline HITL buttons & anti-spoofing
      ├── team.py                  # Supervisor StateGraph, TeamState & routing edges
      ├── agents.py                # Worker nodes, Inquiry schemas & Gmail receipt dispatch
      ├── tools.py                 # Persistent ChromaDB RAG, Google Sheets + CSV fallback & SMTP email
      ├── credentials.json         # Google service account key — gitignored
      ├── team.log                 # Runtime Telegram & graph trace log — gitignored
      ├── __pycache__/             # Compiled Python bytecode — gitignored
      └── data/
          ├── chroma/              # Persistent ChromaDB vector store — gitignored
          └── inquiries.csv        # Fallback CSV inquiry log — gitignored
  ```
* **Expected `team.log` Traces:**
  * **Customer FAQ:** `telegram: new request from customer` $\rightarrow$ `supervisor -> ayurvedic_support (inquiry=None) -> supervisor -> FINISH`.
  * **Approved Inquiry (`Ravi`):** `Ravi` (`2 x 200ml therapy pack`, `24 Dec`, `consultation=True`, `Rs 1398`) $\rightarrow$ `owner_approval (approved=True)` $\rightarrow$ `sheets: row added for Ravi` $\rightarrow$ `gmail: sent 'Varadaivam Confirmation: Ravi · Rs 1398'` $\rightarrow$ `supervisor -> FINISH`.
  * **Declined Inquiry (`Priya`):** `Priya` (`1 x 100ml trial pack`, `28 Dec`, `consultation=False`, `Rs 399`) $\rightarrow$ `owner_approval (approved=False)` $\rightarrow$ `decline: founder declined` $\rightarrow$ `supervisor -> FINISH` (no Sheet/CSV write or email).
  * **Verified Owner Marketing Draft:** `telegram: new request from owner` $\rightarrow$ `supervisor -> botanical_marketing` $\rightarrow$ `draft post written` $\rightarrow$ `supervisor -> FINISH`.

### Task 3: Graceful Google Sheets Failure & CSV Fallback (`save_inquiry_csv`)
* **Resilient Persistence (`tools.py`):** If Google Sheets raises an authentication/permission error (e.g., `403` when a sheet is unshared) or `credentials.json` is absent, `save_inquiry` catches the exception, logs `"Sheets failed; saved to CSV instead"`, writes the record to `data/inquiries.csv`, and continues sending the Gmail confirmation receipt so no customer order is ever lost.
* **CSV Output Format (`data/inquiries.csv`):**
  ```csv
  name,tier,packs,date,consultation,total
  Ravi,200ml therapy pack,2,24 Dec,True,1398
  ```

### Task 4: Extra Feature — `/tiers` Pricing Menu Command
* Added the `/tiers` command handler in `bot.py` (alongside `/start` and `/myid`) via `CommandHandler("tiers", tiers)` so customers can view Varadaivam pack pricing directly in Telegram without an LLM call:
  * `100ml Trial Pack: Rs 399`
  * `200ml Therapy Pack: Rs 699`
  * `500ml Family Pack: Rs 1499`
  * `1-on-1 Scalp Consultation: Free`

### Task 5: GitHub Push & Secrets Hygiene Verification
* Confirmed `.gitignore` excludes `.env`, `credentials.json`, and `team.log` alongside `.venv/`, `data/`, and `__pycache__/`, ensuring no API keys, bot tokens, app passwords, or runtime logs are ever committed or exposed.

---

## Tech Stack & Setup

### Required Libraries
```bash
pip install -q python-telegram-bot langgraph langchain langchain-google-genai chromadb gspread pydantic python-dotenv typing-extensions
```

### Environment Variables & Credentials
Configure the following keys in `.env` at the repository root (excluded by `.gitignore`) and place your Google service account key file at `Day-9/credentials.json` (also gitignored):
```env
GEMINI_API_KEY=your-gemini-api-key
TELEGRAM_BOT_TOKEN=your-telegram-bot-token
OWNER_CHAT_ID=your-telegram-numeric-chat-id
SHEET_ID=your-google-sheet-id
GMAIL_ADDRESS=your-gmail-address
GMAIL_APP_PASSWORD=your-gmail-app-password
OWNER_EMAIL=founder-notification-email
```

---

## How to Run

### Windows PowerShell (Local Virtual Environment)
```powershell
# From the repository root
.\.venv\Scripts\Activate.ps1

# Navigate to Day-9 and start the Telegram bot
cd Day-9
python bot.py
```
* Use `/myid` in Telegram to verify your numeric chat ID, `/tiers` to inspect Varadaivam pack pricing, send customer queries or orders to test inline HITL approval, or message from `OWNER_CHAT_ID` to draft `botanical_marketing` posts.

---

## Key Observations & Learnings

1. **Identity Spoofing Prevention at Channel Boundaries:** Because the supervisor prompt relies on an `"Owner:"` prefix, `bot.py` strips any customer-typed `"owner:"` text and trusts only the numeric Telegram `chat_id` matching `OWNER_CHAT_ID` for owner routing and inline button callbacks.
2. **Async Thread Offloading for Sync Graphs:** Wrapping `graph.invoke()` inside `asyncio.to_thread()` prevents synchronous LLM, ChromaDB, Google Sheets, and SMTP calls from blocking the `python-telegram-bot` event loop.
3. **Graceful Degradation on External API Failures:** Wrapping cloud persistence in `try/except` with an automatic `data/inquiries.csv` fallback protects customer orders and preserves email delivery during Google Sheets outages or permission errors.
4. **Correlation IDs via Inline Callback Data:** Encoding `{yes|no}|{thread_id}` directly in `InlineKeyboardButton.callback_data` cleanly pairs asynchronous founder button clicks back to suspended LangGraph threads.
