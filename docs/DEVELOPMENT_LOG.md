# Development Log

This file is the running record of project decisions, implementation, commands, tests, and known limitations.

## 2026-12-12 — Project kickoff / Milestone 1

### Product decision
- Name: Research Vista AI.
- Purpose: a client-usable multi-agent research and evidence-analysis workspace.
- Not a generic chat interface. The product should plan research, gather evidence, compare findings, verify claims, and create traceable reports.

### Stack selected
- Frontend: React, TypeScript, Vite, Tailwind CSS.
- Backend: Python, FastAPI, Pydantic.
- Orchestration: LangGraph (M3).
- LLM: Google Gemini free tier only, optional; no paid API use or paid fallback.
- Data: PostgreSQL + SQLAlchemy planned for persistence.
- Testing: Pytest and Playwright planned.
- Packaging: Docker planned for a later milestone.
- Version control: Git and GitHub.

### M1 implementation
- Created frontend shell with responsive dark navy / violet / teal visual system.
- Added research question input and sample prompts.
- Added backend health endpoint and frontend connection indicator.
- Added environment templates and secret-safe `.gitignore`.
- Added architecture, development log, and interview notes.

### Commands
See root README quick-start section. Windows instructions use Anaconda Prompt.

### Tests
- Not yet executed in the user's local environment.
- First verification after extraction: backend health endpoint; frontend production build.

### Current limitations
- Research execution is not implemented yet.
- Research input button intentionally reports that the workflow is a later milestone; it does not pretend to run AI research.
- No database, authentication, model calls, or external source connectors are enabled in M1.

### Next milestone
M2: define and implement the research request contract, research plan schema, source connector interfaces, and a first usable evidence-gathering flow.
