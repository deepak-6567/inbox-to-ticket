# PDF requirement traceability

| PDF requirement | Where implemented |
|---|---|
| Ticket suggestion for each actionable email with client, request type, urgency, due date, summary | `backend/app/services/classifier.py`, `Suggestion` model, inbox review drawer |
| Recognise an email belonging to an existing request and suggest adding it there | `classifier.py` similarity matching; `Suggestion.related_ticket_id`; follow-up approval path |
| Set aside emails requiring no work and explain why | `NO_ACTION` rules and `Suggestion.reason`; no-action review state |
| Identify senders not on client list | client lookup in `classifier.py`; `unknown_client` classification |
| Compare each email with suggestion | `ReviewDrawer` original email and editable suggestion panels |
| Edit, approve or reject | `PUT /suggestions/<id>`, `POST /emails/<id>/approve`, `POST /emails/<id>/reject` |
| No ticket without approval | ticket insert occurs only in approval endpoint |
| Show approved tickets in one list | `GET /tickets` and Tickets page |
| At least 20 realistic emails and 10 made-up clients | `backend/app/seed.py` (22 emails, 10 fictional clients) |
