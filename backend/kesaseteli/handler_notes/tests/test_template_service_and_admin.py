from io import StringIO
from unittest.mock import Mock

import pytest
from django.contrib.admin.sites import AdminSite
from django.contrib.messages.storage.fallback import FallbackStorage
from django.core.exceptions import PermissionDenied
from django.core.management import call_command
from django.test import RequestFactory
from django.urls import reverse

from handler_notes.admin import HandlerMessageTemplateAdmin
from handler_notes.models import Template
from handler_notes.services import HandlerMessageTemplateService
from handler_notes.tests.factories import TemplateFactory
from shared.common.tests.factories import UserFactory


def _build_admin_request(method: str, url: str, user):
    factory = RequestFactory()
    request = getattr(factory, method)(url)
    request.user = user
    request.session = Mock()
    storage = FallbackStorage(request)
    request._messages = storage
    return request, storage


def test_source_templates_json_has_no_double_escaped_newlines():
    templates = HandlerMessageTemplateService.load_source_templates()
    assert len(templates) > 0
    for entry in templates:
        for key in ("heading", "tag", "language", "target_group", "text"):
            assert entry.get(key), f"Missing {key} in template entry {entry!r}"
        assert "\\n" not in entry["text"], (
            f"Literal backslash-n found in template {entry['tag']!r}"
        )


@pytest.mark.django_db
def test_ensure_templates_exist_is_idempotent_and_preserves_edits():
    created_first = HandlerMessageTemplateService.ensure_templates_exist()
    expected_count = len(HandlerMessageTemplateService.load_source_templates())
    assert created_first == expected_count
    assert Template.objects.count() == expected_count

    template = Template.objects.get(
        tag="missing_signatures", language="fi", target_group="employer"
    )
    template.heading = "Edited heading"
    template.text = "Edited body"
    template.save()

    created_second = HandlerMessageTemplateService.ensure_templates_exist()
    assert created_second == 0
    template.refresh_from_db()
    assert template.heading == "Edited heading"
    assert template.text == "Edited body"


@pytest.mark.django_db
def test_ensure_templates_exist_handles_duplicate_tags_safely():
    TemplateFactory(
        tag="thank_you",
        language="fi",
        target_group="employer",
        heading="Thank you 1",
        text="Body 1",
    )
    TemplateFactory(
        tag="thank_you",
        language="fi",
        target_group="employer",
        heading="Thank you 2",
        text="Body 2",
    )

    HandlerMessageTemplateService.ensure_templates_exist()

    assert (
        Template.objects.filter(
            tag="thank_you", language="fi", target_group="employer"
        ).count()
        == 2
    )


@pytest.mark.django_db
def test_is_template_up_to_date_and_reinitialize_from_file():
    HandlerMessageTemplateService.ensure_templates_exist()
    template = Template.objects.get(
        tag="under_minimum_salary", language="fi", target_group="employer"
    )
    assert HandlerMessageTemplateService.is_template_up_to_date(template) is True
    assert "\\n" not in template.text

    template.text = "Custom text"
    template.save()
    assert HandlerMessageTemplateService.is_template_up_to_date(template) is False

    assert HandlerMessageTemplateService.reinitialize_from_file(template) is True
    template.refresh_from_db()
    assert HandlerMessageTemplateService.is_template_up_to_date(template) is True

    custom = TemplateFactory(tag="custom_non_source_tag")
    assert HandlerMessageTemplateService.is_template_up_to_date(custom) is False
    assert HandlerMessageTemplateService.reinitialize_from_file(custom) is False


@pytest.mark.django_db
def test_load_handler_message_templates_command_works_from_any_cwd(
    monkeypatch, tmp_path
):
    monkeypatch.chdir(tmp_path)
    out = StringIO()

    call_command("load_handler_message_templates", stdout=out)
    assert "Successfully created" in out.getvalue()

    out_second = StringIO()
    call_command("load_handler_message_templates", stdout=out_second)
    assert "All templates already exist." in out_second.getvalue()


@pytest.mark.django_db
def test_admin_ensure_templates_and_reinitialize_actions():
    model_admin = HandlerMessageTemplateAdmin(Template, AdminSite())
    superuser = UserFactory(is_staff=True, is_superuser=True)
    staff_without_perms = UserFactory(is_staff=True, is_superuser=False)

    request_denied, _ = _build_admin_request(
        "get", reverse("admin:handler_notes_template_changelist"), staff_without_perms
    )
    with pytest.raises(PermissionDenied):
        model_admin.ensure_templates_view(request_denied)

    request_ok, storage = _build_admin_request(
        "get", reverse("admin:handler_notes_template_changelist"), superuser
    )
    response = model_admin.ensure_templates_view(request_ok)
    assert response.status_code == 302
    assert response.url == reverse("admin:handler_notes_template_changelist")
    assert any("Created" in m.message for m in storage)

    template = Template.objects.get(
        tag="missing_signatures", language="fi", target_group="employer"
    )
    template.text = "Edited"
    template.save()

    qs = Template.objects.filter(pk=template.pk)
    with pytest.raises(PermissionDenied):
        model_admin.reinitialize_from_file(request_denied, qs)

    reinit_request, reinit_storage = _build_admin_request(
        "post", reverse("admin:handler_notes_template_changelist"), superuser
    )
    model_admin.reinitialize_from_file(reinit_request, qs)
    template.refresh_from_db()
    assert HandlerMessageTemplateService.is_template_up_to_date(template) is True
    assert any("Reinitialized 1 template." in m.message for m in reinit_storage)
