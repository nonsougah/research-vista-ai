# Research Vista AI — architecture

## Request lifecycle

1. The authenticated React client sends a research question to FastAPI.
2. The Research Coordinator (Gemini role) converts it into subquestions and evidence needs.
3. The source connector queries Crossref's public REST API for scholarly metadata. If Crossref is unavailable, the pipeline records that no records were retrieved rather than fabricating them.
4. The Evidence Researcher (Gemini role) reviews the plan and returned metadata, distinguishing bibliographic metadata from full-text evidence.
5. The Critical Analyst (Gemini role) synthesises findings, counterarguments and uncertainty.
6. The Quality Reviewer (Gemini role) challenges unsupported or overconfident reasoning.
7. The Report Writer (Gemini role) prepares the final prose without numeric citations based only on metadata. The application appends the exact retrieved metadata records as discovery leads, rather than asking the model to invent a bibliography.
8. FastAPI saves the completed report, workflow trace and source metadata under the authenticated user ID in SQLite.

## Multi-agent definition

This is a sequential, role-specialised LLM-agent workflow orchestrated by Python. Each stage receives prior-stage output and has a distinct task. All model stages use the configured Gemini provider; the project does not require multiple AI vendors. These are not independent autonomous services, and the same model may perform different roles. The coordinator controls the sequence; the agents do not autonomously create arbitrary tools or execute external actions.

## Data model

- `users`: normalized email, PBKDF2 password hash, creation timestamp.
- `research`: owner user ID, original question, editable library title, model, report, verification label, limitations, agent trace, source metadata and timestamp.

Every report read, rename or delete is scoped by both report ID and authenticated user ID. SQLite foreign keys cascade user deletion. Local session signing secrets are generated in the ignored backend data directory when no explicit `TOKEN_SECRET` is supplied.

## Trust boundaries and limitations

- Gemini output is model-generated and can be wrong. A reviewer agent is a quality-control step, not independent verification.
- Crossref returns bibliographic metadata. Research Vista does not retrieve or inspect full text in this release.
- Source metadata is treated as untrusted content, not instructions.
- A successful `/api/health` response means FastAPI is responsive; it does not prove Gemini or Crossref is available.
- The app never silently switches to another AI provider. A configured fallback, if deliberately supplied, must also be a Gemini model.
- User bearer tokens are signed and expire. The frontend stores the token in browser local storage; for public production deployment, prefer secure HttpOnly cookie sessions, HTTPS, rate limiting, email verification, password reset and monitoring.
