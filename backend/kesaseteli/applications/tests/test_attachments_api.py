import os
import re
import tempfile
import uuid
from datetime import datetime

import pytest
from auditlog.models import LogEntry
from django.conf import settings
from django.contrib.contenttypes.models import ContentType
from django.core.files.utils import validate_file_name
from django.http import FileResponse
from django.test import override_settings
from django.utils import timezone
from freezegun import freeze_time
from PIL import Image
from rest_framework import status
from rest_framework.exceptions import ErrorDetail, ValidationError
from rest_framework.reverse import reverse

from applications.api.v1.serializers import AttachmentSerializer
from applications.enums import ActionType, AttachmentType, EmployerApplicationStatus
from applications.models import (
    Attachment,
    EmployerSummerVoucher,
    TimelineActivityLog,
)


def handle_attachment_url(
    summer_voucher: EmployerSummerVoucher, attachment_pk: uuid.UUID
):
    return reverse(
        "v1:employersummervoucher-handle-attachment",
        kwargs={"pk": summer_voucher.pk, "attachment_pk": attachment_pk},
    )


def post_attachment_url(summer_voucher: EmployerSummerVoucher):
    return reverse(
        "v1:employersummervoucher-post-attachment",
        kwargs={"pk": summer_voucher.pk},
    )


def _upload_file(
    request, api_client, summer_voucher, extension, attachment_type: AttachmentType
):
    with open(
        os.path.join(
            request.fspath.dirname, "data", f"valid_{extension}_file.{extension}"
        ),
        "rb",
    ) as valid_file:
        return api_client.post(
            post_attachment_url(summer_voucher),
            {
                "attachment_file": valid_file,
                "attachment_type": str(attachment_type),
            },
            format="multipart",
        )


@pytest.mark.django_db
@pytest.mark.parametrize(
    "extension, expected_content_type",
    [
        ("pdf", "application/pdf"),
        ("jpg", "image/jpeg"),
    ],
)
def test_attachment_upload(
    request, api_client, summer_voucher, extension, expected_content_type
):
    """
    Test that uploading an attachment to an employer summer voucher works
    and returns expected data.
    """
    assert not summer_voucher.attachments.exists()
    upload_time = timezone.now()
    with freeze_time(upload_time):
        response = _upload_file(
            request,
            api_client,
            summer_voucher,
            extension,
            AttachmentType.EMPLOYMENT_CONTRACT,
        )
    assert response.status_code == status.HTTP_201_CREATED
    assert summer_voucher.attachments.count() == 1
    attachment = summer_voucher.attachments.first()

    assert isinstance(response.data, dict)
    assert response.data.keys() == {
        "id",
        "summer_voucher",
        "youth_application",
        "attachment_type",
        "attachment_file_name",
        "content_type",
        "created_at",
        "notes_count",
        "author_name",
    }
    assert response.data["id"] == str(attachment.pk)
    assert response.data["summer_voucher"] == summer_voucher.pk
    assert response.data["attachment_type"] == "employment_contract"
    # Should not raise SuspiciousFileOperation:
    validate_file_name(response.data["attachment_file_name"])
    assert response.data["attachment_file_name"].endswith(f".{extension}")
    assert response.data["content_type"] == expected_content_type
    assert datetime.fromisoformat(response.data["created_at"]) == upload_time


@pytest.mark.django_db
@override_settings(NEXT_PUBLIC_MOCK_FLAG=False)
def test_employer_upload_sets_author_and_returns_empty_author_name(
    request, user, api_client, summer_voucher
):
    response = _upload_file(
        request,
        api_client,
        summer_voucher,
        "pdf",
        AttachmentType.EMPLOYMENT_CONTRACT,
    )
    assert response.status_code == status.HTTP_201_CREATED
    attachment = summer_voucher.attachments.first()
    assert attachment.author == user
    assert response.data["author_name"] == ""


@pytest.mark.django_db
@override_settings(NEXT_PUBLIC_MOCK_FLAG=False)
def test_attachment_without_author_returns_fallback_author_name(
    employment_contract_attachment,
):
    from applications.api.v1.serializers import AttachmentSerializer

    # Ensure author is not set (it should be None by default from factory, but let's be sure)
    assert employment_contract_attachment.author is None

    serializer = AttachmentSerializer(
        employment_contract_attachment, context={"is_handler": True}
    )
    assert serializer.data["author_name"] == ""


