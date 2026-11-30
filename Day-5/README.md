# Day 5: Vector RAG, LangGraph Checkpointing & Multi-Session Agent Isolation

> **Drive Ready – AI Agents | One Person Company (OPC) Initiative**  
> *Varadaivam Botanical & Ayurvedic Hair Wellness*

---

## Overview

Day 5 introduces semantic vector retrieval (RAG) over Varadaivam botanical facts using `SentenceTransformer('all-MiniLM-L6-v2')` with word-overlap fallback, unified tool calling, and multi-tenant conversational thread isolation via LangGraph's `InMemorySaver`.

---

## Tasks Covered

### Task 1: Knowledge Ingestion & Vector Retrieval
- Ingested 17 core Varadaivam botanical facts covering the 24 herbs, base oils, NABL heavy metal testing, and clean-beauty standards.
- Engineered semantic cosine similarity retrieval with resilient lexical fallback.

### Task 2: Multi-Session Isolation with InMemorySaver
- Executed conversations across two distinct threads (`rajesh_thread` and `priya_thread`).
- Verified zero context leakage across user sessions while maintaining multi-turn context within the same thread.

---

## How to Run

```bash
cd Day-5
python task.py
```
