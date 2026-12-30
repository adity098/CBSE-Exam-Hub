# CBSE Class 10 Exam Hub

A React/Vite/Tailwind CSS and Python FastAPI study dashboard for the four requested Class 10 subjects. It is independent of CBSE.

## Run locally (Windows, macOS or Linux)

Install Python 3.12 and Node.js 22.12+ (or Node 24). Extract the ZIP, then open a terminal in this folder.

```bash
python -m venv .venv
```

Activate on Windows PowerShell: ` .\.venv\Scripts\Activate.ps1 `  
On macOS/Linux: `source .venv/bin/activate`

```bash
python -m pip install -r backend/requirements.txt
cd frontend
npm ci
npm run build
cd ..
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

Open **http://127.0.0.1:8000** in your browser. API documentation: http://127.0.0.1:8000/docs.

For hot-reload development, run `python -m uvicorn backend.main:app --reload --port 8000` in one terminal and `cd frontend && npm run dev` in a second. Open http://localhost:5173.

## Paper sources

- https://www.cbse.gov.in/CBSENew/question-paper.html
- https://www.cbse.gov.in/CBSENew/marking-scheme.html
- [Official 2027 date sheet (6 November 2026)](https://www.cbse.gov.in/CBSENew/documents/Datesheet_ClassX%20_XII_2027_Main_06112026.pdf)

There are 16 subject/year collections and 32 official archive URLs. Each listed ZIP was identified from the main Class X tables on the official CBSE pages and verified for an actual ZIP signature. No guessed links, sample papers, or copied paper PDFs are bundled. Set names are discovered from the official archive members dynamically. The 2022 collections are labelled Term 2; the 2023–2025 collections are main annual examinations. The marks/duration shown are exam-level defaults; the printed instructions on the actual paper take precedence.

The backend downloads each selected official ZIP on demand, validates it, caches it locally, and exposes individual PDF members to PDF.js. First access can take a minute; internet access and availability of CBSE servers are necessary. PDF.js supports page navigation, zoom, fullscreen, download and opening a native printable PDF. Match question paper and marking scheme by their printed set code; file names may differ. Official schemes are the solutions resource; no independently prepared full paper solutions are provided or claimed. Not every PDF within every ZIP has been inspected individually. No unofficial solutions are labelled official.

The MCQ centre has **48 original practice questions** (12 per subject), chapter filters, 5/10/12 question settings (capped by available questions), 5/10/15/20-minute timers, automatic submission, instant scores and answer explanations. These are not PYQs. Bookmarks, recently viewed papers, dark/light mode and scores persist in browser local storage, not a central account.

## Refresh metadata

```bash
python scripts/collect.py
```

The script checks the main annual official tables, validates response file signatures, and stores unavailable entries as null URLs with a Not Available status. If CBSE changes archive format or structure, review the output before replacing your published data.

## Tests

```bash
python -m pytest -q
```

Optional browser smoke test: install `playwright`, run `python -m playwright install chromium`, start the built app, then execute `python tests/browser_smoke.py`. Set CHROMIUM_PATH if using an external Chromium executable. The test exercises navigation, filtering, bookmark, question answer persistence, submission, progress, mobile width and empty states.

## Structure

- `frontend/src/main.jsx` — routes and UI components
- `frontend/src/style.css` — responsive theme and styling
- `backend/main.py` — official archive API and static production serving
- `backend/data/papers.json` — verified source metadata
- `backend/data/mcq.json` — original practice question bank
- `scripts/collect.py` — official link collection & validation
- `scripts/make_mcq.py` — question bank authoring script
- `tests/` — automated tests

## Deployment

This is a locally runnable source project, not a published hosted service. For public deployment, build the frontend, provide a Python service with outbound HTTPS access to CBSE, configure HTTPS, storage quotas, authentication/rate limits if needed, and review CBSE's document-use terms. The browser uses the same origin for the API. No credentials or database server are required for local use. Avoid committing the downloaded archive cache.

## Validation performed

- Production Vite build completed.
- Three API test groups passed (metadata, filters, errors and question banks).
- Chromium browser smoke test passed on desktop and a 390px mobile viewport.
- Real 2022 Mathematics Standard question paper and official marking scheme were loaded and rendered with PDF.js; zoom and individual PDF download were exercised.
- Archive references were checked for all 16 paper and 16 scheme bundles. This does not imply every individual set PDF or answer has been inspected.

## Open source and contributions

The original project source code is licensed under the MIT License. Third-party dependencies retain their own licenses. The MIT License does not apply to CBSE examination documents or third-party content. Link to the official source and review CBSE's terms before operating a public document viewer.

Contributions are welcome: original practice questions, accessibility improvements, and corrections to official source metadata. Clearly distinguish original practice from official board papers, and do not commit downloaded PDFs, archive caches, credentials, or personal information.

## Free GitHub Pages edition

For a fully static public version, enable GitHub Pages using **GitHub Actions** as the publishing source (Settings → Pages → Build and deployment → Source). The included workflow builds and deploys the frontend using the `build:pages` command. Run it manually from Actions if the first automatic deployment ran before Pages was enabled.

The static edition uses the repository's verified JSON metadata and original MCQ bank directly, and uses hash-based routes. The countdown, paper filters, bookmarks, dark mode and timed practice work without a server. It links to the official CBSE ZIP archives. Download a ZIP or PDF from CBSE, then open it in the viewer to choose a set, zoom, navigate, print or save the PDF. Archive extraction takes place locally in the browser; no files are sent to the website. Automatically retrieving official archives through the server remains a feature of the FastAPI edition; public GitHub Pages cannot run that Python service.

To build the Pages edition locally: `cd frontend && npm ci && npm run build:pages`.
