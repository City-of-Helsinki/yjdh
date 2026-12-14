import random
import uuid
from datetime import timedelta

import pytest
from auditlog.models import LogEntry
from django.contrib.contenttypes.models import ContentType
from django.test import override_settings
from django.utils import timezone
from freezegun import freeze_time
from rest_framework import status
from rest_framework.reverse import reverse

from applications.api.v1.permissions import ALLOWED_APPLICATION_VIEW_STATUSES
from applications.api.v1.serializers import (
    EmployerApplicationSerializer,
    EmployerSummerVoucherSerializer,
)
from applications.enums import (
    EmployerApplicationRejectionReason,
    EmployerApplicationStatus,
)
from applications.models import EmployerApplication
from common.tests.factories import (
    EmployerApplicationFactory,
    EmployerSummerVoucherFactory,
    YouthSummerVoucherFactory,
)
from shared.common.tests.utils import utc_datetime

# Fields that aren't expected to be returned on application creation:
_EMPLOYER_APPLICATION_CREATE_RESULT_EXCLUDE_FIELDS = frozenset(
    {
        "accepted_for_payment_at",
        "approver",
        "assignee",
        "created_at",
        "handled_at",
        "handler",
        "modified_at",
    }
)


def get_list_url():
    return reverse("v1:employerapplication-list")


def get_detail_url(application: EmployerApplication):
    return reverse("v1:employerapplication-detail", kwargs={"pk": application.id})


@pytest.mark.django_db
def test_applications_list(api_client, company):
    response = api_client.get(get_list_url())

    assert response.status_code == 200


@pytest.mark.django_db
def test_application_single_read(api_client, application):
    response = api_client.get(get_detail_url(application))

    assert response.status_code == 200


@pytest.mark.django_db
def test_application_put(api_client, application):
    data = EmployerApplicationSerializer(application).data
    data["invoicer_name"] = "test"
    response = api_client.put(
        get_detail_url(application),
        data,
    )

    assert response.status_code == 200
    assert response.data["invoicer_name"] == "test"


@pytest.mark.django_db
def test_application_post_not_allowed(api_client, application):
    data = EmployerApplicationSerializer(application).data
    data["invoicer_name"] = "test"
    response = api_client.post(
        get_detail_url(application),
        data,
    )

    assert response.status_code == 405


@pytest.mark.django_db
def test_application_put_invalid_data(api_client, application):
    data = EmployerApplicationSerializer(application).data
    data["language"] = "asd"
    response = api_client.put(
        get_detail_url(application),
        data,
    )

    assert response.status_code == 400
    assert "language" in response.data


@pytest.mark.django_db
def test_application_patch(api_client, application):
    data = {"status": EmployerApplicationStatus.SUBMITTED.value}
    response = api_client.patch(
        get_detail_url(application),
        data,
    )

    assert response.status_code == 200
    assert response.data["status"] == EmployerApplicationStatus.SUBMITTED

    application.refresh_from_db()
    assert application.status == EmployerApplicationStatus.SUBMITTED


@pytest.mark.django_db
def test_submitted_at_is_set_on_draft_to_submitted_transition(api_client, application):
    """
    Test that application's submitted_at is set on DRAFT → SUBMITTED status transition.
    """
    application.refresh_from_db()
    assert application.status == EmployerApplicationStatus.DRAFT
    assert application.submitted_at is None

    submission_time = timezone.now()
    with freeze_time(submission_time):
        data = {"status": EmployerApplicationStatus.SUBMITTED.value}
        response = api_client.patch(get_detail_url(application), data)

    assert response.status_code == 200
    application.refresh_from_db()
    assert application.status == EmployerApplicationStatus.SUBMITTED
    assert application.submitted_at is not None
    assert application.submitted_at == submission_time


@pytest.mark.django_db
def test_add_summer_voucher(api_client, application, summer_voucher):
    original_summer_voucher_count = application.summer_vouchers.count()

    data = EmployerApplicationSerializer(application).data

    summer_voucher_data = EmployerSummerVoucherSerializer(summer_voucher).data
    summer_voucher_data.pop("id")
    data["summer_vouchers"].append(summer_voucher_data)

    response = api_client.put(
        get_detail_url(application),
        data,
    )

    assert response.status_code == 200
    assert (
        response.data["summer_vouchers"][-1]["ordering"]
        == original_summer_voucher_count
    )  # Index starts from 0

    application.refresh_from_db()
    summer_voucher_count_after_update = application.summer_vouchers.count()
    assert summer_voucher_count_after_update == original_summer_voucher_count + 1


@pytest.mark.django_db
def test_add_empty_summer_voucher(api_client, application):
    original_summer_voucher_count = application.summer_vouchers.count()

    data = EmployerApplicationSerializer(application).data

    data["summer_vouchers"].append({})

    response = api_client.put(
        get_detail_url(application),
        data,
    )

    assert response.status_code == 200

    application.refresh_from_db()
    summer_voucher_count_after_update = application.summer_vouchers.count()
    assert summer_voucher_count_after_update == original_summer_voucher_count + 1


