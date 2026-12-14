RESEARCH VISTA AI — API CONNECTION RELIABILITY UPDATE

Files in this package:
- frontend/src/App.tsx
- frontend/src/lib/api.ts
- frontend/.env.example

What this corrects:
1. The API status was checked only once when the page first opened. If the
   backend was started after the page loaded, the UI could remain stuck on
   “API unavailable” even after the backend was running.
2. The frontend now checks the backend immediately and every 5 seconds, and
   checks again when the browser tab receives focus. It updates the status
   automatically when the backend returns.
3. Health checks bypass browser caching and have a bounded timeout.
4. Research requests have a longer timeout and clearer network/HTTP errors.
5. The local API URL defaults to http://127.0.0.1:8001, matching the current
   Windows development command. The URL can be overridden with
   VITE_API_BASE_URL.

IMPORTANT DEPLOYMENT REQUIREMENT:
This update improves connection detection and recovery. It does NOT make a
local backend publicly available or keep a backend server alive by itself.
For a public deployment, deploy the FastAPI backend to a hosting service and
set the frontend build environment variable VITE_API_BASE_URL to that backend's
public HTTPS URL. Configure FastAPI CORS to allow the exact deployed frontend
origin. Never set the deployed frontend API URL to localhost or 127.0.0.1.

Local development:
- Backend: run from the project root:
  python -m uvicorn backend.app.main:app --reload --port 8001
- Frontend: run npm run dev from the frontend folder.
- Keep both local processes running during local use.

After replacing files, restart the Vite dev server so environment/config changes
are loaded, then refresh the browser. The App.tsx polling change itself is hot
reloadable, but a clean restart is recommended for a reliable test.
