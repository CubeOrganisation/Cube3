"""Vues techniques de Collector (supervision)."""

from django.http import HttpRequest, JsonResponse
from django.views.decorators.http import require_GET


@require_GET
def health(request: HttpRequest) -> JsonResponse:
    """Indique que l'application est démarrée et répond.

    Args:
        request: La requête HTTP reçue.

    Returns:
        Une réponse JSON ``{"status": "ok"}``.
    """
    return JsonResponse({"status": "ok"})