@pytest.mark.django_db
def test_update_summer_voucher(api_client, application, summer_voucher):
    data = EmployerApplicationSerializer(application).data
    summer_voucher_id = summer_voucher.id
    new_youth_summer_voucher = YouthSummerVoucherFactory()
    assert (
        summer_voucher.youth_summer_voucher_id
        != new_youth_summer_voucher.summer_voucher_serial_number
    )
    data["summer_vouchers"][0]["summer_voucher_serial_number"] = str(
        new_youth_summer_voucher.user_showable_serial_number
    )
    data["summer_vouchers"][0]["employee_name"] = (
        new_youth_summer_voucher.youth_application.name
    )

    response = api_client.put(
        get_detail_url(application),
        data,
    )

    assert response.status_code == 200
    assert response.data["summer_vouchers"][0]["summer_voucher_serial_number"] == str(
        new_youth_summer_voucher.user_showable_serial_number
    )
    # Make sure that the summer voucher ID stays the same
    assert response.data["summer_vouchers"][0]["id"] == str(summer_voucher_id)
    # Make sure the EmployerSummerVoucher is linked to the new YouthSummerVoucher
    summer_voucher.refresh_from_db()
    assert summer_voucher.youth_summer_voucher == new_youth_summer_voucher


@pytest.mark.django_db
def test_update_summer_voucher_with_invalid_data(
    api_client, application, summer_voucher
):
    data = EmployerApplicationSerializer(application).data
    data["summer_vouchers"][0]["hired_without_voucher_assessment"] = "test"

    response = api_client.put(
        get_detail_url(application),
        data,
    )

    assert response.status_code == 400
    assert "hired_without_voucher_assessment" in str(response.data)


@pytest.mark.django_db
def test_remove_single_summer_voucher(api_client, application, summer_voucher):
    EmployerSummerVoucherFactory(application=application)  # Add a second voucher
    application.refresh_from_db()
    original_summer_voucher_count = application.summer_vouchers.count()

    data = EmployerApplicationSerializer(application).data
    data["summer_vouchers"].pop()
    existing_summer_voucher = data["summer_vouchers"][0]

    response = api_client.put(
        get_detail_url(application),
        data,
    )

    assert response.status_code == 200

    application.refresh_from_db()
    summer_voucher_count_after_update = application.summer_vouchers.count()
    assert summer_voucher_count_after_update == original_summer_voucher_count - 1
    assert response.data["summer_vouchers"][0]["id"] == existing_summer_voucher["id"]


@pytest.mark.django_db
def test_remove_all_summer_vouchers(api_client, application):
    EmployerSummerVoucherFactory.create_batch(size=3, application=application)
    data = EmployerApplicationSerializer(application).data
    data.pop("summer_vouchers")
    response = api_client.put(
        get_detail_url(application),
        data,
    )

    assert response.status_code == 200
    assert response.data["summer_vouchers"] == []

    application.refresh_from_db()
    assert application.summer_vouchers.count() == 0


@pytest.mark.django_db
def test_application_create(api_client, company):
    response = api_client.post(
        get_list_url(),
        {},
    )

    assert response.status_code == 201
    assert EmployerApplication.objects.count() == 1
    assert response.data["company"]["name"] == company.name
    assert response.data["company"]["business_id"] == company.business_id

    for field in [
        field
        for field in EmployerApplication._meta.fields
        if field.name not in _EMPLOYER_APPLICATION_CREATE_RESULT_EXCLUDE_FIELDS
    ]:
        assert field.name in response.data


@pytest.mark.django_db
@override_settings(NEXT_PUBLIC_MOCK_FLAG=True)
def test_application_create_mock(api_client, company):
    response = api_client.post(
        get_list_url(),
        {},
    )

    assert response.status_code == 201
    for field in [
        field
        for field in EmployerApplication._meta.fields
        if field.name not in _EMPLOYER_APPLICATION_CREATE_RESULT_EXCLUDE_FIELDS
    ]:
        assert field.name in response.data


@pytest.mark.django_db
def test_application_delete_success(api_client, application):
    response = api_client.delete(get_detail_url(application))

    assert response.status_code == 204
    assert EmployerApplication.objects.count() == 0


@pytest.mark.django_db
def test_application_delete_submitted_not_allowed(api_client, submitted_application):
    response = api_client.delete(get_detail_url(submitted_application))

    assert response.status_code == 400
    assert "Only DRAFT applications can be deleted" in response.data


@pytest.mark.django_db
def test_application_delete_other_user_not_allowed(api_client, application):
    other_app = EmployerApplicationFactory()
    response = api_client.delete(get_detail_url(other_app))

    assert response.status_code == 404


