# Day 1: LLM Foundations, Prompt Engineering & Grounding

> **Drive Ready – AI Agents | One Person Company (OPC) Initiative**  
> *Varadaivam Botanical & Ayurvedic Hair Wellness*

---

## Overview

Day 1 focuses on core LLM mechanics, prompt engineering foundations, hyperparameter control (temperature tuning `0.2` vs `1.2`), grounding against hallucinations, and exploring stateless LLM invocations versus full conversational context within the **Varadaivam** Ayurvedic hair wellness enterprise.

---

## Tasks Covered

### Task 1: Temperature & Determinism
- Benchmarked response variation between `temperature=0.2` (focused, repeatable botanical advice) and `temperature=1.2` (creative tagline ideation).
- Configured foundational `SYSTEM` prompt establishing Varadaivam identity, 24-herb infusion facts, and negative constraints.

### Task 2: Grounding & Negative Constraint Enforcement
- Tested responses on out-of-scope products (e.g., chemical hair dyes or synthetic shampoos).
- Verified strict enforcement of the fallback rule: *"I'll check with the Varadaivam Ayurvedic wellness team."*

### Task 3: Statelessness Verification
- Demonstrated stateless REST API invocations: user states their name and hair concern, but subsequent isolated turns do not retain context without explicit state management.

---

## How to Run

```bash
cd Day-1
python task.py
```
