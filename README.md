# Self-Learning AI Agent

A FastAPI-powered learning agent with a lightweight React dashboard for portfolio demos.

## Run the application

Start the API from the project folder:

```powershell
.\.venv\Scripts\Activate.ps1
python -m uvicorn app.api:app --reload
```

In a second terminal, start the dashboard:

```powershell
cd frontend
npm install
npm run dev
```

Open the local URL Vite prints (normally `http://127.0.0.1:5173`). The interface sends requests to `http://127.0.0.1:8000/chat` by default. To use another API address, set `VITE_API_URL` before starting Vite.

## Frontend features

- Message composer with loading and connection-error states
- Agent answer plus calculator, web-search, or PDF-document output
- Evaluation score with a visual meter
- Learned lesson panel
- Responsive, dark portfolio-ready design

## Web search

The agent can search the public web through DuckDuckGo's HTML results page. It
does not require a paid search API or an additional environment variable.

Use a query that needs current or externally verifiable information, for
example:

- `What is the latest Python release?`
- `Research recent renewable-energy developments.`
- `Find the current exchange rate for USD to INR.`

The planner selects `web_search` for these requests, passes the returned
titles, snippets, and URLs to the final response, evaluates the result, and
saves a reusable lesson. The API host needs outbound internet access for the
search to work. Search results can be incomplete or unavailable if the public
provider changes or blocks a request.

## PDF document questions

Attach a text-based PDF in the dashboard, type a question such as `Summarize
this document` or `What does page 3 say about the budget?`, and send it. The
dashboard uses `POST /chat/document` with multipart form data; the regular
`POST /chat` endpoint remains unchanged for calculator and web-search prompts.

The API accepts one PDF per request. Uploads are not persisted by the agent,
are limited to 10 MB and 100 pages, and must pass filename, MIME-type, and PDF
signature checks. The local `pypdf` tool extracts text and returns a small set
of relevant page excerpts to the response model. Image-only/scanned PDFs need
OCR and are intentionally rejected in this first local-only version.

Install the two added local dependencies before running the API:

```powershell
pip install -r requirements.txt
```
