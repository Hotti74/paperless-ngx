"""Authenticated, same-origin bridge to the private Hilli service."""

import json
import ipaddress
import os
from urllib.parse import urlparse

import httpx
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated

from documents.models import Document
from documents.permissions import has_perms_owner_aware


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def hilli_chat(request):
    message = request.data.get("message", "")
    if not isinstance(message, str) or not message.strip() or len(message) > 4000:
        return JsonResponse({"error": "Invalid message"}, status=400)

    endpoint = os.environ.get("HILLI_CHAT_URL", "")
    token = os.environ.get("HILLI_CHAT_TOKEN", "")
    parsed = urlparse(endpoint)
    if not endpoint or not token:
        return JsonResponse({"error": "Hilli is not configured"}, status=503)
    tailnet_http = False
    if parsed.scheme == "http" and parsed.hostname:
        try:
            tailnet_http = ipaddress.ip_address(parsed.hostname) in ipaddress.ip_network("100.64.0.0/10")
        except ValueError:
            pass
    if (parsed.scheme != "https" and not tailnet_http) or not parsed.hostname or parsed.username or parsed.password:
        return JsonResponse({"error": "Invalid Hilli endpoint"}, status=503)

    payload = {"message": message.strip(), "source": "paperless-ngx"}
    doc_id = request.data.get("document_id")
    if doc_id is not None:
        try:
            document = Document.objects.get(pk=int(doc_id))
        except (ValueError, TypeError, Document.DoesNotExist):
            return JsonResponse({"error": "Document not found"}, status=404)
        if not has_perms_owner_aware(request.user, "view_document", document):
            return JsonResponse({"error": "Access denied"}, status=403)
        payload["document"] = {"id": document.pk, "title": document.title}

    try:
        with httpx.Client(timeout=30, follow_redirects=False) as client:
            response = client.post(
                endpoint,
                json=payload,
                headers={"Authorization": f"Bearer {token}"},
            )
            response.raise_for_status()
            answer = response.json().get("reply")
    except (httpx.HTTPError, ValueError):
        return JsonResponse({"error": "Hilli is unavailable"}, status=502)
    if not isinstance(answer, str):
        return JsonResponse({"error": "Invalid Hilli response"}, status=502)
    return JsonResponse({"reply": answer})