@pytest.mark.django_db
@override_settings(
    AUDIT_LOG_ORIGIN="TEST_SERVICE",
)
def test_application_create_writes_audit_log(api_client, company):
    response = api_client.post(
        get_list_url(),
        {},
    )

    assert response.status_code == 201

    content_type = ContentType.objects.get_for_model(EmployerApplication)
    audit_event = LogEntry.objects.filter(content_type=content_type).first()
    assert audit_event.remote_addr == "127.0.0.1"
    assert audit_event.actor_id == response.wsgi_request.user.id
    assert audit_event.actor_email == response.wsgi_request.user.email
    assert audit_event.action == LogEntry.Action.CREATE
    assert audit_event.object_pk == response.data["id"]


@pytest.mark.django_db
@override_settings(
    AUDIT_LOG_ORIGIN="TEST_SERVICE",
)
def test_application_update_writes_audit_log(api_client, application):
    application.invoicer_name = "test1"
    application.save()

    data = EmployerApplicationSerializer(application).data
    data["invoicer_name"] = "test2"
    response = api_client.put(
        get_detail_url(application),
        data,
    )

    assert response.status_code == 200
    assert response.data["invoicer_name"] == "test2"

    content_type = ContentType.objects.get_for_model(EmployerApplication)
    audit_event = LogEntry.objects.filter(content_type=content_type).first()
    assert audit_event.remote_addr == "127.0.0.1"
    assert audit_event.actor_id == response.wsgi_request.user.id
    assert audit_event.actor_email == response.wsgi_request.user.email
    assert audit_event.action == LogEntry.Action.UPDATE
    assert audit_event.object_pk == response.data["id"]
    assert audit_event.changes == {"invoicer_name": ["test1", "test2"]}


@pytest.mark.django_db
@override_settings(AUDIT_LOG_ORIGIN="TEST_SERVICE")
def test_application_update_writes_multichange_audit_log(api_client, application):
    application.invoicer_name = "old name"
    application.is_separate_invoicer = True
    application.contact_person_email = "old@example.org"
    application.save()

    data = EmployerApplicationSerializer(application).data
    data["invoicer_name"] = "new name"
    data["is_separate_invoicer"] = False
    data["contact_person_email"] = "new@example.org"
    response = api_client.put(
        get_detail_url(application),
        data,
    )

    assert response.status_code == 200
    assert response.data["invoicer_name"] == "new name"
    assert response.data["is_separate_invoicer"] is False
    assert response.data["contact_person_email"] == "new@example.org"

    content_type = ContentType.objects.get_for_model(EmployerApplication)
    audit_event = LogEntry.objects.filter(content_type=content_type).first()

    assert audit_event.remote_addr == "127.0.0.1"
    assert audit_event.actor_id == response.wsgi_request.user.id
    assert audit_event.actor_email == response.wsgi_request.user.email
    assert audit_event.action == LogEntry.Action.UPDATE
    assert audit_event.object_pk == response.data["id"]
    assert audit_event.changes == {
        "contact_person_email": ["old@example.org", "new@example.org"],
        "invoicer_name": ["old name", "new name"],
        "is_separate_invoicer": ["True", "False"],
    }


@pytest.mark.django_db
@override_settings(AUDIT_LOG_ORIGIN="TEST_SERVICE")
def test_application_update_audit_log_excludes_summer_vouchers(api_client, application):
    """
    The summer_vouchers list does not appear in the audit log changes.

    NOTE!
        This is DOCUMENTING the BEHAVIOR of how EmployerApplication audit logging works.
        CHANGE IF NEEDED (e.g. if summer vouchers are started to be logged here)!
    """
    application.invoicer_name = "old name"
    application.save()

    data = EmployerApplicationSerializer(application).data
    orig_summer_voucher_count = len(data["summer_vouchers"])
    data["invoicer_name"] = "new name"
    data["summer_vouchers"].append(
        {
            "summer_voucher_serial_number": "",
            "employment_postcode": "00100",
            "employment_start_date": "2026-06-01",
            "employment_end_date": "2026-08-31",
            "employment_work_hours": "37.5",
            "employment_salary_paid": "1000.00",
            "employment_description": "",
            "hired_without_voucher_assessment": None,
            "employee_phone_number": "+358 50 1234567890",
        }
    )
    response = api_client.put(get_detail_url(application), data)

    assert response.status_code == 200
    assert len(response.data["summer_vouchers"]) == orig_summer_voucher_count + 1

    content_type = ContentType.objects.get_for_model(EmployerApplication)
    audit_event = LogEntry.objects.filter(content_type=content_type).first()

    # Only the invoicer_name change is shown, no summer_vouchers changes:
    assert audit_event.changes == {
        "invoicer_name": ["old name", "new name"],
    }


