# Research Vista AI

**Gemini-powered multi-agent research workspace** built with FastAPI, React/TypeScript, SQLite and the public Crossref scholarly metadata API.

Research Vista coordinates specialised Gemini roles to frame a question, review retrieved scholarly metadata, analyse competing interpretations, critique the draft reasoning and write a report. It saves completed reports to a private account library.

## What is implemented

- Five coordinated agent roles: Research Coordinator, Evidence Researcher, Critical Analyst, Quality Reviewer and Research Report Writer. They use one configured Gemini provider, with separate prompts and sequential hand-offs.
- Scholarly metadata discovery through Crossref's public REST API. Retrieved records are displayed as discovery leads with DOI/source links; the report does not treat metadata alone as claim-level evidence or generate numeric citations from metadata.
- Evidence limitations are explicit: metadata retrieval is not full-text reading, and Gemini's critique is not independent human peer review or proof that every claim is true.
- Email/password registration and login; PBKDF2-HMAC-SHA256 password hashing; signed expiring bearer sessions.
- Per-account SQLite research history, report reopening, renaming and deletion.
- Automatic retry with bounded backoff, request timeouts, optional second Gemini model fallback, CORS configuration and structured errors.
- Responsive React workspace, agent trace, source list, saved library and report copy.

## Important reliability and cost notes

The backend health endpoint checks whether the application server is responding. It does **not** guarantee that Google's Gemini service or Crossref is available. No application can promise uninterrupted access to a third-party API. If Gemini is rate-limited, temporarily unavailable or the free quota is exhausted, Research Vista retries and reports the failure clearly; it does not silently switch providers or incur a paid API charge. The optional fallback is another Gemini model and may be disabled in `.env`.

Crossref is a public scholarly metadata service. Network access may be unavailable in some environments. When it cannot be reached, the report workflow can continue but the report is marked as having no retrieved sources; never treat that output as source-verified.

For school or academic work, verify important claims against the original papers, follow your institution's citation and AI-use rules, and do not submit generated work as if it were your own independent research.

## Windows setup (Anaconda Prompt)

Extract this project so the folder contains `backend`, `frontend`, `.env.example` and `README.md`.

### 1. Backend

```bat
cd /d C:\path\to\research-vista-ai
conda create -n research-vista python=3.12 -y
conda activate research-vista
python -m pip install --upgrade pip
pip install -r backend\requirements.txt
copy .env.example .env
```

Open `.env` and set `GEMINI_API_KEY`. For local use, a cryptographically random session-signing secret is generated automatically in the ignored `backend/data` directory. For deployment, set a long random `TOKEN_SECRET` (at least 32 characters). Keep this file private. `GEMINI_FALLBACK_MODEL` is blank by default; only set it to a Gemini model you have confirmed is available to your key.

Start the backend from the project root:

```bat
python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8001
```

API docs: http://127.0.0.1:8001/docs
Health: http://127.0.0.1:8001/api/health

### 2. Frontend (second Anaconda Prompt)

```bat
cd /d C:\path\to\research-vista-ai\frontend
npm install
copy .env.example .env
npm run dev
```

