# Inbox to Ticket

A full-stack email triage and ticket approval application. It turns incoming client emails into editable ticket suggestions, identifies likely follow-ups, sets aside no-action messages, and flags unknown senders. **Tickets are only created after staff approval.**

## Features
- Dashboard with inbox, pending review, approved ticket, no-action and unknown-sender metrics.
- Inbox with search and classification filters.
- Explainable local email classification for request type, urgency, due date and concise summary.
- Existing-ticket similarity matching for likely follow-ups.
- No-action explanations and unknown-client detection.
- Side-by-side email review; edit suggestion, approve or reject.
- Approved ticket list with status updates and deletion.
- Client CRUD (with safeguards against deleting clients who own tickets).
- Add incoming emails through the UI or API.
- 10 fictional clients and 22 realistic sample emails.
- SQLite persistence, REST API, validation and automated tests.

## Technology
- Backend: Python 3.10+, Flask, Flask-SQLAlchemy, Flask-CORS, python-dateutil.
- Frontend: React, Vite, JavaScript, Recharts, Lucide React.
- Database: SQLite (created automatically).

## Folder structure
```text
inbox-to-ticket/
├── backend/
│   ├── app/
│   │   ├── routes/api.py       # REST endpoints
│   │   ├── services/classifier.py
│   │   ├── models.py           # Client, Email, Suggestion, Ticket
│   │   ├── seed.py             # 10 clients + 22 sample emails
│   │   ├── extensions.py
│   │   └── __init__.py
│   ├── tests/test_api.py
│   ├── requirements.txt
│   └── run.py
├── frontend/
│   ├── src/App.jsx
│   ├── src/services/api.js
│   ├── src/styles.css
│   ├── package.json
│   └── index.html
└── README.md
```

## Run on Windows

### 1. Backend
Open PowerShell:
```powershell
cd inbox-to-ticket\backend
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python run.py
```
The API runs at `http://127.0.0.1:5000`. The SQLite database is created automatically at `backend/instance/inbox_to_ticket.db` (Flask's instance folder).

If PowerShell blocks activation, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` and activate again.

### 2. Frontend
Open a second PowerShell window:
```powershell
cd inbox-to-ticket\frontend
npm install
npm run dev
```
Open the Vite URL shown in the terminal, normally `http://localhost:5173`.

Optional: create `frontend/.env` and set `VITE_API_URL=http://127.0.0.1:5000/api` if the backend is hosted elsewhere.

## API reference
Base URL: `http://127.0.0.1:5000/api`

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Health check (root `/api/health`) |
| GET | `/dashboard` | Dashboard counts |
| GET | `/emails?status=pending&classification=ticket&search=term` | List/search emails (classification filter supported) |
| GET | `/emails/<id>` | Email details |
| POST | `/emails` | Add and classify an email; JSON `{ "sender": "...", "subject": "...", "body": "..." }` |
| PUT | `/suggestions/<id>` | Edit client, request type, urgency, due date and summary |
| POST | `/emails/<id>/approve` | Create ticket or append follow-up to linked ticket |
| POST | `/emails/<id>/reject` | Reject pending suggestion |
| GET | `/tickets?status=Open&urgency=High&search=term` | List/filter tickets |
| PUT | `/tickets/<id>` | Update ticket fields/status |
| DELETE | `/tickets/<id>` | Delete ticket |
| GET | `/clients` | List clients |
| POST | `/clients` | Create client: `{ "name": "...", "email": "...", "company": "..." }` |
| PUT | `/clients/<id>` | Update client |
| DELETE | `/clients/<id>` | Delete client (blocked if tickets are assigned) |

### Approval rules
- A pending email classified as `ticket` creates one ticket on approval.
- A `follow_up` email is marked approved and linked to the existing ticket; no duplicate ticket is created.
- `no_action` cannot be approved as a ticket.
- `unknown_client` must be assigned to a registered client before approval.
- Rejected or already processed emails cannot be approved again.

## Classification behavior and limitations
The included classifier is deterministic and local; it does not send email content to a third-party AI service. It uses sender matching, keyword-based request categorization, urgency phrases, common due-date phrases/ISO dates, and token-overlap similarity against open tickets. The result is a suggestion, not a final decision. Staff should verify the suggested due date and classification. This project ingests emails through the UI/API; connecting a real mailbox (Gmail, Microsoft 365, IMAP) is outside the supplied PDF requirements and is not configured.

## Tests
From `backend/` with the virtual environment active:
```powershell
python -m pytest -q
```

## Demo data
On first launch, the app seeds 10 fictional clients, 22 realistic email examples and one pre-existing open ticket used to demonstrate follow-up matching. Existing database contents are preserved on subsequent launches. To reset demo data, stop the backend and delete the SQLite database, then restart the server.
