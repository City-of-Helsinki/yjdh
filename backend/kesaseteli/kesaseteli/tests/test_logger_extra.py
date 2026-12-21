import io
import json
import logging
import uuid
from unittest import mock

import pytest
from auditlog.models import LogEntry
from auditlog_extra.middleware import AuditlogMiddleware
from django.conf import settings
from django.http import HttpResponse
from django.test import override_settings, RequestFactory
from logger_extra.filter import LoggerContextFilter
from logger_extra.formatter import JSONFormatter
from logger_extra.logger_context import get_logger_context, logger_context
from logger_extra.middleware import XRequestIdMiddleware
from resilient_logger.models import ResilientLogEntry
from resilient_logger.sources.django_audit_log_source_entry import (
    DjangoAuditLogSourceEntry,
)
from resilient_logger.utils import get_resilient_logger_config

from applications.models import School
from kesaseteli.auth_logging import log_login_event
from shared.oidc.signals import suomifi_mandate_queried

pytestmark = pytest.mark.django_db


def test_logger_extra_settings_configured():
    assert "logger_extra" in settings.INSTALLED_APPS
    assert settings.INSTALLED_APPS.index(
        "logger_extra"
    ) < settings.INSTALLED_APPS.index("kesaseteli")
    assert settings.LOGGER_EXTRA_AUGMENT_DJANGO_AUDITLOG is True

    cors_idx = settings.MIDDLEWARE.index("corsheaders.middleware.CorsMiddleware")
    x_req_idx = settings.MIDDLEWARE.index(
        "logger_extra.middleware.XRequestIdMiddleware"
    )
    audit_idx = settings.MIDDLEWARE.index(
        "auditlog_extra.middleware.AuditlogMiddleware"
    )
    assert x_req_idx == cors_idx + 1
    assert x_req_idx < audit_idx


def test_x_request_id_middleware_propagates_valid_header(client):
    request_id = "platta-req-12345"
    response = client.get("/healthz", HTTP_X_REQUEST_ID=request_id)

    assert response["X-Request-ID"] == request_id


def test_x_request_id_middleware_generates_uuid_when_missing(client):
    response = client.get("/healthz")

    header_value = response["X-Request-ID"]
    parsed = uuid.UUID(header_value)
    assert str(parsed) == header_value


def test_x_request_id_middleware_replaces_invalid_header_with_uuid(client):
    invalid_header = "invalid header with spaces"
    response = client.get("/healthz", HTTP_X_REQUEST_ID=invalid_header)

    header_value = response["X-Request-ID"]
    assert header_value != invalid_header
    parsed = uuid.UUID(header_value)
    assert str(parsed) == header_value


def test_x_request_id_middleware_binds_context_during_request():
    captured_context = {}

    def view(request):
        captured_context.update(get_logger_context())
        return HttpResponse("ok")

    middleware = XRequestIdMiddleware(view)
    request = RequestFactory().get("/healthz", HTTP_X_REQUEST_ID="ctx-req-42")
    response = middleware(request)

    assert captured_context["request_id"] == "ctx-req-42"
    assert response["X-Request-ID"] == "ctx-req-42"
    assert get_logger_context() == {}


@pytest.mark.parametrize(
    "logger_name", ["kesaseteli", "applications", "staff_admin_permissions"]
)
def test_json_logging_includes_request_id_without_duplicate_propagation(logger_name):
    target_logger = logging.getLogger(logger_name)
    console_handlers = [
        h
        for h in target_logger.handlers
        if isinstance(h, logging.StreamHandler)
        and isinstance(h.formatter, JSONFormatter)
    ]
    assert len(console_handlers) == 1
    console_handler = console_handlers[0]
    assert any(isinstance(f, LoggerContextFilter) for f in console_handler.filters)
    assert target_logger.propagate is False

    stream = io.StringIO()
    original_stream = console_handler.stream
    try:
        console_handler.setStream(stream)
        with logger_context({"request_id": "log-req-99"}):
            target_logger.warning("structured test message")
    finally:
        console_handler.setStream(original_stream)

    lines = [line for line in stream.getvalue().splitlines() if line.strip()]
    assert len(lines) == 1
    payload = json.loads(lines[0])
    assert payload["message"] == "structured test message"
    assert payload["name"] == logger_name
    assert payload["context"]["request_id"] == "log-req-99"


def test_auditlog_entry_augmented_with_request_id_and_preserves_request_path(
    settings,
):
    request_id = "audit-req-777"

    def view(request):
        School.objects.create(name="Logger Extra Test School")
        return HttpResponse("ok")

    middleware = XRequestIdMiddleware(AuditlogMiddleware(view))
    request = RequestFactory().post("/v1/test-path/", HTTP_X_REQUEST_ID=request_id)
    middleware(request)

    entry = LogEntry.objects.order_by("-id").first()
    assert entry is not None
    assert entry.additional_data["request_id"] == request_id
    assert entry.additional_data["request_path"] == "/v1/test-path/"

    settings.RESILIENT_LOGGER = {
        **settings.RESILIENT_LOGGER,
        "origin": "kesaseteli-test",
    }
    get_resilient_logger_config.cache_clear()
    try:
        document = DjangoAuditLogSourceEntry(entry).get_document()
    finally:
        get_resilient_logger_config.cache_clear()
    assert document["audit_event"]["extra"]["request_id"] == request_id
    assert document["audit_event"]["extra"]["request_path"] == "/v1/test-path/"


@override_settings(ENABLE_AUTH_LOGGING=True)
def test_auth_logging_login_event_inherits_request_id_from_middleware(user):
    def view(request):
        user.backend = "django.contrib.auth.backends.ModelBackend"
        log_login_event(request, user)
        return HttpResponse("ok")

    middleware = XRequestIdMiddleware(view)
    request = RequestFactory().get("/login/")
    response = middleware(request)

    entry = ResilientLogEntry.objects.last()
    assert entry is not None
    assert entry.context["request_id"] == response["X-Request-ID"]
    assert isinstance(entry.context["request_id"], str)


@override_settings(ENABLE_AUTH_LOGGING=True)
def test_auth_logging_mandate_query_preserves_suomifi_request_id(user):
    org_roles = {
        "name": "Test Oy",
        "identifier": "1234567-8",
        "complete": True,
        "roles": ["NIMKO"],
    }

    def view(request):
        mock_request = mock.Mock()
        mock_request.user = user
        suomifi_mandate_queried.send(
            sender=None,
            request=mock_request,
            request_id="suomifi-outbound-req-1",
            organization_roles=org_roles,
        )
        return HttpResponse("ok")

    middleware = XRequestIdMiddleware(view)
    request = RequestFactory().get("/eauth/", HTTP_X_REQUEST_ID="http-req-1")
    middleware(request)

    entry = ResilientLogEntry.objects.last()
    assert entry is not None
    assert entry.context["request_id"] == "suomifi-outbound-req-1"
