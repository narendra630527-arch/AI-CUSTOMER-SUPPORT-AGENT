# AI Customer Support Agent with Multi-Source Query Routing

> **Production-grade AI Customer Support Agent architecture featuring 3-tier priority execution (RAG Policy Docs → Live Backend APIs → General LLM), Chroma vector database ingestion, session memory, query audit logging, human escalation flags, and an interactive chat widget.**

---

## 🏗️ Architecture & Component Layout

```
├── policy_docs/                # Policy & FAQ documents for RAG indexing
│   ├── return_policy.md        # 14-day return window & conditions
│   ├── shipping_faq.txt        # Express/Standard shipping terms
│   └── account_security.md     # Password resets & security rules
├── ingestion/                  # Vector ingestion pipeline
│   ├── document_loader.py      # PDF, TXT, and Markdown document reader
│   ├── chunker.py              # Recursive text splitting & overlap chunking
│   ├── vector_store.py         # ChromaDB persistent vector database manager
│   └── ingest.py               # CLI document ingestion runner
├── agent/                      # Core AI Support Agent logic
│   ├── router.py               # 3-tier priority query router (RAG -> Live API -> General LLM)
│   ├── rag_engine.py           # Similarity search & threshold evaluator
│   ├── mock_backend_api.py     # Live API tools (order lookup, account details, refund eligibility)
│   ├── llm_provider.py         # Claude / OpenAI / Gemini / Grounded Fallback LLM client
│   ├── memory.py               # Session conversation memory (N-turn context)
│   ├── prompts.py              # System prompt with grounding & escalation directives
│   └── logger.py               # JSON audit logging system
├── api/                        # FastAPI Web Backend
│   ├── main.py                 # FastAPI application entrypoint & static server
│   ├── schemas.py              # Pydantic request/response models
│   └── routes.py               # API routes (/api/chat, /api/health, /api/logs, /api/ingest)
├── frontend/                   # Interactive Customer Chat Widget
│   ├── index.html              # Clean modern chat widget UI
│   ├── style.css               # Modern glassmorphism styling & dynamic badges
│   └── app.js                  # Frontend API integration & session state
├── .env.example                # Configuration template
├── README.md                   # System documentation
└── test_routing.py             # 5-scenario automated verification test script
```

---

## 🎯 Priority Routing Rules

1. **Priority 1: Company Policy Docs (RAG)**
   - Queries matching indexed policy documents (similarity score $\ge$ threshold) retrieve relevant context from ChromaDB and return grounded answers.
2. **Priority 2: Live Backend APIs**
   - Queries requiring live order tracking (`#ORD-XXXXX`), account info (`#CUST-XXX`), or refund checks trigger live mock API lookups.
3. **Priority 3: General LLM Knowledge**
   - Unrelated general queries fall back to the base LLM.
4. **Human Escalation Flag (`escalate: true`)**
   - Triggered automatically for explicit requests for human agents, legal disputes, fraud/security breaches, or formal complaints.

---

## 🚀 Quick Start Guide

### 1. Prerequisites & Environment Setup
- Python 3.10+
- Install dependencies:
```bash
pip install fastapi uvicorn pydantic requests chromadb
```

Copy `.env.example` to `.env` and set your preferred LLM provider:
```bash
cp .env.example .env
```

### 2. Document Ingestion
Ingest sample policy documents from `policy_docs/` into ChromaDB:
```bash
python ingestion/ingest.py
```

### 3. Run Automated Verification Test Suite
Execute the 5 query routing test scenarios:
```bash
python test_routing.py
```

### 4. Launch FastAPI Web Backend & Chat Widget
Start the server at `http://127.0.0.1:8000`:
```bash
python -m uvicorn api.main:app --host 127.0.0.1 --port 8000 --reload
```

Open your browser and navigate to:
- **Chat Widget**: [http://127.0.0.1:8000/frontend/index.html](http://127.0.0.1:8000/frontend/index.html)
- **API Documentation**: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- **Audit Logs**: [http://127.0.0.1:8000/api/logs](http://127.0.0.1:8000/api/logs)

---

## 📡 API Reference Summary

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/api/chat` | Main query endpoint. Accepts query & session_id; returns answer, source (`RAG`, `LIVE_API`, `GENERAL_LLM`), confidence, and escalation flag. |
| `GET` | `/api/health` | Health check verifying API & vector DB readiness. |
| `GET` | `/api/logs` | Returns structured query audit log history. |
| `POST` | `/api/ingest` | Triggers re-indexing of policy documents in `/policy_docs`. |