@pytest.mark.django_db
@override_settings(AUDIT_LOG_ORIGIN="TEST_SERVICE")
def test_application_submitting_audit_logs_status_and_submitted_at_changes(
    api_client, application
):
    """
    Test that submitting application with DRAFT → SUBMITTED status change
    audit logs the "status" and "submitted_at" field changes.
    """
    application.refresh_from_db()
    assert application.status == EmployerApplicationStatus.DRAFT
    assert application.submitted_at is None

    old_audit_log_entry_count = LogEntry.objects.count()
    frozen_datetime = utc_datetime(2025, 6, 20, 12, 0, 0)
    with freeze_time(frozen_datetime):
        response = api_client.patch(
            get_detail_url(application), {"status": EmployerApplicationStatus.SUBMITTED}
        )

    assert response.status_code == 200
    application.refresh_from_db()
    assert application.submitted_at == frozen_datetime

    assert LogEntry.objects.count() == old_audit_log_entry_count + 1
    audit_event = LogEntry.objects.filter(
        object_pk=application.id,
        action=LogEntry.Action.UPDATE,
        timestamp=frozen_datetime,
    ).first()

    assert audit_event.changes == {
        "status": ["draft", "submitted"],
        "submitted_at": ["None", "2025-06-20 12:00:00"],
    }


@pytest.mark.django_db
@override_settings(
    AUDIT_LOG_ORIGIN="TEST_SERVICE",
)
def test_application_delete_writes_audit_log(api_client, application):
    response = api_client.delete(get_detail_url(application))

    assert response.status_code == 204

    content_type = ContentType.objects.get_for_model(EmployerApplication)
    audit_event = LogEntry.objects.filter(content_type=content_type).first()

    assert audit_event.remote_addr == "127.0.0.1"
    assert audit_event.actor_id == response.wsgi_request.user.id
    assert audit_event.actor_email == response.wsgi_request.user.email
    assert audit_event.action == LogEntry.Action.DELETE
    assert audit_event.object_pk == str(application.id)


@pytest.mark.django_db
@pytest.mark.parametrize(
    "status",
    [
        status
        for status in EmployerApplicationStatus.values
        if status != EmployerApplicationStatus.DRAFT
    ],
)
def test_application_non_draft_creation_failure(api_client, company, status):
    """
    EmployerApplication should not be creatable with non-DRAFT status.
    """
    response = api_client.post(get_list_url(), {"status": status})
    # WARNING! DO NOT CHANGE without adding code to set submitted_at on non-DRAFT creation!
    assert response.status_code == 400
    assert "Initial status of application must be draft" in str(response.data)


@pytest.mark.django_db
def test_application_draft_creation_success(api_client, company):
    """
    EmployerApplication should be creatable with DRAFT status.
    """
    response = api_client.post(
        get_list_url(), {"status": EmployerApplicationStatus.DRAFT}
    )
    assert response.status_code == 201


@pytest.mark.django_db
def test_application_create_double(api_client, company):
    response = api_client.post(
        get_list_url(),
        {},
    )

    assert response.status_code == 201

    response = api_client.post(
        get_list_url(),
        {},
    )

    assert response.status_code == 400
    assert str(response.data[0]) == "Company & user can have only one draft application"


@pytest.mark.django_db
def test_applications_list_only_finds_own_application(
    api_client, application, company, user
):
    EmployerApplicationFactory(
        status=random.choice(
            ALLOWED_APPLICATION_VIEW_STATUSES,
        ),
    )  # Not seen (different company)
    app2 = EmployerApplicationFactory(
        company=company,
        status=random.choice(
            ALLOWED_APPLICATION_VIEW_STATUSES,
        ),
    )  # Seen (same company, diff user)
    EmployerApplicationFactory(
        user=user,
        status=random.choice(
            ALLOWED_APPLICATION_VIEW_STATUSES,
        ),
    )  # Not seen (same user, diff company)

    assert EmployerApplication.objects.count() == 4

    # Default: finds all company applications (own + colleague's)
    response = api_client.get(get_list_url())
    assert response.status_code == 200
    assert len(response.data) == 2
    assert {str(app["id"]) for app in response.data} == {
        str(application.id),
        str(app2.id),
    }

    # With only_mine=true: finds only own applications in current company
    response = api_client.get(get_list_url() + "?only_mine=true")
    assert response.status_code == 200
    assert len(response.data) == 1
    assert str(response.data[0]["id"]) == str(application.id)


