# DevTrack

DevTrack is a small Django API for tracking engineering issues. Reporters and
issues are stored in `reporters.json` and `issues.json`; no database is used.
The `Reporter`, `Issue`, and priority-specific issue classes are plain Python
OOP entities in `issues/models.py`, rather than Django ORM models.

## Run locally

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py runserver
```

The API is available at `http://127.0.0.1:8000`. The JSON files are initialized
as empty lists and must remain writable by the server.

## Endpoints

| Method | Path | Behavior |
| --- | --- | --- |
| `POST` | `/api/reporters/` | Create a reporter. Supply `name`, `email`, and `team`; `id` is optional and assigned if omitted. |
| `GET` | `/api/reporters/` | Return all reporters. |
| `GET` | `/api/reporters/?id=1` | Return a reporter by ID, or `404` if it does not exist. |
| `POST` | `/api/issues/` | Create an issue. Supply `title`, `description`, `status`, `priority`, and `reporter_id`; `id` is optional and assigned if omitted. |
| `GET` | `/api/issues/` | Return all issues. |
| `GET` | `/api/issues/?id=1` | Return an issue by ID, or `404` if it does not exist. |
| `GET` | `/api/issues/?status=open` | Return issues with the requested status. |

Valid statuses are `open`, `in_progress`, `resolved`, and `closed`. Valid
priorities are `low`, `medium`, `high`, and `critical`. A reporter must exist
before an issue can refer to its ID. Create requests use JSON and return `201`;
validation failures return a JSON `error` with `400`.

### Example requests

Create a reporter:

```json
{
  "name": "Ada Lovelace",
  "email": "ada@example.com",
  "team": "backend"
}
```

Create a critical issue:

```json
{
  "title": "Login button not working on mobile",
  "description": "Users on iOS 17 cannot tap the login button",
  "status": "open",
  "priority": "critical",
  "reporter_id": 1
}
```

Successful critical issue responses include a `message` field:

```json
{
  "id": 1,
  "title": "Login button not working on mobile",
  "description": "Users on iOS 17 cannot tap the login button",
  "status": "open",
  "priority": "critical",
  "reporter_id": 1,
  "message": "[URGENT] Login button not working on mobile — needs immediate attention"
}
```

### Design decision

The API uses plain OOP entities and JSON files, as requested, instead of
Django's ORM. Keeping entities separate from HTTP handlers makes validation
and priority-specific `describe()` behavior independently testable. IDs are
assigned from the current highest stored ID when omitted; explicit IDs are
accepted for reproducing the provided request example and rejected if already
in use.

## Tests

```powershell
python manage.py test
```

## Postman screenshots

Run the server and send the example requests in Postman. Add screenshots of at
least one successful request and one failed request here before submission,
for example under `docs/screenshots/`, and link them in this section.
