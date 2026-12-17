# Research Vista AI

An AI-powered multi-agent research assistant for scholarly discovery, critical analysis and structured report generation.

Research Vista AI is a full-stack application built with Python, FastAPI, React and TypeScript. It coordinates specialised AI roles to help users explore research questions, discover relevant academic publications and produce structured research reports.

The project brings together LLM integration, multi-agent orchestration, backend development, frontend engineering, authentication, database management and API reliability.

## Features

- Five specialised AI roles working through a sequential research workflow.
- Research question framing and coordination.
- Scholarly publication metadata retrieval through the Crossref REST API.
- Critical analysis of research interpretations.
- Structured research report generation.
- Email and password registration and login.
- Password hashing and signed, expiring authentication sessions.
- Private research history with report reopening, renaming and deletion.
- Source records with available publication details and links.
- Request timeouts, bounded retries and structured error handling.
- Responsive React and TypeScript interface.

## AI workflow

The application uses five specialised roles:

1. Research Coordinator
2. Evidence Researcher
3. Critical Analyst
4. Quality Reviewer
5. Research Report Writer

Each role has a separate prompt and responsibility. The backend coordinates their work through sequential hand-offs.

The current implementation uses one configured Gemini provider for the five stages. These are specialised stages in one workflow, not five independent AI models.

The orchestration is implemented as a Python pipeline. LangGraph is not currently used.

## Technology stack

| Area | Technology |
|---|---|
| Programming language | Python |
| Backend | FastAPI |
| Frontend | React |
| Frontend language | TypeScript |
| Build tool | Vite |
| AI integration | Gemini API |
| Research metadata | Crossref REST API |
| Local database | SQLite |
| Cloud database support | PostgreSQL |
| Authentication | PBKDF2-HMAC-SHA256 and signed bearer sessions |
| Testing | Python unittest and frontend production build |
| Development tools | Anaconda, Conda, Git and GitHub |

## Application architecture

The application has three main parts:

- **Frontend:** Handles the research workspace, authentication, report display and saved research library.
- **Backend:** Handles API requests, authentication, research orchestration and database operations.
- **External services:** Gemini handles the AI stages, while Crossref provides scholarly publication metadata.

The backend coordinates the workflow and saves completed reports to the appropriate user account.

For more technical details, see [Architecture](docs/ARCHITECTURE.md).

## Security and data handling

Security has been considered throughout the application.

- Passwords are hashed using PBKDF2-HMAC-SHA256 rather than stored in plaintext.
- Authentication uses signed, expiring bearer sessions.
- Research history is associated with individual user accounts.
- API endpoints check account ownership when accessing saved research.
- Environment files, local databases and session secrets are excluded through `.gitignore`.
- The example configuration contains placeholders rather than actual credentials.

The local SQLite database is stored in `backend/data/research_vista.db`.

Research requests send relevant input to the configured AI provider. Users should review the provider's privacy and data-handling policies before submitting confidential information.

This is a portfolio project, not a security-certified production service. A public multi-user deployment would require further security review, HTTPS, rate limiting, monitoring, database backups and additional account-protection measures.

## Research quality and limitations

Research Vista AI supports research discovery and analysis. It does not replace original academic sources or human review.

- Crossref retrieves scholarly metadata; it does not automatically provide or review the full text of every publication.
- Retrieved publications are discovery leads, not proof that generated claims are correct.
- AI-generated reports may contain errors or unsupported interpretations.
- The Quality Reviewer is an AI workflow stage, not an independent human peer reviewer.
- Crossref availability depends on network and service availability.
- Reports generated without retrieved sources should not be treated as source-verified.

Important claims should be checked against original publications. Users should also follow their institution's academic integrity and AI-use requirements.

## Running the project locally

The following instructions describe the Windows development setup. Anaconda Prompt is used for the Python environment. Node.js and npm are required for the frontend.

### Requirements

- Windows
- Anaconda or Miniconda
- Python 3.12
- Node.js and npm
- A Gemini API key for AI-powered research requests

### Backend setup

Clone or download the repository and open Anaconda Prompt.

Navigate to the project directory:

```bat
cd /d C:\path\to\research-vista-ai
```

Create the Conda environment:

```bat
conda create -n research-vista python=3.12 -y
```

Activate the environment:

```bat
conda activate research-vista
```

Install the backend dependencies:

```bat
python -m pip install --upgrade pip
pip install -r backend\requirements.txt
```

Create your local environment file:

```bat
copy .env.example .env
```

Open `.env` and add your Gemini API key.

For local development, the application generates a session-signing secret in the ignored `backend/data` directory if one is not already configured.

Start the backend from the project root:

```bat
python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8001
```

The API documentation is available at:

http://127.0.0.1:8001/docs

The health endpoint is:

http://127.0.0.1:8001/api/health

### Frontend setup

Open a second Anaconda Prompt.

Navigate to the frontend directory:

```bat
cd /d C:\path\to\research-vista-ai\frontend
```

Install the frontend dependencies:

```bat
npm install
```

Create the frontend environment file:

```bat
copy .env.example .env
```

Start the frontend:

```bat
npm run dev
```

Open the local URL displayed by Vite, normally:

http://127.0.0.1:5173

Keep both terminal windows running while using the application.

## Testing

Run the backend tests from the project root with the `research-vista` environment active:

```bat
python -m unittest discover -s backend\tests -v
```

Build the frontend for production:

```bat
cd frontend
npm run build
```

These checks cover backend behaviour and frontend compilation.

## Reliability and API usage

The backend health endpoint confirms that the application server is responding. It does not guarantee that Gemini or Crossref is available.

The application includes bounded retries and reports provider failures. An optional fallback Gemini model can be configured through `GEMINI_FALLBACK_MODEL`.

API quotas, pricing and billing depend on the provider, model and account configuration. Users should review their current API limits and billing settings. Using a free quota does not guarantee that charges can never occur.

## Project structure

```text
research-vista-ai/
│
├── backend/
│   ├── app/
│   │   ├── core/
│   │   ├── schemas/
│   │   ├── services/
│   │   └── main.py
│   ├── tests/
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   ├── package.json
│   └── vite.config.ts
│
├── docs/
│   ├── ARCHITECTURE.md
│   └── DEVELOPMENT_LOG.md
│
├── .env.example
├── .gitignore
├── README.md
├── render.yaml
└── RUN_RESEARCH_VISTA.bat
```

## Project status

Research Vista AI is an implemented AI engineering portfolio project.

The current application includes user authentication, a sequential multi-agent research workflow, scholarly metadata discovery, report generation and account-specific research history.

The repository is being prepared for public portfolio presentation and technical review.


## Future improvements

Areas for further development include:

- Additional AI provider integrations.
- Improved research retrieval and evidence evaluation.
- Full-text academic paper processing.
- Expanded automated testing.
- Further security improvements.
- Deployment monitoring and operational improvements.

These are potential improvements, not features currently claimed as implemented.

## Links

- **GitHub repository:** https://github.com/nonsougah/research-vista-ai
- **Developer profile:** https://github.com/nonsougah
