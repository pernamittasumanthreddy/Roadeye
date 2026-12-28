"""Audit middleware recording mutating API requests and unhandled errors."""

from __future__ import annotations

import logging
import traceback

from utilities.base import get_client_ip

logger = logging.getLogger("roadeye.audit")


class RequestAuditMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        if request.path.startswith("/api/") and request.method in ("POST", "PUT", "PATCH", "DELETE"):
            if "/auth/token" not in request.path and "/audit/" not in request.path:
                try:
                    from apps.audit.models import AuditLog

                    user = request.user if getattr(request, "user", None) and request.user.is_authenticated else None
                    AuditLog.objects.create(
                        user=user,
                        action=f"{request.method} {request.path}",
                        resource_type=request.path.strip("/").split("/")[2] if len(request.path.strip("/").split("/")) > 2 else "api",
                        status_code=response.status_code,
                        ip_address=get_client_ip(request) or None,
                        user_agent=request.META.get("HTTP_USER_AGENT", "")[:250],
                        metadata={"query": dict(request.GET.lists())},
                    )
                except Exception:
                    # Never block API traffic if audit logging fails during migrations
                    logger.debug("Audit log write skipped", exc_info=True)
        return response

    def process_exception(self, request, exception):
        try:
            from apps.audit.models import ErrorLog

            user = request.user if getattr(request, "user", None) and request.user.is_authenticated else None
            ErrorLog.objects.create(
                user=user,
                path=request.path[:255],
                method=request.method[:12],
                error_type=type(exception).__name__,
                message=str(exception)[:1000],
                traceback_text=traceback.format_exc()[:5000],
            )
        except Exception:
            logger.exception("Failed recording error log")
        return None