@pytest.mark.django_db
def test_application_get_only_finds_own_application(
    api_client, application, company, user
):
    app1 = EmployerApplicationFactory(
        status=random.choice(
            ALLOWED_APPLICATION_VIEW_STATUSES,
        )
    )  # not seen, different company
    app2 = EmployerApplicationFactory(
        company=company,
        status=random.choice(
            ALLOWED_APPLICATION_VIEW_STATUSES,
        ),
    )  # seen, colleague's draft or accepted in same company
    app3 = EmployerApplicationFactory(
        user=user,
        status=random.choice(
            ALLOWED_APPLICATION_VIEW_STATUSES,
        ),
    )  # not seen, own application in different company

    assert EmployerApplication.objects.count() == 4

    # app1 is random company -> 404
    response = api_client.get(get_detail_url(app1))
    assert response.status_code == 404

    # app2 is colleague's application in same company -> 200
    response = api_client.get(get_detail_url(app2))
    assert response.status_code == 200

    # app3 is own application in random company -> 404
    # (because queryset is filtered by the session's company)
    response = api_client.get(get_detail_url(app3))
    assert response.status_code == 404

    # original application -> 200
    response = api_client.get(get_detail_url(application))
    assert response.status_code == 200
    assert str(response.data["id"]) == str(application.id)


@pytest.mark.django_db
def test_application_update_submitted_application(api_client, submitted_application):
    data = EmployerApplicationSerializer(submitted_application).data
    data["invoicer_name"] = "test"
    response = api_client.put(
        get_detail_url(submitted_application),
        data,
    )

    assert response.status_code == 400
    assert "Only DRAFT applications can be updated" in response.data


@pytest.mark.django_db
def test_applications_view_permissions(api_client, application, submitted_application):
    response = api_client.get(get_list_url())

    assert response.status_code == 200
    assert any(x["id"] == str(application.id) for x in response.data)
    assert any(x["id"] == str(submitted_application.id) for x in response.data)


@pytest.mark.django_db
def test_pagination_is_disabled_with_default_settings(
    api_client, company, user, settings
):
    """Test that pagination is disabled with the default settings."""
    assert settings.REST_FRAMEWORK.get("PAGE_SIZE") is None
    EmployerApplicationFactory.create_batch(
        company=company, user=user, status=EmployerApplicationStatus.DRAFT, size=10
    )

    response = api_client.get(get_list_url())

    assert response.status_code == 200
    assert len(response.data) == 10
    assert "count" not in response.data
    assert isinstance(response.data, list)


@pytest.mark.django_db
def test_pagination_with_small_limit(api_client, company, user):
    """Test pagination with small limit using LimitOffsetPagination."""
    EmployerApplicationFactory.create_batch(
        company=company, user=user, status=EmployerApplicationStatus.DRAFT, size=5
    )

    response = api_client.get(get_list_url(), {"limit": 2})

    assert response.status_code == 200
    assert response.data["count"] == 5
    assert len(response.data["results"]) == 2
    assert response.data["next"] is not None
    assert response.data["previous"] is None

    # Test offset parameter
    response = api_client.get(get_list_url(), {"limit": 2, "offset": 2})
    assert response.status_code == 200
    assert len(response.data["results"]) == 2
    assert response.data["next"] is not None
    assert response.data["previous"] is not None

    # Test last page
    response = api_client.get(get_list_url(), {"limit": 2, "offset": 4})
    assert response.status_code == 200
    assert len(response.data["results"]) == 1
    assert response.data["next"] is None
    assert response.data["previous"] is not None


@pytest.mark.django_db
def test_pagination_with_large_limit(api_client, company, user):
    """Test pagination with large limit returns all results in single page."""
    EmployerApplicationFactory.create_batch(
        company=company, user=user, status=EmployerApplicationStatus.SUBMITTED, size=50
    )

    response = api_client.get(get_list_url(), {"limit": 100})

    assert response.status_code == 200
    assert response.data["count"] == 50
    assert len(response.data["results"]) == 50
    assert response.data["next"] is None
    assert response.data["previous"] is None


@pytest.mark.django_db
def test_applications_ordering_by_created_at(api_client, company, user):
    """Test that employer applications are ordered by -created_at (newest first)."""
    # Create applications in non-chronological order to verify ordering works
    with freeze_time("2024-01-01 11:00:00"):
        app_middle = EmployerApplicationFactory(
            company=company, user=user, status=EmployerApplicationStatus.SUBMITTED
        )

    with freeze_time("2024-01-01 12:00:00"):
        app_newest = EmployerApplicationFactory(
            company=company, user=user, status=EmployerApplicationStatus.DRAFT
        )

    with freeze_time("2024-01-01 10:00:00"):
        app_oldest = EmployerApplicationFactory(
            company=company, user=user, status=EmployerApplicationStatus.DRAFT
        )

    response = api_client.get(get_list_url(), {"limit": 10})

    assert response.status_code == 200
    assert response.data["count"] == 3
    results = response.data["results"]

    assert str(results[0]["id"]) == str(app_newest.id)
    assert str(results[1]["id"]) == str(app_middle.id)
    assert str(results[2]["id"]) == str(app_oldest.id)