@pytest.mark.django_db
@pytest.mark.parametrize(
    "extension, expected_content_type",
    [
        ("pdf", "application/pdf"),
        ("jpg", "image/jpeg"),
    ],
)
def test_attachment_upload_writes_audit_log(
    request, api_client, summer_voucher, extension, expected_content_type
):
    """
    Test that uploading an attachment to an employer summer voucher
    writes an audit log entry.
    """
    response = _upload_file(
        request,
        api_client,
        summer_voucher,
        extension,
        AttachmentType.EMPLOYMENT_CONTRACT,
    )

    audit_event = LogEntry.objects.first()
    assert audit_event.action == LogEntry.Action.CREATE
    assert audit_event.object_pk == response.data["id"]
    assert audit_event.content_type == ContentType.objects.get_for_model(Attachment)
    assert audit_event.actor_id == response.wsgi_request.user.id
    assert audit_event.actor_email == response.wsgi_request.user.email
    assert audit_event.changes["attachment_file"] == [
        "None",
        response.data["attachment_file_name"],
    ]
    assert audit_event.changes["content_type"] == [
        "None",
        response.data["content_type"],
    ]
    assert audit_event.changes["attachment_type"] == [
        "None",
        response.data["attachment_type"],
    ]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "extension, expected_error_string",
    [
        ("pdf", "Not a valid pdf file"),
        ("png", "Not a valid image file"),
        ("jpg", "Not a valid image file"),
    ],
)
def test_invalid_attachment_upload(
    api_client, summer_voucher: EmployerSummerVoucher, extension, expected_error_string
):
    tmp_file = tempfile.NamedTemporaryFile(suffix=f".{extension}")
    tmp_file.write(b"invalid data " * 100)
    tmp_file.seek(0)

    response = api_client.post(
        post_attachment_url(summer_voucher),
        {
            "attachment_file": tmp_file,
            "attachment_type": "employment_contract",
        },
        format="multipart",
    )

    assert response.data == {
        "non_field_errors": [
            ErrorDetail(string=expected_error_string, code=ValidationError.default_code)
        ]
    }
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert not summer_voucher.attachments.exists()


