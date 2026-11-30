# Day 2: Few-Shot Prompting, Structured JSON Extraction & State

> **Drive Ready – AI Agents | One Person Company (OPC) Initiative**  
> *Varadaivam Botanical & Ayurvedic Hair Wellness*

---

## Overview

Day 2 explores prompt engineering decomposition, few-shot in-context learning for multi-class intent categorization, zero-shot structured JSON extraction, and message buffering tailored to Varadaivam's botanical domain.

---

## Tasks Covered

### Task 1: Prompt Parts & Negative Constraints
- Structured prompt boundaries into `FACTS`, `RULES`, and `FORMAT`.
- Tested compliance regarding hair growth expectations (enforcing realistic 90-day follicular cycles over deceptive claims).

### Task 2: Few-Shot Intent Classification
- Evaluated classification across three operational intents:
  - `ingredients`: Herb profile, cold-pressed base oils, and clean formulation standards.
  - `usage`: Application frequency, Shiroabhyanga massage, and overnight routines.
  - `complaint`: Courier delay, packaging leakage, or delivery issues.

### Task 3: Zero-Shot JSON Entity Extraction
- Extracted key entities (`customer_name`, `contact_phone`, `hair_concern`, `preferred_pack`) from raw conversational text into clean JSON format.

---

## How to Run

```bash
cd Day-2
python task.py
```