@pytest.mark.django_db
def test_applications_ordering_by_submitted_at(api_client, company, user):
    """Test that employer applications can be ordered by submitted_at (descending and ascending)."""
    with freeze_time("2024-01-01 11:00:00"):
        app_middle = EmployerApplicationFactory(
            company=company,
            user=user,
            status=EmployerApplicationStatus.SUBMITTED,
            submitted_at="2024-01-01T11:00:00Z",
        )

    with freeze_time("2024-01-01 12:00:00"):
        app_newest = EmployerApplicationFactory(
            company=company,
            user=user,
            status=EmployerApplicationStatus.SUBMITTED,
            submitted_at="2024-01-01T12:00:00Z",
        )

    with freeze_time("2024-01-01 10:00:00"):
        app_oldest = EmployerApplicationFactory(
            company=company,
            user=user,
            status=EmployerApplicationStatus.SUBMITTED,
            submitted_at="2024-01-01T10:00:00Z",
        )

    # Descending ordering
    response = api_client.get(
        get_list_url(), {"limit": 10, "ordering": "-submitted_at"}
    )
    assert response.status_code == 200
    results = response.data["results"]
    assert str(results[0]["id"]) == str(app_newest.id)
    assert str(results[1]["id"]) == str(app_middle.id)
    assert str(results[2]["id"]) == str(app_oldest.id)

    # Ascending ordering
    response = api_client.get(get_list_url(), {"limit": 10, "ordering": "submitted_at"})
    assert response.status_code == 200
    results = response.data["results"]
    assert str(results[0]["id"]) == str(app_oldest.id)
    assert str(results[1]["id"]) == str(app_middle.id)
    assert str(results[2]["id"]) == str(app_newest.id)


@pytest.mark.django_db
def test_summer_voucher_employee_phone_number_persistence(
    api_client, application, summer_voucher
):
    """
    Verify that employee_phone_number in EmployerSummerVoucher is correctly saved and retrieved.
    """
    url = get_detail_url(application)
    data = EmployerApplicationSerializer(application).data

    # Update the first summer voucher
    voucher_data = data["summer_vouchers"][0]
    voucher_data["employee_phone_number"] = "+358401122334"

    response = api_client.put(url, data)
    assert response.status_code == 200

    assert (
        response.data["summer_vouchers"][0]["employee_phone_number"] == "+358401122334"
    )

    summer_voucher.refresh_from_db()
    assert summer_voucher.employee_phone_number == "+358401122334"


@pytest.mark.django_db
def test_required_fields_on_submission_including_new_fields(
    api_client, application, summer_voucher
):
    """
    Verify that employee_phone_number is required when submitting the application.
    """
    url = get_detail_url(application)
    data = EmployerApplicationSerializer(application).data

    # Set status to submitted
    data["status"] = EmployerApplicationStatus.SUBMITTED

    # Missing employee_phone_number in summer voucher
    data["summer_vouchers"][0]["employee_phone_number"] = ""

    response = api_client.put(url, data)
    assert response.status_code == 400
    # The error is nested in summer_vouchers
    assert "employee_phone_number" in str(response.data)
    assert "field is required" in str(response.data).lower()


@pytest.mark.django_db
def test_applications_list_filtered_by_year(api_client, company, user):
    """Test filtering applications by year using the submitted_at__year query parameter."""
    app_2024 = EmployerApplicationFactory(
        company=company,
        user=user,
        status=EmployerApplicationStatus.SUBMITTED,
        submitted_at="2024-06-01T12:00:00Z",
    )
    app_2025 = EmployerApplicationFactory(
        company=company,
        user=user,
        status=EmployerApplicationStatus.SUBMITTED,
        submitted_at="2025-06-01T12:00:00Z",
    )

    # Filter for 2024
    response = api_client.get(get_list_url(), {"year": 2024})
    assert response.status_code == 200
    assert len(response.data) == 1
    assert str(response.data[0]["id"]) == str(app_2024.id)

    # Filter for 2025
    response = api_client.get(get_list_url(), {"year": 2025})
    assert response.status_code == 200
    assert len(response.data) == 1
    assert str(response.data[0]["id"]) == str(app_2025.id)


