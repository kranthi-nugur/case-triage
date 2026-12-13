# CivicResolve — Agentic Civil & Tenancy Dispute Triage System

An end-to-end **Casework & Dispute Triage Platform** designed to automate intake validation, risk scoring, document completeness auditing, and registrar workload allocation for high-volume civil and residential tenancy registries.

> **Disclaimer:** All datasets, case IDs, names, and procedural records in this repository are **100% synthetic** and created solely for architectural demonstration purposes.

---

## 1. Problem Statement & Solution Overview

High-volume civil and tenancy registries face severe operational bottlenecks at intake:
- Unstructured applicant narratives obscure urgent safety risks (e.g., illegal lockouts, exposed live wiring, burst hot water systems).
- Incomplete submissions (missing signed lease agreements or concession cards) stall downstream scheduling.
- Manual triage creates SLA breaches and uneven workload distribution across specialist adjudicators and registrars.

**CivicResolve** solves this through a modular, decoupled architecture:
- **Thin Presentation Layer (`ui/app.py`):** Interactive Streamlit & Plotly dashboard featuring real-time SLA KPIs, multi-facet queue filtering, team capacity tracking, and a live AI Case Triage simulator.
- **Strongly-Typed Python Engine (`src/`):** Pydantic v2 data contracts and weighted triage scoring rules (`Urgency 35`, `Vulnerability 25`, `SLA Risk 25`, `Complexity 15`) with structured LLM extraction and deterministic offline fallback.
- **Agentic Governance (`CLAUDE.md` & `SKILL.md`):** Strict separation of concerns and domain rules governing AI-assisted development.

---

## 2. System Architecture

```text
┌──────────────────────────────────────────────────────────────────────┐
│                  PRESENTATION LAYER (Streamlit)                      │
│  app.py          Banner, left navigation (queues, case lists,        │
│                  "Lodged via"), summary cards and the Triage queue   │
│  case_page.py    One case on its own page (opened from a case no.)   │
│  branding.py     Banner, company logo and styling                    │
│  .streamlit/     Colour theme                                        │
└──────────────────────────────────┬───────────────────────────────────┘
                                   │ Each top tab is its own module
                                   ▼
┌──────────────────────────────────────────────────────────────────────┐
│                     TAB MODULES (Python + pandas)                    │
│  allocation.py   Intake and Allocation tabs, team capacity           │
│  rules.py        Rules tab: priority levels, score calculator, routes│
│  reports.py      Reports tab: pending-case charts and summary        │
└──────────────────────────────────┬───────────────────────────────────┘
                                   │ Read only (pandas)
                                   ▼
┌──────────────────────────────────────────────────────────────────────┐
│                       SAMPLE DATA LAYER (data/)                      │
│  cases_intake.csv    Cases: priority, score, SLA due, route, status, │
│                      triage timings                                  │
│  intake_log.csv      Applications received and who they went to      │
│  registry_staff.csv  Officers, teams, active cases and capacity      │
└──────────────────────────────────────────────────────────────────────┘
```

The app only reads the CSV files and never changes them. Triage scores and
suggested routes come from the data. The Rules tab explains how they are
worked out (Urgency 35, Vulnerability 25, SLA risk 25, Complexity 15) and has a
calculator, but nothing is saved. There is no database, no login and no AI
service: a person makes every decision.

---

## 3. Repository Structure

```text
civic-resolve-triage/
├── CLAUDE.md                        # Repository architecture & confidentiality rules
├── .claude/
│   └── skills/
│       └── triage-workflow/
│           └── SKILL.md             # Domain triage scoring & data schema rules
├── data/
│   ├── cases_intake.csv             # Synthetic civil & tenancy triage queue
│   ├── intake_log.csv               # Synthetic incoming lodgment log (MM-DD-YYYY)
│   └── registry_staff.csv           # Synthetic registrar roster & weekly capacity
├── mockup/
│   └── triage_dashboard.png         # Initial UI design blueprint
├── src/
│   ├── __init__.py
│   ├── schemas/
│   │   └── contracts.py             # Pydantic v2 models & multi-week extension hooks
│   └── agents/
│       └── classifier.py            # Triage scoring, missing doc checks & LLM logic
├── tests/
│   └── test_classifier.py           # Automated pytest suite for triage rules
├── ui/
│   └── app.py                       # Streamlit + Plotly executive dashboard
├── .env.example                     # Environment variable template
├── .gitignore                       # Excludes .env, .venv, and local caches
└── requirements.txt                 # Python dependencies
```

---

## 4. Quickstart & Local Setup

### Prerequisites
- Python 3.11 or newer
- Git

### Installation & Run
```bash
# 1. Clone the repository
git clone https://github.com/kranthi-nugur/case-triage.git
cd case-triage

# 2. Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate        # On Windows: .venv\Scripts\Activate.ps1

# 3. Install dependencies (Streamlit and pandas)
pip install -r requirements.txt

# 4. Launch the portal
streamlit run app.py
```

Streamlit prints a local address, normally http://localhost:8501. Open it in
your browser. No API keys or settings are needed.

---

## 5. Multi-Week Engineering Roadmap

This repository is structured to evolve iteratively from a rapid Week 1 prototype into a production-grade agentic system:

- [x] **Week 1 — Foundation & Rapid UI:** Decoupled Streamlit/Plotly dashboard, Pydantic v2 contracts, weighted triage scoring, synthetic datasets (`$X,XXX.XX AUD`), and `pytest` unit tests.
- [ ] **Week 2 — Hybrid RAG & Evidence Advisor:** Index public residential tenancy & civil procedural rules (BM25 + dense vector retrieval with reranking) to populate exact clause citations (`rule_citations`).
- [ ] **Week 3 — LangGraph & FastMCP Integration:** Replace CSV storage with a relational database exposed via FastMCP servers, Text-to-SQL reporting, and cyclic LangGraph state orchestration.
- [ ] **Week 4 — Automated Evals & Observability:** Benchmark accuracy, citation faithfulness, and latency across a 30+ case golden dataset.
- [ ] **Weeks 5–6 — Model Routing & Enterprise Guardrails:** Route PII-sensitive triage to local/edge models (Gemma) and enforce Presidio PII redaction, RBAC, and human-in-the-loop sign-off gates.