Open the URL Vite prints (normally http://127.0.0.1:5173).

## Data and privacy

SQLite is stored at `backend/data/research_vista.db` when launched from the repository root. Back up this file securely. User passwords are never stored in plaintext. Research content is private by user ID at the API layer. This is a portfolio/local deployment baseline, not a security-certified production service: before public multi-user deployment add HTTPS, rate limiting, email verification, password reset, CSRF-aware cookie sessions or hardened token storage, database backups, monitoring and a production database.

## Tests

From the repository root with the backend environment active:

```bat
python -m unittest discover -s backend\tests -v
```

Frontend production build:

```bat
cd frontend
npm run build
```

## Portfolio positioning

Describe this as a **multi-agent research assistant prototype** using a sequential, role-specialised Gemini workflow and Crossref metadata retrieval. Do not claim autonomous web-wide research, full-text review, claim-level citation verification, LangGraph orchestration, or human-level fact checking; those are not implemented. The architecture is an explicit Python orchestration pipeline, not LangGraph.


## Final portfolio release notes

- Crossref discovery now requests a wider candidate set and applies a conservative title-term relevance filter before displaying up to six records. This reduces obvious topic mismatches but does not establish source quality or verify report claims.
- The Copy all action includes the question, model, five-stage workflow, full report, source records and evidence limitations. If the browser blocks clipboard access, a visible, selectable and closeable manual-copy window appears.
- Use `RUN_RESEARCH_VISTA.bat` from Windows after creating the `research-vista` Conda environment and configuring `.env`.
- Local databases, session secrets, environment files and backups are excluded from this release. Keep them out of GitHub.

## Free cloud deployment (Vercel + Render + Neon)

This deployment keeps the React frontend, FastAPI backend and database independent of the developer's laptop. The laptop can be switched off after deployment.

### Important free-tier limitations

- Render Free web services spin down after 15 minutes without inbound traffic; the next request can take about a minute to wake. Free services have an ephemeral filesystem, so SQLite must not be used for cloud data.
- Neon Free PostgreSQL currently includes 1 GB storage and 100 compute-hours per project per month; compute scales to zero after inactivity. Usage limits and provider policies can change.
- Vercel Hobby is free for personal/non-commercial projects and has usage limits. Review current plan terms before using it for commercial work.
- Gemini API availability and quota are separate from hosting. Hosting can be free while model requests remain subject to Google's free-tier quota and availability.

### 1. Create the cloud database

1. Create a free project at https://neon.tech/.
2. Create a PostgreSQL database for Research Vista.
3. Copy the pooled or direct connection string from Neon. Keep it private. It should include SSL mode (for example `sslmode=require`). Do not commit it to GitHub.
4. The application creates its tables automatically at startup. The new cloud database starts empty; local SQLite accounts and reports are not automatically copied.

### 2. Push the project to GitHub

Create a private or public GitHub repository and push the project root. Confirm `.env`, local databases, session secrets and API keys are not included. The `.gitignore` excludes local secrets and data files.

### 3. Deploy the backend on Render

1. Sign in at https://render.com/ and connect GitHub.
2. Choose **New → Blueprint** and select the Research Vista repository. Render reads `render.yaml` and creates a Free web service.
3. Enter the environment values when prompted:
   - `GEMINI_API_KEY`: your Gemini API key.
   - `DATABASE_URL`: the Neon PostgreSQL connection string.
   - `TOKEN_SECRET`: a new random secret. Generate one locally with `python -c "import secrets; print(secrets.token_urlsafe(48))"`.
   - `FRONTEND_ORIGINS`: set this after Vercel deployment, to the exact Vercel URL, e.g. `https://your-project.vercel.app` (no trailing slash).
4. Deploy and wait for the Render service to become Live. Test `https://YOUR-RENDER-SERVICE.onrender.com/api/health`.

### 4. Deploy the frontend on Vercel

1. Sign in at https://vercel.com/ and import the same GitHub repository.
2. Set the project **Root Directory** to `frontend` and framework preset to **Vite**.
3. Add environment variable `VITE_API_BASE_URL` with the Render backend base URL, e.g. `https://YOUR-RENDER-SERVICE.onrender.com` (no trailing slash).
4. Deploy. Copy the Vercel production URL.
5. Return to Render → Environment and set `FRONTEND_ORIGINS` to that exact Vercel URL. Save and redeploy.
6. Open the Vercel URL, register an account, sign in and run a small research test. Confirm report saving and reopening work.

### 5. Updating the deployed application

Edit and test the source locally, commit and push to GitHub. Vercel and Render can automatically deploy the new commit. Keep all secrets in the hosting providers' environment-variable settings, never in source files.

### Database migration note

The cloud database is separate from the local SQLite database. Existing local accounts and saved reports will not appear in the new cloud deployment unless deliberately migrated. Keep a secure backup of `backend/data/research_vista.db` before any migration. Do not upload that database to a public GitHub repository.