@pytest.mark.django_db
def test_applications_list_filtered_by_start_and_end_date(api_client, company, user):
    """Test filtering applications by start_date and end_date on submitted_at."""
    app_may = EmployerApplicationFactory(
        company=company,
        user=user,
        status=EmployerApplicationStatus.SUBMITTED,
        submitted_at="2024-05-15T10:00:00Z",
    )
    app_june = EmployerApplicationFactory(
        company=company,
        user=user,
        status=EmployerApplicationStatus.SUBMITTED,
        submitted_at="2024-06-15T10:00:00Z",
    )
    app_july = EmployerApplicationFactory(
        company=company,
        user=user,
        status=EmployerApplicationStatus.SUBMITTED,
        submitted_at="2024-07-15T10:00:00Z",
    )

    # Filter by start_date only (dd.mm.yyyy)
    response = api_client.get(get_list_url(), {"start_date": "01.06.2024"})
    assert response.status_code == 200
    ids = [str(item["id"]) for item in response.data]
    assert str(app_may.id) not in ids
    assert str(app_june.id) in ids
    assert str(app_july.id) in ids

    # Filter by end_date only (dd.mm.yyyy)
    response = api_client.get(get_list_url(), {"end_date": "30.06.2024"})
    assert response.status_code == 200
    ids = [str(item["id"]) for item in response.data]
    assert str(app_may.id) in ids
    assert str(app_june.id) in ids
    assert str(app_july.id) not in ids

    # Filter by both start_date and end_date (dd.mm.yyyy)
    response = api_client.get(
        get_list_url(), {"start_date": "01.06.2024", "end_date": "30.06.2024"}
    )
    assert response.status_code == 200
    assert len(response.data) == 1
    assert str(response.data[0]["id"]) == str(app_june.id)

    # Filter with d.m.yyyy format
    response = api_client.get(
        get_list_url(), {"start_date": "1.6.2024", "end_date": "30.6.2024"}
    )
    assert response.status_code == 200
    assert len(response.data) == 1
    assert str(response.data[0]["id"]) == str(app_june.id)


@pytest.mark.django_db
def test_applications_list_filtered_by_search_voucher_serial_number(
    api_client, company, user
):
    """Test searching employer applications by summer voucher serial number (full and partial)."""
    app1 = EmployerApplicationFactory(
        company=company,
        user=user,
        status=EmployerApplicationStatus.SUBMITTED,
    )
    y_voucher1 = YouthSummerVoucherFactory(summer_voucher_serial_number=123456)
    EmployerSummerVoucherFactory(application=app1, youth_summer_voucher=y_voucher1)

    app2 = EmployerApplicationFactory(
        company=company,
        user=user,
        status=EmployerApplicationStatus.SUBMITTED,
    )
    y_voucher2 = YouthSummerVoucherFactory(summer_voucher_serial_number=98765)
    EmployerSummerVoucherFactory(application=app2, youth_summer_voucher=y_voucher2)

    app3 = EmployerApplicationFactory(
        company=company,
        user=user,
        status=EmployerApplicationStatus.SUBMITTED,
    )
    EmployerSummerVoucherFactory(
        application=app3,
        youth_summer_voucher=None,
        _obsolete_unclean_serial_number="98765",
    )

    # An unrelated youth summer voucher that is not linked to any of this user's employer applications
    YouthSummerVoucherFactory(summer_voucher_serial_number=555555)

    # Search with full showable serial number of app1
    response = api_client.get(
        get_list_url(), {"search": y_voucher1.user_showable_serial_number}
    )
    assert response.status_code == 200
    assert len(response.data) == 1
    assert str(response.data[0]["id"]) == str(app1.id)

    # Search with mixed-case version of full user showable serial number of app1
    assert y_voucher1.user_showable_serial_number == "3rj-076"
    response = api_client.get(get_list_url(), {"search": "3rJ-076"})
    assert response.status_code == 200
    assert len(response.data) == 1
    assert str(response.data[0]["id"]) == str(app1.id)

    # Search with partial match on app3 via _obsolete_unclean_serial_number
    response = api_client.get(get_list_url(), {"search": "876"})
    assert response.status_code == 200
    assert len(response.data) == 1
    app_ids = {str(item["id"]) for item in response.data}
    assert app_ids == {str(app3.id)}

    # Search for serial of unlinked voucher returns nothing
    response = api_client.get(get_list_url(), {"search": "555555"})
    assert response.status_code == 200
    assert len(response.data) == 0


@pytest.mark.django_db
def test_handler_can_accept_application_in_handling_state(staff_client, application):
    """Test that a handler can accept an application in the handling state."""
    application.status = EmployerApplicationStatus.APPLICATION_HANDLING
    application.save()

    url = reverse("v1:employerapplication-accept", kwargs={"pk": application.pk})
    response = staff_client.patch(url)

    assert response.status_code == status.HTTP_200_OK
    application.refresh_from_db()
    assert application.status == EmployerApplicationStatus.PAYMENT_REVIEW
    assert application.handler is not None


@pytest.mark.django_db
def test_handler_cannot_accept_application_not_in_handling_state(
    staff_client, application
):
    """Test that a handler cannot accept an application not in the handling state."""
    application.status = EmployerApplicationStatus.SUBMITTED
    application.save()

    url = reverse("v1:employerapplication-accept", kwargs={"pk": application.pk})
    response = staff_client.patch(url)

    assert response.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.django_db
