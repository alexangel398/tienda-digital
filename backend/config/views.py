"""Project-level views."""

from django.http import JsonResponse


def healthcheck(_request):
    """Lightweight health endpoint (no database access), suitable for cron-job.org."""
    return JsonResponse({"status": "ok"})
