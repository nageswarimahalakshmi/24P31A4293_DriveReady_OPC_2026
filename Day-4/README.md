# Day 4: Tool Calling, Structured Pydantic Schemas & External Services

> **Drive Ready – AI Agents | One Person Company (OPC) Initiative**  
> *Varadaivam Botanical & Ayurvedic Hair Wellness*

---

## Overview

Day 4 introduces custom LangChain `@tool` decorators, structured parameter parsing, Pydantic data contract validation (`VaradaivamInquiry`), and Google Sheets persistence with `gspread`.

---

## Tasks Covered

### Task 1: Domain Tools
- `get_pack_pricing(item, qty)`: Computes deterministic order costs for 100ml (Rs 399), 200ml (Rs 699), 500ml (Rs 1499), and consultation (Rs 0).
- `is_open(day)`: Returns operating hours for Ayurvedic consultations and shipping dispatch.

### Task 2: Structured Entity Extraction
- Defined `VaradaivamInquiry` Pydantic model enforcing typing constraints across customer name, contact details, hair concerns, and pack selections.
- Parsed unstructured conversational inquiries into clean validation objects.

---

## How to Run

```bash
cd Day-4
python task.py
```