def test_handler_can_reject_application_in_handling_state(staff_client, application):
    """Test that a handler can reject an application in the handling state."""
    application.status = EmployerApplicationStatus.APPLICATION_HANDLING
    application.save()

    url = reverse("v1:employerapplication-reject", kwargs={"pk": application.pk})
    response = staff_client.patch(
        url,
        data={
            "rejection_reason": (
                EmployerApplicationRejectionReason.EMPLOYMENT_CRITERIA_NOT_MET
            )
        },
        content_type="application/json",
    )

    assert response.status_code == status.HTTP_200_OK
    application.refresh_from_db()
    assert application.status == EmployerApplicationStatus.REJECTED
    assert application.handler is not None
    assert (
        application.rejection_reason
        == EmployerApplicationRejectionReason.EMPLOYMENT_CRITERIA_NOT_MET
    )


@pytest.mark.django_db
def test_handler_can_reject_application_in_error_in_payment_preserving_approver(
    staff_client, staff_user, application
):
    """
    Test that a handler can directly reject an ERROR_IN_PAYMENT application
    with a rejection reason while preserving approver and accepted_for_payment_at.
    """
    approved_at = timezone.now() - timedelta(days=1)
    application.status = EmployerApplicationStatus.ERROR_IN_PAYMENT
    application.approver = staff_user
    application.accepted_for_payment_at = approved_at
    application.save()

    url = reverse("v1:employerapplication-reject", kwargs={"pk": application.pk})
    response = staff_client.patch(
        url,
        data={"rejection_reason": EmployerApplicationRejectionReason.PAYMENT_ERROR},
        content_type="application/json",
    )

    assert response.status_code == status.HTTP_200_OK
    application.refresh_from_db()
    assert application.status == EmployerApplicationStatus.REJECTED
    assert (
        application.rejection_reason == EmployerApplicationRejectionReason.PAYMENT_ERROR
    )
    assert application.handler == staff_user
    assert application.handled_at is not None
    assert application.approver == staff_user
    assert application.accepted_for_payment_at == approved_at

    detail_url = reverse("v1:employerapplication-detail", kwargs={"pk": application.pk})
    detail_response = staff_client.get(detail_url)
    assert detail_response.status_code == status.HTTP_200_OK
    assert (
        detail_response.data["rejection_reason"]
        == EmployerApplicationRejectionReason.PAYMENT_ERROR
    )


@pytest.mark.django_db
def test_employer_application_detail_returns_null_rejection_reason_when_unset(
    staff_client, application
):
    """Test that GET detail returns null rejection_reason for non-rejected apps."""
    detail_url = reverse("v1:employerapplication-detail", kwargs={"pk": application.pk})
    response = staff_client.get(detail_url)

    assert response.status_code == status.HTTP_200_OK
    assert response.data["rejection_reason"] is None


@pytest.mark.django_db
@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"rejection_reason": ""},
        {"rejection_reason": "invalid_reason"},
    ],
)
def test_handler_reject_requires_valid_rejection_reason(
    staff_client, application, payload
):
    """Test that rejecting an employer application requires a valid rejection_reason."""
    application.status = EmployerApplicationStatus.ERROR_IN_PAYMENT
    application.save()

    url = reverse("v1:employerapplication-reject", kwargs={"pk": application.pk})
    response = staff_client.patch(
        url,
        data=payload,
        content_type="application/json",
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    application.refresh_from_db()
    assert application.status == EmployerApplicationStatus.ERROR_IN_PAYMENT
    assert application.rejection_reason is None


@pytest.mark.django_db
@override_settings(NEXT_PUBLIC_MOCK_FLAG=False)
def test_non_handler_cannot_accept(api_client, application):
    """Test that a non-handler user receives 403 Forbidden when attempting to accept."""
    application.status = EmployerApplicationStatus.APPLICATION_HANDLING
    application.save()

    url = reverse("v1:employerapplication-accept", kwargs={"pk": application.pk})
    response = api_client.patch(url, headers={"Accept": "application/json"})

    assert response.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.django_db
@override_settings(NEXT_PUBLIC_MOCK_FLAG=False)
def test_non_handler_cannot_reject(api_client, application):
    """Test that a non-handler user receives 403 Forbidden when attempting to reject."""
    application.status = EmployerApplicationStatus.APPLICATION_HANDLING
    application.save()

    url = reverse("v1:employerapplication-reject", kwargs={"pk": application.pk})
    response = api_client.patch(url, headers={"Accept": "application/json"})

    assert response.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.django_db
def test_handler_accept_non_existent_application_returns_404(staff_client):
    """Test that attempting to accept a non-existent application returns 404 Not Found."""
    url = reverse("v1:employerapplication-accept", kwargs={"pk": uuid.uuid4()})
    response = staff_client.patch(url)

    assert response.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.django_db
def test_handler_reject_non_existent_application_returns_404(staff_client):
    """Test that attempting to reject a non-existent application returns 404 Not Found."""
    url = reverse("v1:employerapplication-reject", kwargs={"pk": uuid.uuid4()})
    response = staff_client.patch(url)

    assert response.status_code == status.HTTP_404_NOT_FOUND
