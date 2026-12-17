# Research Vista AI — Architecture

## 1. Request lifecycle

1. The authenticated React client submits a research question to the FastAPI backend.
2. The Research Coordinator uses the configured Gemini model to break the question into focused subquestions and evidence requirements.
3. The source connector queries Crossref's public REST API for relevant scholarly publication metadata.
4. The Evidence Researcher reviews the investigation plan and retrieved metadata, distinguishing bibliographic information from full-text evidence.
5. The Critical Analyst synthesises findings, counterarguments and uncertainty.
6. The Quality Reviewer challenges unsupported claims and overconfident reasoning.
7. The Report Writer prepares the final structured report. The application appends retrieved publication metadata as discovery leads rather than asking the model to invent a bibliography.
8. FastAPI saves the completed report, workflow trace and source metadata under the authenticated user's account.

The workflow runs sequentially. Each specialist stage receives relevant output from earlier stages.

## 2. Multi-agent design

Research Vista AI uses a sequential, role-specialised LLM workflow orchestrated by Python.

The five specialist roles are:

- Research Coordinator
- Evidence Researcher
- Critical Analyst
- Quality Reviewer
- Report Writer

All five stages use one configured Gemini provider and may use the same underlying model. They are not five independent models or autonomous services.

The coordinator controls the sequence. The agents do not independently create arbitrary tools, execute external actions or operate as separate deployed services.

## 3. Research source integration

The application uses Crossref's public REST API to discover scholarly publication metadata.

Retrieved records can include:

- Publication title
- Author information
- Publication year or date
- Journal or container title
- DOI
- Publication URL
- Work type

The source connector filters records for relevance and limits the number returned to the research workflow.

Crossref metadata supports publication discovery. It does not establish that a publication's full text has been read or independently verified.

If Crossref is unavailable, the application handles the source failure safely rather than inventing publication records. A missing source result does not necessarily mean that no relevant publications exist.

## 4. AI provider reliability

The Gemini integration includes:

- Automatic retries for selected transient provider failures.
- Exponential backoff with random jitter between retry attempts.
- A configurable maximum number of attempts.
- An optional secondary Gemini model through `GEMINI_FALLBACK_MODEL`.
- A clear service-unavailable response when the configured model attempts are exhausted.

The fallback model is optional and must be a model available to the configured Google AI API project.

Retries can help with temporary service interruptions. They cannot guarantee provider availability, bypass quota restrictions or eliminate all model errors.

The backend health endpoint is independent of Gemini availability. A healthy API response does not guarantee that the external model provider is responding.

## 5. Frontend connection handling

The React frontend checks backend availability:

- When the application loads.
- At regular five-second intervals.
- When the browser tab receives focus.

Health checks bypass browser caching and use a bounded timeout. Research requests have a longer timeout and clearer network and HTTP error handling.

This improves connection-status recovery when the backend starts after the frontend has already loaded.

It does not host the backend or keep a stopped server running.

## 6. Data model and persistence

The application stores user and research data in a relational database.

- `users`: normalized email, PBKDF2 password hash and account creation timestamp.
- `research`: owner user ID, original question, editable library title, model, report, verification label, limitations, agent trace, source metadata and timestamp.

SQLite supports local development. PostgreSQL can be configured for hosted environments through `DATABASE_URL`.

Research history and individual report operations are scoped to the authenticated user. Report retrieval, renaming and deletion check both the report ID and its owner ID.

SQLite foreign keys support cascading user deletion.

## 7. Authentication and security

The backend provides registration, login and authenticated account endpoints.

Password storage uses PBKDF2-HMAC-SHA256 with a per-password salt. Bearer tokens are signed using HMAC-SHA256 and have an expiration time; they are custom signed tokens, not JWTs.

Local session-signing secrets are kept outside tracked source files. Hosted deployments should supply a strong secret through `TOKEN_SECRET`.

The frontend currently stores the bearer token in browser local storage and sends it with authenticated API requests.

For a public production deployment, additional controls should be considered, including secure HttpOnly cookie sessions, HTTPS, rate limiting, email verification, password reset, monitoring and an appropriate secret-management process.

## 8. Trust boundaries and limitations

- Gemini output is model-generated and can contain factual errors.
- The Quality Reviewer is a quality-control stage, not independent factual verification.
- Crossref supplies bibliographic metadata; this release does not retrieve or inspect publication full text.
- Retrieved source metadata is treated as untrusted content, not as instructions.
- The application does not perform claim-level citation verification.
- A successful API health check does not establish that Gemini or Crossref is available.
- The application does not silently switch to another AI provider. Any configured fallback must also be a supported Gemini model.
- Research reports should be reviewed against the original publications before being used as authoritative academic evidence.

## 9. Main technologies

- Python
- FastAPI
- React
- TypeScript
- Vite
- Google GenAI SDK
- Crossref REST API
- SQLite and PostgreSQL
- HTTP bearer authentication

This architecture describes the implemented portfolio release. Future improvements may include full-text integrations where permitted, stronger session handling, more comprehensive source verification and expanded automated testing.