@pytest.mark.django_db
def test_attachment_upload_too_big(api_client, summer_voucher: EmployerSummerVoucher):
    image = Image.new("RGB", (100, 100))
    tmp_file = tempfile.NamedTemporaryFile(suffix=".jpg")
    tmp_file.seek(settings.MAX_UPLOAD_SIZE + 1)
    image.save(tmp_file)
    tmp_file.seek(0)

    response = api_client.post(
        post_attachment_url(summer_voucher),
        {
            "attachment_file": tmp_file,
            "attachment_type": "employment_contract",
        },
        format="multipart",
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert response.data == {
        "non_field_errors": [
            ErrorDetail(
                string=f"Upload file size cannot be greater than {settings.MAX_UPLOAD_SIZE} bytes",
                code=ValidationError.default_code,
            )
        ]
    }
    assert not summer_voucher.attachments.exists()


@pytest.mark.django_db
@override_settings(NEXT_PUBLIC_MOCK_FLAG=False)
@pytest.mark.parametrize(
    "client_fixture, application_status, expected_code",
    [
        # API client:
        ("api_client", EmployerApplicationStatus.DRAFT, status.HTTP_201_CREATED),
        (
            "api_client",
            EmployerApplicationStatus.SUBMITTED,
            status.HTTP_400_BAD_REQUEST,
        ),
        (
            "api_client",
            EmployerApplicationStatus.ADDITIONAL_INFORMATION_REQUESTED,
            status.HTTP_201_CREATED,
        ),
        (
            "api_client",
            EmployerApplicationStatus.ADDITIONAL_INFORMATION_PROVIDED,
            status.HTTP_404_NOT_FOUND,
        ),
        (
            "api_client",
            EmployerApplicationStatus.APPLICATION_HANDLING,
            status.HTTP_404_NOT_FOUND,
        ),
        (
            "api_client",
            EmployerApplicationStatus.PAYMENT_REVIEW,
            status.HTTP_404_NOT_FOUND,
        ),
        (
            "api_client",
            EmployerApplicationStatus.ACCEPTED_FOR_PAYMENT,
            status.HTTP_404_NOT_FOUND,
        ),
        (
            "api_client",
            EmployerApplicationStatus.CANCELLED,
            status.HTTP_404_NOT_FOUND,
        ),
        (
            "api_client",
            EmployerApplicationStatus.REJECTED,
            status.HTTP_404_NOT_FOUND,
        ),
        # Staff client:
        ("staff_client", EmployerApplicationStatus.DRAFT, status.HTTP_201_CREATED),
        (
            "staff_client",
            EmployerApplicationStatus.SUBMITTED,
            status.HTTP_201_CREATED,
        ),
        (
            "staff_client",
            EmployerApplicationStatus.ADDITIONAL_INFORMATION_REQUESTED,
            status.HTTP_201_CREATED,
        ),
        (
            "staff_client",
            EmployerApplicationStatus.ADDITIONAL_INFORMATION_PROVIDED,
            status.HTTP_201_CREATED,
        ),
        (
            "staff_client",
            EmployerApplicationStatus.APPLICATION_HANDLING,
            status.HTTP_201_CREATED,
        ),
        (
            "staff_client",
            EmployerApplicationStatus.PAYMENT_REVIEW,
            status.HTTP_201_CREATED,
        ),
        (
            "staff_client",
            EmployerApplicationStatus.ACCEPTED_FOR_PAYMENT,
            status.HTTP_201_CREATED,
        ),
        (
            "staff_client",
            EmployerApplicationStatus.CANCELLED,
            status.HTTP_201_CREATED,
        ),
        (
            "staff_client",
            EmployerApplicationStatus.REJECTED,
            status.HTTP_201_CREATED,
        ),
    ],
)
def test_attachment_upload_status(
    request,
    client_fixture,
    application_status,
    expected_code,
    api_client,
    staff_client,
    application,
    summer_voucher,
):
    client = api_client if client_fixture == "api_client" else staff_client
    application.status = application_status
    application.save()
    response = _upload_file(
        request, client, summer_voucher, "pdf", AttachmentType.EMPLOYMENT_CONTRACT
    )
    assert response.status_code == expected_code


@pytest.mark.django_db
def test_too_many_attachments(request, api_client, summer_voucher):
    for _ in range(AttachmentSerializer.MAX_ATTACHMENTS_PER_TYPE):
        response = _upload_file(
            request,
            api_client,
            summer_voucher,
            "pdf",
            AttachmentType.EMPLOYMENT_CONTRACT,
        )
        assert response.status_code == status.HTTP_201_CREATED

    response = _upload_file(
        request, api_client, summer_voucher, "pdf", AttachmentType.EMPLOYMENT_CONTRACT
    )
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert (
        summer_voucher.attachments.count()
        == AttachmentSerializer.MAX_ATTACHMENTS_PER_TYPE
    )


@pytest.mark.django_db
@pytest.mark.parametrize(
    "attachment_type", [attachment_type for attachment_type in AttachmentType.values]
)
def test_get_attachment(request, api_client, summer_voucher, attachment_type):
    _upload_file(request, api_client, summer_voucher, "pdf", attachment_type)
    attachment = Attachment.objects.first()
    attachment_url = handle_attachment_url(summer_voucher, attachment.pk)

    response = api_client.get(attachment_url)

    assert response.status_code == status.HTTP_200_OK
    assert isinstance(response, FileResponse)

    assert response.filename

    # But has a valid filename in Content-Disposition header
    filename_match = re.match(
        '^attachment; filename="([^"]+)"$', response.headers["Content-Disposition"]
    )
    assert filename_match is not None
    assert len(filename_match.groups()) == 1
    filename = filename_match.groups()[0]
    assert filename.endswith(".pdf")
    # Should not raise SuspiciousFileOperation:
    validate_file_name(filename)


@pytest.mark.django_db
def test_get_attachment_with_invalid_uuid(
    api_client, summer_voucher: EmployerSummerVoucher
):
    attachment_url = handle_attachment_url(summer_voucher, attachment_pk=uuid.uuid4())
    response = api_client.get(attachment_url)

    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.data == {"detail": "File not found."}


@pytest.mark.django_db
@pytest.mark.parametrize(
    "attachment_type", [attachment_type for attachment_type in AttachmentType.values]
)
def test_delete_draft_attachment(request, api_client, summer_voucher, attachment_type):
    """
    Test that employers can delete an attachment from a DRAFT employer summer voucher.
    """
    assert summer_voucher.application.status == EmployerApplicationStatus.DRAFT
    _upload_file(request, api_client, summer_voucher, "pdf", attachment_type)
    attachment = Attachment.objects.first()
    attachment_delete_url = handle_attachment_url(summer_voucher, attachment.pk)

    response = api_client.delete(attachment_delete_url)

    assert response.status_code == status.HTTP_204_NO_CONTENT
    assert response.data is None

    with pytest.raises(Attachment.DoesNotExist):
        attachment.refresh_from_db()


@pytest.mark.django_db
@pytest.mark.parametrize(
    "attachment_type",
    [attachment_type for attachment_type in AttachmentType.values],
)
def test_delete_attachment_writes_audit_log(
    request, api_client, summer_voucher, attachment_type
):
    """
    Test that deleting an attachment from an employer summer voucher
    writes an audit log entry.
    """
    _upload_file(request, api_client, summer_voucher, "pdf", attachment_type)
    attachment = Attachment.objects.first()
    attachment_delete_url = handle_attachment_url(summer_voucher, attachment.pk)

    response = api_client.delete(attachment_delete_url)

    audit_event = LogEntry.objects.first()
    assert audit_event.action == LogEntry.Action.DELETE
    assert audit_event.object_pk == str(attachment.id)
    assert audit_event.content_type == ContentType.objects.get_for_model(Attachment)
    assert audit_event.actor_id == response.wsgi_request.user.id
    assert audit_event.actor_email == response.wsgi_request.user.email


@pytest.mark.django_db
def test_delete_attachment_that_does_not_exist(
    api_client, summer_voucher: EmployerSummerVoucher
):
    inexistent_attachment_pk = uuid.uuid4()
    employment_contract_url = handle_attachment_url(
        summer_voucher, attachment_pk=inexistent_attachment_pk
    )
    response = api_client.delete(employment_contract_url)

    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.data == {"detail": "File not found."}


@pytest.mark.django_db
@override_settings(NEXT_PUBLIC_MOCK_FLAG=False)
def test_delete_attachment_for_submitted_application(
    api_client, submitted_summer_voucher, submitted_employment_contract_attachment
):
    attachment_delete_url = handle_attachment_url(
        submitted_summer_voucher, submitted_employment_contract_attachment.pk
    )

    response = api_client.delete(attachment_delete_url)

    assert response.status_code == status.HTTP_403_FORBIDDEN
    assert "Operation not allowed for this application status." in str(response.data)
    submitted_summer_voucher.refresh_from_db()
    assert submitted_summer_voucher.attachments.count() == 1


@pytest.mark.django_db
def test_get_attachment_for_submitted_application(
    api_client, submitted_summer_voucher, submitted_employment_contract_attachment
):
    attachment_url = handle_attachment_url(
        submitted_summer_voucher, submitted_employment_contract_attachment.pk
    )

    response = api_client.get(attachment_url)

    assert response.status_code == status.HTTP_200_OK


@pytest.mark.django_db
def test_get_attachment_for_staff_user(
    staff_client, submitted_summer_voucher, submitted_employment_contract_attachment
):
    attachment_url = handle_attachment_url(
        submitted_summer_voucher, submitted_employment_contract_attachment.pk
    )

    response = staff_client.get(attachment_url)

    assert response.status_code == status.HTTP_200_OK


@pytest.mark.django_db
def test_get_attachment_for_other_user(
    api_client2, submitted_summer_voucher, submitted_employment_contract_attachment
):
    attachment_url = handle_attachment_url(
        submitted_summer_voucher, submitted_employment_contract_attachment.pk
    )

    response = api_client2.get(attachment_url)

    assert response.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.django_db
@override_settings(NEXT_PUBLIC_MOCK_FLAG=False)
def test_upload_attachment_for_submitted_application(
    request, api_client, submitted_summer_voucher
):
    response = _upload_file(
        request,
        api_client,
        submitted_summer_voucher,
        "pdf",
        AttachmentType.EMPLOYMENT_CONTRACT,
    )
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert (
        "Attachments can be uploaded only for DRAFT or ADDITIONAL_INFORMATION_REQUESTED applications"
        in response.data
    )
    submitted_summer_voucher.refresh_from_db()
    assert submitted_summer_voucher.attachments.count() == 0


@pytest.mark.django_db
@override_settings(NEXT_PUBLIC_MOCK_FLAG=False)
def test_additional_attachment_for_submitted_application_creates_timeline_entry(
    request, api_client, submitted_summer_voucher
):
    with open(
        os.path.join(request.fspath.dirname, "data", "valid_pdf_file.pdf"), "rb"
    ) as valid_file:
        response = api_client.post(
            reverse(
                "v1:employersummervoucher-post-additional-attachment",
                kwargs={"pk": submitted_summer_voucher.pk},
            ),
            {
                "attachment_file": valid_file,
                "attachment_type": str(AttachmentType.PAYSLIP),
            },
            format="multipart",
        )

    assert response.status_code == status.HTTP_201_CREATED
    assert submitted_summer_voucher.attachments.count() == 1
    entry = TimelineActivityLog.objects.get(
        application_id=submitted_summer_voucher.application_id,
        action_type=ActionType.ATTACHMENT_ADDED,
    )
    assert entry.target_object_id == uuid.UUID(response.data["id"])


@pytest.mark.django_db
@override_settings(NEXT_PUBLIC_MOCK_FLAG=False)
def test_additional_attachment_moves_requested_application_to_provided(
    request, api_client, submitted_summer_voucher, settings, tmp_path
):
    settings.MEDIA_ROOT = tmp_path
    application = submitted_summer_voucher.application
    application.status = EmployerApplicationStatus.ADDITIONAL_INFORMATION_REQUESTED
    application.save()

    with open(
        os.path.join(request.fspath.dirname, "data", "valid_pdf_file.pdf"), "rb"
    ) as valid_file:
        response = api_client.post(
            reverse(
                "v1:employersummervoucher-post-additional-attachment",
                kwargs={"pk": submitted_summer_voucher.pk},
            ),
            {
                "attachment_file": valid_file,
                "attachment_type": str(AttachmentType.PAYSLIP),
            },
            format="multipart",
        )

    assert response.status_code == status.HTTP_201_CREATED
    application.refresh_from_db()
    assert (
        application.status == EmployerApplicationStatus.ADDITIONAL_INFORMATION_PROVIDED
    )
    attachment = submitted_summer_voucher.attachments.get()
    assert attachment.attachment_file.storage.exists(attachment.attachment_file.name)


@pytest.mark.django_db
@override_settings(NEXT_PUBLIC_MOCK_FLAG=False)
@pytest.mark.parametrize(
    "app_status",
    [
        EmployerApplicationStatus.DRAFT,
        EmployerApplicationStatus.PAYMENT_REVIEW,
        EmployerApplicationStatus.ACCEPTED_FOR_PAYMENT,
        EmployerApplicationStatus.RECEIVED_BY_PAYMENT_SYSTEM,
        EmployerApplicationStatus.ERROR_IN_PAYMENT,
        EmployerApplicationStatus.REJECTED,
        EmployerApplicationStatus.CANCELLED,
    ],
)
def test_additional_attachment_forbidden_for_disallowed_statuses(
    request, api_client, submitted_summer_voucher, app_status
):
    application = submitted_summer_voucher.application
    application.status = app_status
    application.save()

    with open(
        os.path.join(request.fspath.dirname, "data", "valid_pdf_file.pdf"), "rb"
    ) as valid_file:
        response = api_client.post(
            reverse(
                "v1:employersummervoucher-post-additional-attachment",
                kwargs={"pk": submitted_summer_voucher.pk},
            ),
            {
                "attachment_file": valid_file,
                "attachment_type": str(AttachmentType.PAYSLIP),
            },
            format="multipart",
        )

    assert response.status_code == status.HTTP_403_FORBIDDEN
    assert submitted_summer_voucher.attachments.count() == 0


@pytest.mark.django_db
@override_settings(NEXT_PUBLIC_MOCK_FLAG=False)
@pytest.mark.parametrize(
    "app_status",
    [
        EmployerApplicationStatus.SUBMITTED,
        EmployerApplicationStatus.ADDITIONAL_INFORMATION_REQUESTED,
        EmployerApplicationStatus.ADDITIONAL_INFORMATION_PROVIDED,
        EmployerApplicationStatus.APPLICATION_HANDLING,
    ],
)
def test_additional_attachment_allowed_for_active_write_statuses(
    request, api_client, submitted_summer_voucher, app_status
):
    application = submitted_summer_voucher.application
    application.status = app_status
    application.save()

    with open(
        os.path.join(request.fspath.dirname, "data", "valid_pdf_file.pdf"), "rb"
    ) as valid_file:
        response = api_client.post(
            reverse(
                "v1:employersummervoucher-post-additional-attachment",
                kwargs={"pk": submitted_summer_voucher.pk},
            ),
            {
                "attachment_file": valid_file,
                "attachment_type": str(AttachmentType.PAYSLIP),
            },
            format="multipart",
        )

    assert response.status_code == status.HTTP_201_CREATED
    assert submitted_summer_voucher.attachments.count() == 1


@pytest.mark.django_db
@override_settings(NEXT_PUBLIC_MOCK_FLAG=False)
@pytest.mark.parametrize(
    "app_status",
    [
        EmployerApplicationStatus.PAYMENT_REVIEW,
        EmployerApplicationStatus.ACCEPTED_FOR_PAYMENT,
        EmployerApplicationStatus.ADDITIONAL_INFORMATION_REQUESTED,
    ],
)
def test_handler_can_upload_additional_attachment_regardless_of_status(
    request, staff_client, submitted_summer_voucher, app_status
):
    application = submitted_summer_voucher.application
    application.status = app_status
    application.save()

    with open(
        os.path.join(request.fspath.dirname, "data", "valid_pdf_file.pdf"), "rb"
    ) as valid_file:
        response = staff_client.post(
            reverse(
                "v1:employersummervoucher-post-additional-attachment",
                kwargs={"pk": submitted_summer_voucher.pk},
            ),
            {
                "attachment_file": valid_file,
                "attachment_type": str(AttachmentType.PAYSLIP),
            },
            format="multipart",
        )

    assert response.status_code == status.HTTP_201_CREATED
    assert submitted_summer_voucher.attachments.count() == 1
    application.refresh_from_db()
    assert application.status == app_status


@pytest.mark.django_db
@override_settings(NEXT_PUBLIC_MOCK_FLAG=False)
def test_additional_attachment_is_removed_when_status_transition_fails(
    request, api_client, submitted_summer_voucher, settings, tmp_path, monkeypatch
):
    settings.MEDIA_ROOT = tmp_path
    application = submitted_summer_voucher.application
    application.status = EmployerApplicationStatus.ADDITIONAL_INFORMATION_REQUESTED
    application.save()

    def fail_status_transition(application_id):
        raise RuntimeError("status transition failed")

    monkeypatch.setattr(
        "applications.api.v1.views.mark_additional_info_provided",
        fail_status_transition,
    )

    with open(
        os.path.join(request.fspath.dirname, "data", "valid_pdf_file.pdf"), "rb"
    ) as valid_file:
        with pytest.raises(RuntimeError, match="status transition failed"):
            api_client.post(
                reverse(
                    "v1:employersummervoucher-post-additional-attachment",
                    kwargs={"pk": submitted_summer_voucher.pk},
                ),
                {
                    "attachment_file": valid_file,
                    "attachment_type": str(AttachmentType.PAYSLIP),
                },
                format="multipart",
            )

    assert not Attachment.objects.exists()
    assert list(tmp_path.iterdir()) == []
    application.refresh_from_db()
    assert (
        application.status == EmployerApplicationStatus.ADDITIONAL_INFORMATION_REQUESTED
    )


@pytest.mark.django_db(transaction=True)
@override_settings(NEXT_PUBLIC_MOCK_FLAG=False)
def test_concurrent_additional_attachments_respect_per_type_limit(
    request, api_client, user, summer_voucher, monkeypatch
):
    import threading

    from django.db import connections
    from rest_framework.test import APIClient

    summer_voucher.application.status = (
        EmployerApplicationStatus.ADDITIONAL_INFORMATION_REQUESTED
    )
    summer_voucher.application.save()

    for _ in range(AttachmentSerializer.MAX_ATTACHMENTS_PER_TYPE - 1):
        response = _upload_file(
            request, api_client, summer_voucher, "pdf", AttachmentType.PAYSLIP
        )
        assert response.status_code == status.HTTP_201_CREATED

    first_validation_complete = threading.Event()
    release_first_validation = threading.Event()
    second_validation_started = threading.Event()
    results = []
    errors = []
    results_lock = threading.Lock()
    original_is_valid = AttachmentSerializer.is_valid

    def synchronized_is_valid(serializer, *args, **kwargs):
        result = original_is_valid(serializer, *args, **kwargs)
        if threading.current_thread().name == "first-upload":
            first_validation_complete.set()
            if not release_first_validation.wait(timeout=10):
                raise TimeoutError("Timed out waiting to release first upload")
        else:
            second_validation_started.set()
        return result

    monkeypatch.setattr(AttachmentSerializer, "is_valid", synchronized_is_valid)
    upload_url = reverse(
        "v1:employersummervoucher-post-additional-attachment",
        kwargs={"pk": summer_voucher.pk},
    )
    upload_path = os.path.join(request.fspath.dirname, "data", "valid_pdf_file.pdf")
    session_data = dict(api_client.session)

    def upload():
        try:
            client = APIClient()
            client.force_authenticate(user)
            session = client.session
            session.update(session_data)
            session.save()
            with open(upload_path, "rb") as valid_file:
                response = client.post(
                    upload_url,
                    {
                        "attachment_file": valid_file,
                        "attachment_type": str(AttachmentType.PAYSLIP),
                    },
                    format="multipart",
                )
            with results_lock:
                results.append(response.status_code)
        except Exception as error:
            with results_lock:
                errors.append(error)
        finally:
            connections.close_all()

    first = threading.Thread(target=upload, name="first-upload")
    second = threading.Thread(target=upload, name="second-upload")
    first.start()
    assert first_validation_complete.wait(timeout=10)
    second.start()
    second_validated_before_release = second_validation_started.wait(timeout=1)
    release_first_validation.set()
    first.join(timeout=10)
    second.join(timeout=10)

    assert not first.is_alive()
    assert not second.is_alive()
    assert not errors
    assert not second_validated_before_release
    assert sorted(results) == [status.HTTP_201_CREATED, status.HTTP_400_BAD_REQUEST]
    assert (
        summer_voucher.attachments.filter(
            attachment_type=AttachmentType.PAYSLIP
        ).count()
        == AttachmentSerializer.MAX_ATTACHMENTS_PER_TYPE
    )


@pytest.mark.django_db
@override_settings(NEXT_PUBLIC_MOCK_FLAG=False)
@pytest.mark.parametrize(
    "attachment_type", [attachment_type for attachment_type in AttachmentType.values]
)
def test_handler_can_delete_draft_attachment(
    request, api_client, staff_client, summer_voucher, attachment_type
):
    """
    Handlers may delete attachments (also) from DRAFT applications.
    `api_client` (employer) uploads first; `staff_client` (handler) deletes.
    """
    _upload_file(request, api_client, summer_voucher, "pdf", attachment_type)
    attachment = Attachment.objects.first()
    attachment_delete_url = handle_attachment_url(summer_voucher, attachment.pk)

    response = staff_client.delete(attachment_delete_url)

    assert response.status_code == status.HTTP_204_NO_CONTENT
    assert not Attachment.objects.filter(pk=attachment.pk).exists()


@pytest.mark.django_db
@override_settings(NEXT_PUBLIC_MOCK_FLAG=False)
def test_handler_can_delete_submitted_attachment(
    staff_client, submitted_summer_voucher, submitted_employment_contract_attachment
):
    """
    Handlers may delete attachments from SUBMITTED applications (no status restriction).
    """
    attachment_delete_url = handle_attachment_url(
        submitted_summer_voucher, submitted_employment_contract_attachment.pk
    )
    response = staff_client.delete(attachment_delete_url)
    assert response.status_code == status.HTTP_204_NO_CONTENT
    assert not Attachment.objects.filter(
        pk=submitted_employment_contract_attachment.pk
    ).exists()


@pytest.mark.django_db
@override_settings(NEXT_PUBLIC_MOCK_FLAG=False)
def test_employer_cannot_delete_submitted_attachment(
    api_client, submitted_summer_voucher, submitted_employment_contract_attachment
):
    """
    Employers still cannot delete attachments from SUBMITTED applications.
    Regression guard: existing status restriction must not have been removed.
    """
    attachment_delete_url = handle_attachment_url(
        submitted_summer_voucher, submitted_employment_contract_attachment.pk
    )
    response = api_client.delete(attachment_delete_url)
    assert response.status_code == status.HTTP_403_FORBIDDEN
    assert Attachment.objects.filter(
        pk=submitted_employment_contract_attachment.pk
    ).exists()


@pytest.mark.django_db
@override_settings(NEXT_PUBLIC_MOCK_FLAG=False)
def test_employer_cannot_delete_additional_info_attachment(
    api_client, submitted_summer_voucher, submitted_employment_contract_attachment
):
    """
    Employers cannot delete attachments when the application is in
    ADDITIONAL_INFORMATION_REQUESTED status (only DRAFT is allowed).
    """
    submitted_summer_voucher.application.status = (
        EmployerApplicationStatus.ADDITIONAL_INFORMATION_REQUESTED
    )
    submitted_summer_voucher.application.save()
    attachment_delete_url = handle_attachment_url(
        submitted_summer_voucher, submitted_employment_contract_attachment.pk
    )
    response = api_client.delete(attachment_delete_url)
    assert response.status_code == status.HTTP_403_FORBIDDEN
    assert Attachment.objects.filter(
        pk=submitted_employment_contract_attachment.pk
    ).exists()


@pytest.mark.django_db
@override_settings(NEXT_PUBLIC_MOCK_FLAG=False)
def test_handler_can_upload_attachment(
    request, staff_user, staff_client, submitted_summer_voucher
):
    """
    Handlers may upload attachments to applications in any status (e.g. SUBMITTED).
    """
    response = _upload_file(
        request,
        staff_client,
        submitted_summer_voucher,
        "pdf",
        AttachmentType.EMPLOYMENT_CONTRACT,
    )
    assert response.status_code == status.HTTP_201_CREATED
    assert submitted_summer_voucher.attachments.count() == 1

    attachment = submitted_summer_voucher.attachments.first()
    assert attachment.author == staff_user
    assert response.data["author_name"] == staff_user.get_full_name()


@pytest.mark.django_db
@override_settings(NEXT_PUBLIC_MOCK_FLAG=False)
def test_handler_can_read_attachment(
    staff_client, submitted_summer_voucher, submitted_employment_contract_attachment
):
    """
    Handlers may read and download attachments.
    """
    attachment_get_url = handle_attachment_url(
        submitted_summer_voucher, submitted_employment_contract_attachment.pk
    )
    response = staff_client.get(attachment_get_url)
    assert response.status_code == status.HTTP_200_OK


@pytest.mark.django_db
@override_settings(NEXT_PUBLIC_MOCK_FLAG=False)
def test_unauthorized_employer_cannot_read_attachment(
    api_client2, submitted_summer_voucher, submitted_employment_contract_attachment
):
    """
    Employers from different companies cannot read/download attachments.
    """
    attachment_get_url = handle_attachment_url(
        submitted_summer_voucher, submitted_employment_contract_attachment.pk
    )
    response = api_client2.get(attachment_get_url)
    assert response.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.django_db
@override_settings(NEXT_PUBLIC_MOCK_FLAG=False)
@pytest.mark.parametrize(
    "app_status", [status for status in EmployerApplicationStatus.values]
)
def test_handler_can_upload_to_any_application_status(
    request, staff_client, summer_voucher, app_status
):
    """
    Handlers may upload attachments to applications in any status.
    """
    summer_voucher.application.status = app_status
    summer_voucher.application.save()

    response = _upload_file(
        request,
        staff_client,
        summer_voucher,
        "pdf",
        AttachmentType.EMPLOYMENT_CONTRACT,
    )
    assert response.status_code == status.HTTP_201_CREATED
    assert summer_voucher.attachments.count() == 1


@pytest.mark.django_db
@override_settings(NEXT_PUBLIC_MOCK_FLAG=False)
@pytest.mark.parametrize(
    "terminal_status",
    [
        EmployerApplicationStatus.ACCEPTED_FOR_PAYMENT,
        EmployerApplicationStatus.RECEIVED_BY_PAYMENT_SYSTEM,
        EmployerApplicationStatus.CANCELLED,
        EmployerApplicationStatus.REJECTED,
    ],
)
def test_handler_cannot_delete_attachment_from_terminal_application(
    request, staff_client, summer_voucher, api_client, terminal_status
):
    """
    Handlers may NOT delete attachments from terminal applications
    (ACCEPTED_FOR_PAYMENT, RECEIVED_BY_PAYMENT_SYSTEM, CANCELLED, REJECTED)
    — all are fully handled terminal states where attachments serve as proof.
    """
    _upload_file(
        request, api_client, summer_voucher, "pdf", AttachmentType.EMPLOYMENT_CONTRACT
    )
    summer_voucher.application.status = terminal_status
    summer_voucher.application.save()
    attachment = Attachment.objects.first()
    response = staff_client.delete(handle_attachment_url(summer_voucher, attachment.pk))
    assert response.status_code == status.HTTP_403_FORBIDDEN
    assert Attachment.objects.filter(pk=attachment.pk).exists()
