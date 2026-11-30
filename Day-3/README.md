# Day 3: LCEL Chains, Memory Buffers & Automated Regression Testing

> **Drive Ready – AI Agents | One Person Company (OPC) Initiative**  
> *Varadaivam Botanical & Ayurvedic Hair Wellness*

---

## Overview

Day 3 transitions prompt execution to declarative **LangChain Expression Language (LCEL)** pipelines (`prompt | llm | parser`), integrates multi-turn conversational history via `MessagesPlaceholder`, and establishes an automated regression test harness with pass-rate verification.

---

## Tasks Covered

### Task 1: Declarative LCEL Chain & Memory Buffers
- Implemented `ChatPromptTemplate` with a dynamic `MessagesPlaceholder("history")` slot.
- Managed multi-turn context retention across customer questions regarding formulation and personalized details.

### Task 2: Automated Regression Testing
- Evaluated domain grounding against a standardized test set covering formulation purity, catalogue pricing, and out-of-scope boundaries.
- Benchmarked response fidelity against exact expected keyword matches.

---

## How to Run

```bash
cd Day-3
python task.py
```
