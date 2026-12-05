import json

from django.http import JsonResponse
from django.views.decorators.http import require_http_methods

from .models import (
    PRIORITIES,
    STATUSES,
    CriticalIssue,
    Issue,
    LowPriorityIssue,
    Reporter,
)
from .storage import (
    ISSUES_FILE,
    REPORTERS_FILE,
    next_id,
    read_records,
    write_records,
)


def _read_request_data(request):
    try:
        data = json.loads(request.body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return None, JsonResponse({"error": "Request body must be valid JSON"}, status=400)
    if not isinstance(data, dict):
        return None, JsonResponse({"error": "Request body must be a JSON object"}, status=400)
    return data, None


def _validate_id(value):
    try:
        record_id = int(value)
    except (TypeError, ValueError):
        return None
    if record_id < 1 or str(record_id) != str(value).strip():
        return None
    return record_id


def _find_by_id(records, record_id):
    return next((record for record in records if record["id"] == record_id), None)


@require_http_methods(["GET", "POST"])
def reporters(request):
    if request.method == "POST":
        data, error_response = _read_request_data(request)
        if error_response:
            return error_response

        records = read_records(REPORTERS_FILE)
        record_id = data.get("id", next_id(records))
        try:
            reporter = Reporter(
                record_id,
                data.get("name"),
                data.get("email"),
                data.get("team"),
            )
            reporter.validate()
        except ValueError as exc:
            return JsonResponse({"error": str(exc)}, status=400)
        if _find_by_id(records, reporter.id):
            return JsonResponse({"error": "Reporter ID already exists"}, status=400)

        response_data = reporter.to_dict()
        records.append(response_data)
        write_records(REPORTERS_FILE, records)
        return JsonResponse(response_data, status=201)

    records = read_records(REPORTERS_FILE)
    requested_id = request.GET.get("id")
    if requested_id is not None:
        record_id = _validate_id(requested_id)
        if record_id is None:
            return JsonResponse({"error": "ID must be a positive integer"}, status=400)
        reporter = _find_by_id(records, record_id)
        if reporter is None:
            return JsonResponse({"error": "Reporter not found"}, status=404)
        return JsonResponse(reporter, status=200)
    return JsonResponse(records, safe=False, status=200)


@require_http_methods(["GET", "POST"])
def issues(request):
    if request.method == "POST":
        data, error_response = _read_request_data(request)
        if error_response:
            return error_response

        records = read_records(ISSUES_FILE)
        reporter_records = read_records(REPORTERS_FILE)
        record_id = data.get("id", next_id(records))
        priority = data.get("priority")
        if priority == "critical":
            issue_class = CriticalIssue
        elif priority == "low":
            issue_class = LowPriorityIssue
        else:
            issue_class = Issue
        try:
            issue = issue_class(
                record_id,
                data.get("title"),
                data.get("description", ""),
                data.get("status"),
                data.get("priority"),
                data.get("reporter_id"),
                data.get("created_at"),
            )
            issue.validate()
        except ValueError as exc:
            return JsonResponse({"error": str(exc)}, status=400)
        if _find_by_id(records, issue.id):
            return JsonResponse({"error": "Issue ID already exists"}, status=400)
        if _find_by_id(reporter_records, issue.reporter_id) is None:
            return JsonResponse({"error": "Reporter not found"}, status=404)

        response_data = issue.to_dict()
        response_data["message"] = issue.describe()
        records.append(issue.to_dict())
        write_records(ISSUES_FILE, records)
        return JsonResponse(response_data, status=201)

    records = read_records(ISSUES_FILE)
    requested_id = request.GET.get("id")
    requested_status = request.GET.get("status")

    if requested_id is not None:
        record_id = _validate_id(requested_id)
        if record_id is None:
            return JsonResponse({"error": "ID must be a positive integer"}, status=400)
        issue = _find_by_id(records, record_id)
        if issue is None:
            return JsonResponse({"error": "Issue not found"}, status=404)
        return JsonResponse(issue, status=200)

    if requested_status is not None:
        if requested_status not in STATUSES:
            return JsonResponse({"error": "Invalid status"}, status=400)
        records = [record for record in records if record["status"] == requested_status]

    return JsonResponse(records, safe=False, status=200)
