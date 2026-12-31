import json
import re
import unicodedata
import uuid
from datetime import date, timedelta
from difflib import SequenceMatcher
from typing import List, NamedTuple, Optional
from unittest import mock
from urllib.parse import urlparse

import factory.random
import pytest
from auditlog.models import LogEntry
from dateutil.relativedelta import relativedelta
from django.contrib.contenttypes.models import ContentType
from django.core import mail
from django.template import Context, Template
from django.test import override_settings
from django.utils import timezone, translation
from django.utils.html import strip_tags
from django.utils.timezone import localdate
from freezegun import freeze_time
from rest_framework import serializers, status
from rest_framework.reverse import reverse
from rest_framework.test import APIClient

from applications.api.v1.serializers import YouthApplicationSerializer
from applications.enums import (
    AdditionalInfoUserReason,
    EmailTemplateType,
    get_supported_languages,
    YouthApplicationRejectedReason,
    YouthApplicationStatus,
)
from applications.models import (
    EmailTemplate,
    YouthApplication,
    YouthSummerVoucher,
)
from applications.tests.data.mock_vtj import (
    mock_vtj_person_id_query_found_content,
    mock_vtj_person_id_query_not_found_content,
)
from common.tests.conftest import (
    api_client,
)
from common.tests.conftest import (
    unauthenticated_api_client as unauth_api_client,
)
from common.tests.factories import (
    AcceptableYouthApplicationFactory,
    AcceptedYouthApplicationFactory,
    AdditionalInfoProvidedYouthApplicationFactory,
    AdditionalInfoRequestedYouthApplicationFactory,
    AwaitingManualProcessingYouthApplicationFactory,
    EmployerApplicationFactory,
    EmployerSummerVoucherFactory,
    InactiveNeedAdditionalInfoYouthApplicationFactory,
    InactiveNoNeedAdditionalInfoYouthApplicationFactory,
    InactiveYouthApplicationFactory,
    RejectedYouthApplicationFactory,
    YouthApplicationFactory,
)
from common.tests.utils import get_random_social_security_number_for_year
from common.urls import (
    get_accept_url,
    get_activation_url,
    get_additional_info_url,
    get_create_without_ssn_url,
    get_detail_url,
    get_list_url,
    get_processing_url,
    RedirectTo,
    reverse_youth_application_action,
)
from common.utils import mask_social_security_number
from shared.common.lang_test_utils import (
    assert_email_body_language,
    assert_email_subject_language,
)
from shared.common.tests.conftest import (
    staff_client,
    staff_superuser_client,
    superuser_client,
)
from shared.common.tests.factories import UserFactory
from shared.common.tests.names import INVALID_NAMES, VALID_NAMES
from shared.common.tests.test_validators import get_invalid_postcode_values
from shared.common.tests.utils import normalize_whitespace
from verification_tokens.models import VerificationToken

# YouthApplication's fields that are validated as names
YOUTH_APPLICATION_NAME_FIELDS = ["first_name", "last_name", "school"]

# Mandatory fields of YouthSummerVoucher in youth summer voucher email
MANDATORY_YOUTH_SUMMER_VOUCHER_FIELDS_IN_VOUCHER_EMAIL = [
    "employer_summer_voucher_application_end_date_localized_string",
    "min_work_compensation_with_euro_sign",
    "min_work_hours",
    "summer_job_period_localized_string",
    "user_showable_serial_number",
    "voucher_value_with_euro_sign",
    "year",
]

# Mandatory fields of YouthApplication in youth summer voucher email
MANDATORY_YOUTH_APPLICATION_FIELDS_IN_VOUCHER_EMAIL = [
    "email",
    "first_name",
    "last_name",
    "phone_number",
    "postcode",
    "school",
]


def create_same_person_previous_year_accepted_application(
    app: YouthApplication,
) -> YouthApplication:
    with freeze_time(app.created_at - relativedelta(years=1)):
        result = AcceptedYouthApplicationFactory(
            first_name=app.first_name,
            last_name=app.last_name,
            social_security_number=app.social_security_number,
            email=app.email,
        )
    result.refresh_from_db()
    assert result.email == app.email
    assert result.social_security_number == app.social_security_number
    assert result.created_at.year == app.created_at.year - 1
    assert result.status == YouthApplicationStatus.ACCEPTED
    return result


def get_random_pk() -> uuid.UUID:
    return uuid.uuid4()


def get_test_additional_info() -> dict:
    return {
        "additional_info_user_reasons": [AdditionalInfoUserReason.UNDERAGE_OR_OVERAGE],
        "additional_info_description": "Test text",
    }


def authorize_youth_application_session(client, youth_application):
    session = client.session
    session[f"verified_youth_application_{youth_application.pk}"] = True
    session.save()


def get_test_handling_data() -> dict:
    return {
        "encrypted_handler_vtj_json": json.loads(
            mock_vtj_person_id_query_not_found_content(test="This is a test")
        )
    }


def get_required_fields() -> List[str]:
    """
    Required fields of a youth application.
    """
    return [
        "first_name",
        "last_name",
        "social_security_number",
        "school",
        "is_unlisted_school",
        "email",
        "phone_number",
        "postcode",
        "target_group",
    ]


def get_optional_fields() -> List[str]:
    """
    Optional fields of a youth application.
    """
    return [
        "language",
    ]


def get_write_only_fields() -> List[str]:
    """
    Write-only fields of a youth application.

    NOTE: These fields are not readable.
    """
    return [
        "request_additional_information",
    ]


def get_read_only_fields() -> List[str]:
    """
    Read-only fields of a youth application.
    """
    return [
        "id",
        "creator",
        "created_at",
        "modified_at",
        "receipt_confirmed_at",
        "encrypted_original_vtj_json",
        "encrypted_handler_vtj_json",
        "status",
        "handler",
        "assignee",
        "handled_at",
        "additional_info_user_reasons",
        "additional_info_description",
        "additional_info_provided_at",
        "non_vtj_birthdate",
        "non_vtj_home_municipality",
        "is_vtj_data_restricted",
        "employer_applications",
        "attachments",
    ]


def get_handler_fields() -> List[str]:
    """
    Fields that should be viewable by a youth application's handler.
    """
    return get_required_fields() + get_optional_fields() + get_read_only_fields()


def test_youth_application_encrypted_fields():
    """
    Test that YouthApplication's encrypted fields are categorized correctly.

    If this test breaks then check and update the following:
     - YouthApplication's fields
     - This test itself if YouthApplication's fields change
     - YouthApplicationSerializer.Meta.read_only_fields
     - YouthApplicationSerializer.Meta.vtj_data_fields
    """
    # Explicitly ensure "encrypted_(original|handler)_vtj_json" are in vtj_data_fields
    assert (
        "encrypted_original_vtj_json" in YouthApplicationSerializer.Meta.vtj_data_fields
    )
    assert (
        "encrypted_handler_vtj_json" in YouthApplicationSerializer.Meta.vtj_data_fields
    )

    for field in YouthApplication._meta.get_fields():
        field_type = field.get_internal_type()
        # Check all encrypted fields of YouthApplication
        if (
            "encrypted" in field_type.lower()  # e.g. "EncryptedCharField"
            or "encrypted" in field.name.lower()  # e.g. "encrypted_original_vtj_json"
        ):
            # YouthApplication's encrypted read-only fields should be in vtj_data_fields
            if field.name in YouthApplicationSerializer.Meta.read_only_fields:
                assert field.name in YouthApplicationSerializer.Meta.vtj_data_fields
            else:
                # Because the applicant gives the social security number it can be
                # returned to them
                assert field.name in [
                    "encrypted_social_security_number",
                    "social_security_number",
                ]


def test_youth_application_serializer_fields():
    """
    Test that YouthApplicationSerializer's fields are all handled and
    categorized into required/soptional/write-only/read-only partitions. Also
    test that handler views' show all fields except write-only fields.

    If this test breaks then update the following:
     - get_required_fields()
     - get_optional_fields()
     - get_write_only_fields()
     - get_read_only_fields()
     - get_handler_fields()
     - YouthApplicationSerializer.Meta.read_only_fields
     - YouthApplicationSerializer.Meta.fields
    """
    assert len(set(get_required_fields())) == len(get_required_fields())
    assert len(set(get_optional_fields())) == len(get_optional_fields())
    assert len(set(get_write_only_fields())) == len(get_write_only_fields())
    assert len(set(get_read_only_fields())) == len(get_read_only_fields())
    assert len(set(get_handler_fields())) == len(get_handler_fields())
    assert len(set(YouthApplicationSerializer.Meta.read_only_fields)) == len(
        YouthApplicationSerializer.Meta.read_only_fields
    )
    assert len(set(YouthApplicationSerializer.Meta.fields)) == len(
        YouthApplicationSerializer.Meta.fields
    )
    assert set(get_required_fields()).isdisjoint(set(get_optional_fields()))
    assert set(get_required_fields()).isdisjoint(set(get_write_only_fields()))
    assert set(get_required_fields()).isdisjoint(set(get_read_only_fields()))
    assert set(get_optional_fields()).isdisjoint(set(get_write_only_fields()))
    assert set(get_optional_fields()).isdisjoint(set(get_read_only_fields()))
    assert set(get_write_only_fields()).isdisjoint(set(get_read_only_fields()))
    assert set(get_required_fields()).issubset(set(get_handler_fields()))
    assert set(get_optional_fields()).issubset(set(get_handler_fields()))
    assert set(get_read_only_fields()).issubset(set(get_handler_fields()))
    assert set(get_write_only_fields()).isdisjoint(set(get_handler_fields()))
    assert (
        get_required_fields() + get_optional_fields() + get_read_only_fields()
        == get_handler_fields()
    )
    assert set(YouthApplicationSerializer.Meta.read_only_fields) == set(
        get_read_only_fields()
    )
    assert set(YouthApplicationSerializer.Meta.fields) == (
        set(get_handler_fields()) | set(get_write_only_fields())
    )


def get_test_vtj_json() -> dict:
    return {"first_name": "Maija", "last_name": "Meikäläinen"}


@pytest.mark.django_db
@pytest.mark.parametrize(
    "http_method,action",
    [
        (http_method, action)
        for http_method in [
            "delete",
            "get",
            "patch",
            "post",
            "put",
        ]
        for action in [
            "accept",
            "activate",
            "additional-info",
            "create-without-ssn",
            "detail",
            "list",
            "process",
            "reject",
            "resend-voucher",
        ]
        # Leave out the allowed combinations
        if (http_method, action)
        not in [
            ("get", "activate"),
            ("get", "detail"),
            ("get", "list"),
            ("get", "process"),
            ("patch", "accept"),
            ("patch", "reject"),
            ("post", "additional-info"),
            ("post", "create-without-ssn"),
            ("post", "list"),
            ("post", "resend-voucher"),
        ]
    ],
)
@pytest.mark.parametrize("mock_flag", [False, True])
@pytest.mark.parametrize(
    "client_fixture_func",
    [
        unauth_api_client,
        api_client,
        staff_superuser_client,
    ],
)
def test_youth_applications_not_allowed_methods(
    request,
    youth_application,
    settings,
    mock_flag,
    client_fixture_func,
    http_method,
    action,
):
    settings.NEXT_PUBLIC_MOCK_FLAG = mock_flag
    client_fixture = request.getfixturevalue(client_fixture_func.__name__)
    client_http_method_func = getattr(client_fixture, http_method)

    if action == "list":
        endpoint_url = get_list_url()
    elif action == "create-without-ssn":
        endpoint_url = get_create_without_ssn_url()
    else:
        endpoint_url = reverse_youth_application_action(action, pk=youth_application.pk)

    log_entry_count_before_method_call = LogEntry.objects.count()
    response = client_http_method_func(endpoint_url)
    assert response.status_code == status.HTTP_405_METHOD_NOT_ALLOWED
    assert LogEntry.objects.count() == log_entry_count_before_method_call


@pytest.mark.django_db
@pytest.mark.parametrize(
    "mock_flag,client_fixture_func,expected_status_code,expected_redirect_to",
    [
        # Without mock flag
        (False, unauth_api_client, 302, RedirectTo.adfs_login),
        (False, api_client, 302, RedirectTo.handler_403),
        (False, staff_client, 302, RedirectTo.handler_process),
        (False, superuser_client, 302, RedirectTo.handler_process),
        # With mock flag
        (True, unauth_api_client, 302, RedirectTo.adfs_login),
        (True, api_client, 302, RedirectTo.handler_process),
        (True, staff_client, 302, RedirectTo.handler_process),
        (True, superuser_client, 302, RedirectTo.handler_process),
    ],
)
def test_youth_applications_process_valid_pk(
    request,
    youth_application,
    settings,
    mock_flag,
    client_fixture_func,
    expected_status_code,
    expected_redirect_to,
):
    assert (expected_status_code == status.HTTP_302_FOUND) == (
        expected_redirect_to is not None
    )
    settings.NEXT_PUBLIC_MOCK_FLAG = mock_flag
    client_fixture = request.getfixturevalue(client_fixture_func.__name__)
    response = client_fixture.get(get_processing_url(pk=youth_application.pk))
    assert response.status_code == expected_status_code
    if response.status_code == status.HTTP_302_FOUND:
        assert response.url == RedirectTo.get_redirect_url(
            expected_redirect_to, "process", youth_application.pk
        )


@override_settings(NEXT_PUBLIC_DISABLE_VTJ=True)
@pytest.mark.django_db
@pytest.mark.parametrize(
    "mock_flag,client_fixture_func,expected_status_code,expected_redirect_to",
    [
        # Without mock flag
        (False, unauth_api_client, 302, RedirectTo.adfs_login),
        (False, api_client, 302, RedirectTo.handler_403),
        (False, staff_client, 200, None),
        (False, superuser_client, 200, None),
        # With mock flag
        (True, unauth_api_client, 302, RedirectTo.adfs_login),
        (True, api_client, 200, None),
        (True, staff_client, 200, None),
        (True, superuser_client, 200, None),
    ],
)
def test_youth_applications_detail_valid_pk(
    request,
    youth_application,
    settings,
    mock_flag,
    client_fixture_func,
    expected_status_code,
    expected_redirect_to,
):
    assert (expected_status_code == status.HTTP_302_FOUND) == (
        expected_redirect_to is not None
    )
    settings.NEXT_PUBLIC_MOCK_FLAG = mock_flag
    client_fixture = request.getfixturevalue(client_fixture_func.__name__)
    response = client_fixture.get(get_detail_url(pk=youth_application.pk))
    assert response.status_code == expected_status_code
    if response.status_code == status.HTTP_302_FOUND:
        assert response.url == RedirectTo.get_redirect_url(
            expected_redirect_to, "detail", youth_application.pk
        )


@pytest.mark.django_db
@pytest.mark.parametrize(
    "mock_flag,client_fixture_func,expected_status_code,expected_redirect_to",
    [
        # Without mock flag
        (False, unauth_api_client, 302, RedirectTo.adfs_login),
        (False, api_client, 302, RedirectTo.handler_403),
        (False, staff_client, 404, None),
        (False, superuser_client, 404, None),
        # With mock flag
        (True, unauth_api_client, 302, RedirectTo.adfs_login),
        (True, api_client, 404, None),
        (True, staff_client, 404, None),
        (True, superuser_client, 404, None),
    ],
)
@pytest.mark.parametrize(
    "action,method",
    [
        ("accept", "patch"),
        ("detail", "get"),
        ("process", "get"),
        ("reject", "patch"),
    ],
)
def test_youth_applications_adfs_login_enforced_action_unused_pk(
    request,
    settings,
    mock_flag,
    action,
    method,
    client_fixture_func,
    expected_status_code,
    expected_redirect_to,
):
    assert (expected_status_code == status.HTTP_302_FOUND) == (
        expected_redirect_to is not None
    )
    unused_pk = get_random_pk()
    settings.NEXT_PUBLIC_MOCK_FLAG = mock_flag
    client_fixture = request.getfixturevalue(client_fixture_func.__name__)
    client_http_method_func = getattr(client_fixture, method)
    endpoint_url = reverse_youth_application_action(action, unused_pk)
    response = client_http_method_func(endpoint_url)
    assert response.status_code == expected_status_code
    if response.status_code == status.HTTP_302_FOUND:
        assert response.url == RedirectTo.get_redirect_url(
            expected_redirect_to, action, unused_pk
        )


@pytest.mark.django_db
@pytest.mark.parametrize("mock_flag", [False, True])
@pytest.mark.parametrize("action", ["activate", "status"])
@pytest.mark.parametrize(
    "client_fixture_func",
    [unauth_api_client, api_client, staff_client, superuser_client],
)
def test_youth_applications_public_action_unused_pk(
    request,
    settings,
    mock_flag,
    action,
    client_fixture_func,
):
    unused_pk = get_random_pk()
    settings.NEXT_PUBLIC_MOCK_FLAG = mock_flag
    client_fixture = request.getfixturevalue(client_fixture_func.__name__)
    endpoint_url = reverse_youth_application_action(action, unused_pk)
    response = client_fixture.get(endpoint_url)
    assert response.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.django_db
@pytest.mark.parametrize(
    "youth_application_status",
    [
        YouthApplicationStatus.ADDITIONAL_INFORMATION_REQUESTED.value,
        YouthApplicationStatus.ADDITIONAL_INFORMATION_PROVIDED.value,
    ],
)
@pytest.mark.parametrize("mock_flag", [False, True])
@pytest.mark.parametrize(
    "client_fixture_func",
    [unauth_api_client, api_client, staff_client, superuser_client],
)
def test_youth_applications_status_valid_pk(
    request,
    settings,
    youth_application_status,
    mock_flag,
    client_fixture_func,
):
    settings.NEXT_PUBLIC_MOCK_FLAG = mock_flag
    client_fixture = request.getfixturevalue(client_fixture_func.__name__)
    youth_application = YouthApplicationFactory.create(status=youth_application_status)
    endpoint_url = reverse_youth_application_action("status", youth_application.pk)
    response = client_fixture.get(endpoint_url)
    assert response.status_code == status.HTTP_200_OK
    assert response["Content-Type"] == "application/json"
    assert response.json() == {"status": youth_application_status}


@pytest.mark.django_db
@override_settings(NEXT_PUBLIC_MOCK_FLAG=True)
@pytest.mark.parametrize("field", get_handler_fields())
def test_youth_applications_detail_response_field(api_client, youth_application, field):
    response = api_client.get(get_detail_url(pk=youth_application.pk))
    assert field in response.data


@pytest.mark.django_db
@override_settings(NEXT_PUBLIC_MOCK_FLAG=True)
def test_youth_applications_detail_response_includes_summer_voucher_serial_number(
    api_client,
):
    youth_application = AcceptedYouthApplicationFactory.create()

    response = api_client.get(get_detail_url(pk=youth_application.pk))

    assert response.data["summer_voucher_serial_number"] == (
        youth_application.youth_summer_voucher.user_showable_serial_number
    )


@pytest.mark.django_db
@override_settings(NEXT_PUBLIC_MOCK_FLAG=True)
@pytest.mark.parametrize(
    "youth_application_factory,expect_encrypted_handler_vtj_json_update",
    [
        (InactiveYouthApplicationFactory, True),
        (AwaitingManualProcessingYouthApplicationFactory, True),
        (AdditionalInfoRequestedYouthApplicationFactory, True),
        (AdditionalInfoProvidedYouthApplicationFactory, True),
        (AcceptedYouthApplicationFactory, False),
        (RejectedYouthApplicationFactory, False),
    ],
)
def test_youth_applications_detail_update_encrypted_handler_vtj_json(
    api_client, youth_application_factory, expect_encrypted_handler_vtj_json_update
):
    youth_application = youth_application_factory.create()
    old_encrypted_handler_vtj_json = youth_application.encrypted_handler_vtj_json

    with mock.patch(
        "applications.services.VTJService.fetch_vtj_json",
        return_value='{"test": "override"}',
    ) as mock_fetch_vtj_json:
        response = api_client.get(get_detail_url(pk=youth_application.pk))
        if expect_encrypted_handler_vtj_json_update:
            mock_fetch_vtj_json.assert_called_once()
        else:
            mock_fetch_vtj_json.assert_not_called()

    youth_application.refresh_from_db()

    if expect_encrypted_handler_vtj_json_update:
        assert response.data["encrypted_handler_vtj_json"] == {"test": "override"}
        assert youth_application.encrypted_handler_vtj_json == '{"test": "override"}'
    else:
        assert response.data["encrypted_handler_vtj_json"] == (
            json.loads(old_encrypted_handler_vtj_json)
            if old_encrypted_handler_vtj_json
            else {}
        )
        assert (
            youth_application.encrypted_handler_vtj_json
            == old_encrypted_handler_vtj_json
        )


@pytest.mark.django_db
@override_settings(NEXT_PUBLIC_MOCK_FLAG=True)
@pytest.mark.parametrize(
    "username,user_pk,expected_end_user",
    [
        parameter_values
        for user_pk in ["1234"]
        for ad_login_uuid in ["a9c9ecc3-67db-4b13-bf55-48552787b1c8"]  # random
        for parameter_values in [
            # Username is not a UUID
            ("", user_pk, user_pk),
            ("test@example.com", user_pk, user_pk),
            ("Matti Meikäläinen", user_pk, user_pk),
            (ad_login_uuid + "5", user_pk, user_pk),
            (ad_login_uuid[:-1], user_pk, user_pk),
            # Username is a UUID
            (ad_login_uuid, user_pk, ad_login_uuid),
        ]
    ],
)
def test_youth_applications_detail_fetch_vtj_json_end_user(
    api_client, username, user_pk, expected_end_user
):
    user = UserFactory(pk=user_pk, username=username)
    user.refresh_from_db()
    assert str(user.pk) == user_pk
    api_client.force_authenticate(user=user)

    youth_application = AwaitingManualProcessingYouthApplicationFactory.create()

    with mock.patch(
        "applications.services.VTJService.fetch_vtj_json",
        return_value='{"test": "override"}',
    ) as mock_fetch_vtj_json:
        api_client.get(get_detail_url(pk=youth_application.pk))
        mock_fetch_vtj_json.assert_called_once_with(
            youth_application, end_user=expected_end_user
        )


@override_settings(
    NEXT_PUBLIC_MOCK_FLAG=False,
    NEXT_PUBLIC_DISABLE_VTJ=False,
)
@pytest.mark.django_db
def test_youth_application_post_fetch_vtj_json_empty_end_user(api_client):
    youth_application = InactiveNoNeedAdditionalInfoYouthApplicationFactory.build()
    data = YouthApplicationSerializer(youth_application).data
    with mock.patch(
        "applications.services.VTJService.fetch_vtj_json",
        return_value=youth_application.encrypted_original_vtj_json,
    ) as mock_fetch_vtj_json:
        response = api_client.post(get_list_url(), data)
        assert response.status_code == status.HTTP_201_CREATED
        # Note: application is not created yet in the post test, so it will be the newly created instance.
        # We can use mock.ANY or capture it if needed, but the first arg is the application.
        mock_fetch_vtj_json.assert_called_once_with(mock.ANY, end_user="")


@pytest.mark.django_db
@override_settings(NEXT_PUBLIC_MOCK_FLAG=True)
@pytest.mark.parametrize(
    "vtj_json_field_name", YouthApplicationSerializer.Meta.vtj_data_fields
)
@pytest.mark.parametrize(
    "input_vtj_json_field_value,expected_output_vtj_json_field_value",
    [
        (None, {}),
        ("", {}),
        (json.dumps(get_test_vtj_json()), get_test_vtj_json()),
    ],
)
def test_youth_applications_detail_vtj_data_fields(
    api_client,
    vtj_json_field_name,
    input_vtj_json_field_value,
    expected_output_vtj_json_field_value,
):
    YouthApplication._meta.get_field(vtj_json_field_name)  # Check that field exists
    app = YouthApplicationFactory.create(
        **{vtj_json_field_name: input_vtj_json_field_value}
    )
    response = api_client.get(get_detail_url(pk=app.pk))
    output_vtj_json_field_value = response.data[vtj_json_field_name]
    assert output_vtj_json_field_value == expected_output_vtj_json_field_value


@pytest.mark.django_db
@pytest.mark.parametrize("disable_vtj", [False, True])
def test_youth_applications_activate_unexpired_inactive_with_rejection(
    api_client,
    make_youth_application_activation_link_unexpired,
    settings,
    disable_vtj,
):
    settings.NEXT_PUBLIC_DISABLE_VTJ = disable_vtj

    app: YouthApplication = InactiveNeedAdditionalInfoYouthApplicationFactory()

    assert not app.has_youth_summer_voucher
    assert not app.is_active
    assert not app.has_activation_link_expired

    RejectedYouthApplicationFactory.create(
        email=app.email,
        social_security_number=app.social_security_number,
    )

    response = api_client.get(get_activation_url(app.pk))

    assert response.status_code == status.HTTP_302_FOUND
    assert response.url == app.additional_info_verification_page_url()

    app.refresh_from_db()

    assert not app.has_youth_summer_voucher
    assert app.is_active
    assert app.status == YouthApplicationStatus.ADDITIONAL_INFORMATION_REQUESTED
    assert app.handler is None
    assert app.handled_at is None


@pytest.mark.django_db
@override_settings(NEXT_PUBLIC_DISABLE_VTJ=False)
@pytest.mark.parametrize("application_year", [2022, 2023, 2024])
@pytest.mark.parametrize("applicant_age", [15, 16, 17, 18])
@pytest.mark.parametrize("is_helsinkian", [False, True])
@pytest.mark.parametrize("attends_helsinkian_school", [False, True])
@pytest.mark.parametrize("is_alive", [False, True])
def test_youth_applications_activate_unexpired_inactive__vtj_enabled(
    api_client,
    make_youth_application_activation_link_unexpired,
    application_year,
    applicant_age,
    is_helsinkian,
    attends_helsinkian_school,
    is_alive,
):
    social_security_number = get_random_social_security_number_for_year(
        year=application_year - applicant_age
    )
    application_date = date(year=application_year, month=5, day=1)

    with freeze_time(application_date):
        app: YouthApplication = (
            InactiveNoNeedAdditionalInfoYouthApplicationFactory.build(
                is_unlisted_school=not attends_helsinkian_school,
                social_security_number=social_security_number,
                encrypted_handler_vtj_json=None,
            )
        )
        app.encrypted_original_vtj_json = mock_vtj_person_id_query_found_content(
            first_name=app.first_name,
            last_name=app.last_name,
            social_security_number=app.social_security_number,
            is_alive=is_alive,
            is_home_municipality_helsinki=is_helsinkian,
        )
        app.save()
        app.refresh_from_db()

    create_same_person_previous_year_accepted_application(app)

    # Make sure the source object is set up correctly
    assert not app.is_active
    assert not app.has_activation_link_expired
    assert app.is_unlisted_school == (not attends_helsinkian_school)
    assert app.is_applicant_dead_according_to_vtj == (not is_alive)
    assert app.is_social_security_number_valid_according_to_vtj
    assert app.is_last_name_as_in_vtj
    assert app.created_at.year == application_year
    assert (app.created_at.year - app.birthdate.year) == applicant_age
    assert not app.has_youth_summer_voucher

    with freeze_time(application_date):
        response = api_client.get(get_activation_url(app.pk))

    assert response.status_code == status.HTTP_302_FOUND
    app.refresh_from_db()

    if is_alive and is_helsinkian and applicant_age in [16, 17]:
        assert response.url == app.accepted_page_url()
        assert app.status == YouthApplicationStatus.ACCEPTED
    else:
        assert response.url == app.additional_info_verification_page_url()
        assert app.status == YouthApplicationStatus.ADDITIONAL_INFORMATION_REQUESTED


@pytest.mark.django_db
@override_settings(NEXT_PUBLIC_DISABLE_VTJ=True)
@pytest.mark.parametrize("application_year", [2022, 2023, 2024])
@pytest.mark.parametrize("applicant_age", [15, 16, 17, 18])
@pytest.mark.parametrize("is_helsinkian", [False, True])
@pytest.mark.parametrize("attends_helsinkian_school", [False, True])
def test_youth_applications_activate_unexpired_inactive__vtj_disabled(
    api_client,
    make_youth_application_activation_link_unexpired,
    settings,
    application_year,
    applicant_age,
    is_helsinkian,
    attends_helsinkian_school,
):
    social_security_number = get_random_social_security_number_for_year(
        year=application_year - applicant_age
    )
    application_date = date(year=application_year, month=5, day=1)

    with freeze_time(application_date):
        app: YouthApplication = InactiveNoNeedAdditionalInfoYouthApplicationFactory(
            is_unlisted_school=not attends_helsinkian_school,
            social_security_number=social_security_number,
            encrypted_original_vtj_json=None,
            encrypted_handler_vtj_json=None,
        )
        app.refresh_from_db()

    create_same_person_previous_year_accepted_application(app)

    # Make sure the source object is set up correctly
    assert not app.is_active
    assert not app.has_activation_link_expired
    assert app.is_unlisted_school == (not attends_helsinkian_school)
    assert app.created_at.year == application_year
    assert (app.created_at.year - app.birthdate.year) == applicant_age
    assert not app.has_youth_summer_voucher

    with freeze_time(application_date):
        response = api_client.get(get_activation_url(app.pk))

    assert response.status_code == status.HTTP_302_FOUND
    app.refresh_from_db()

    assert response.url == app.additional_info_verification_page_url()
    assert app.status == YouthApplicationStatus.ADDITIONAL_INFORMATION_REQUESTED

    assert app.encrypted_original_vtj_json is None
    assert app.encrypted_handler_vtj_json is None


@pytest.mark.django_db
@pytest.mark.parametrize("disable_vtj", [False, True])
@pytest.mark.parametrize("mock_flag", [False, True])
@pytest.mark.parametrize("rejected_application_exists", [False, True])
@pytest.mark.parametrize(
    "youth_application_factory",
    [
        AwaitingManualProcessingYouthApplicationFactory,
        AdditionalInfoRequestedYouthApplicationFactory,
    ],
)
def test_youth_applications_activate_unexpired_active(
    api_client,
    make_youth_application_activation_link_unexpired,
    settings,
    disable_vtj,
    mock_flag,
    rejected_application_exists,
    youth_application_factory,
):
    settings.NEXT_PUBLIC_DISABLE_VTJ = disable_vtj
    settings.NEXT_PUBLIC_MOCK_FLAG = mock_flag
    active_youth_application = youth_application_factory()
    old_status = active_youth_application.status
    old_handler = active_youth_application.handler
    old_handled_at = active_youth_application.handled_at

    create_same_person_previous_year_accepted_application(active_youth_application)

    # Make sure the source object is set up correctly
    assert active_youth_application.is_active
    assert not active_youth_application.has_activation_link_expired
    assert not active_youth_application.has_additional_info
    assert not active_youth_application.has_youth_summer_voucher

    if rejected_application_exists:
        RejectedYouthApplicationFactory.create(
            email=active_youth_application.email,
            social_security_number=active_youth_application.social_security_number,
        )

    response = api_client.get(get_activation_url(active_youth_application.pk))

    assert response.status_code == status.HTTP_302_FOUND

    if (
        active_youth_application.status
        == YouthApplicationStatus.ADDITIONAL_INFORMATION_REQUESTED
    ):
        assert (
            response.url
            == active_youth_application.additional_info_verification_page_url()
        )
    else:
        assert response.url == active_youth_application.already_activated_page_url()

    active_youth_application.refresh_from_db()
    assert not active_youth_application.has_youth_summer_voucher
    assert active_youth_application.is_active
    assert active_youth_application.status == old_status
    assert active_youth_application.handler == old_handler
    assert active_youth_application.handled_at == old_handled_at


@pytest.mark.django_db
@override_settings(NEXT_PUBLIC_DISABLE_VTJ=False)
@pytest.mark.parametrize("language", get_supported_languages())
@pytest.mark.parametrize("rejected_application_exists", [False, True])
@pytest.mark.parametrize(
    "youth_application_factory,need_additional_info",
    [
        (InactiveNoNeedAdditionalInfoYouthApplicationFactory, False),
        (InactiveNeedAdditionalInfoYouthApplicationFactory, True),
    ],
)
def test_youth_applications_activate_expired_inactive(
    api_client,
    make_youth_application_activation_link_expired,
    language,
    rejected_application_exists,
    youth_application_factory,
    need_additional_info,
):
    inactive_youth_application = youth_application_factory(language=language)
    create_same_person_previous_year_accepted_application(inactive_youth_application)

    old_status = inactive_youth_application.status

    # Make sure the source object is set up correctly
    assert not inactive_youth_application.is_active
    assert inactive_youth_application.has_activation_link_expired
    assert inactive_youth_application.language == language
    assert inactive_youth_application.need_additional_info == need_additional_info
    assert not inactive_youth_application.has_additional_info
    assert not inactive_youth_application.has_youth_summer_voucher

    if rejected_application_exists:
        RejectedYouthApplicationFactory.create(
            email=inactive_youth_application.email,
            social_security_number=inactive_youth_application.social_security_number,
        )

    response = api_client.get(get_activation_url(inactive_youth_application.pk))

    assert response.status_code == status.HTTP_302_FOUND
    assert response.url == inactive_youth_application.expired_page_url()

    inactive_youth_application.refresh_from_db()
    assert not inactive_youth_application.has_youth_summer_voucher
    assert not inactive_youth_application.is_active
    assert inactive_youth_application.status == old_status
    assert inactive_youth_application.handler is None
    assert inactive_youth_application.handled_at is None


@pytest.mark.django_db
@pytest.mark.parametrize("disable_vtj", [False, True])
@pytest.mark.parametrize("mock_flag", [False, True])
@pytest.mark.parametrize("rejected_application_exists", [False, True])
@pytest.mark.parametrize(
    "youth_application_factory",
    [
        AwaitingManualProcessingYouthApplicationFactory,
        AdditionalInfoRequestedYouthApplicationFactory,
    ],
)
def test_youth_applications_activate_expired_active(
    api_client,
    make_youth_application_activation_link_expired,
    settings,
    disable_vtj,
    mock_flag,
    rejected_application_exists,
    youth_application_factory,
):
    settings.NEXT_PUBLIC_DISABLE_VTJ = disable_vtj
    settings.NEXT_PUBLIC_MOCK_FLAG = mock_flag
    active_youth_application = youth_application_factory()
    create_same_person_previous_year_accepted_application(active_youth_application)
    old_status = active_youth_application.status
    old_handler = active_youth_application.handler
    old_handled_at = active_youth_application.handled_at

    # Make sure the source object is set up correctly
    assert active_youth_application.is_active
    assert active_youth_application.has_activation_link_expired
    assert not active_youth_application.has_additional_info
    assert not active_youth_application.has_youth_summer_voucher

    if rejected_application_exists:
        RejectedYouthApplicationFactory.create(
            email=active_youth_application.email,
            social_security_number=active_youth_application.social_security_number,
        )

    response = api_client.get(get_activation_url(active_youth_application.pk))

    assert response.status_code == status.HTTP_302_FOUND

    if (
        active_youth_application.status
        == YouthApplicationStatus.ADDITIONAL_INFORMATION_REQUESTED
    ):
        assert (
            response.url
            == active_youth_application.additional_info_verification_page_url()
        )
    else:
        assert response.url == active_youth_application.already_activated_page_url()

    active_youth_application.refresh_from_db()
    assert not active_youth_application.has_youth_summer_voucher
    assert active_youth_application.is_active
    assert active_youth_application.status == old_status
    assert active_youth_application.handler == old_handler
    assert active_youth_application.handled_at == old_handled_at


@pytest.mark.django_db
@override_settings(NEXT_PUBLIC_DISABLE_VTJ=False)
def test_youth_applications_dual_activate_unexpired_inactive(
    api_client,
    make_youth_application_activation_link_unexpired,
):
    app_1 = InactiveNoNeedAdditionalInfoYouthApplicationFactory()
    app_2 = InactiveNoNeedAdditionalInfoYouthApplicationFactory(
        social_security_number=app_1.social_security_number
    )
    app_2_old_status = app_2.status

    # Make sure the source objects are set up correctly
    assert not app_1.has_youth_summer_voucher
    assert not app_1.is_active
    assert not app_1.has_activation_link_expired
    assert not app_2.has_youth_summer_voucher
    assert not app_2.is_active
    assert not app_2.has_activation_link_expired
    assert app_1.social_security_number == app_2.social_security_number
    assert app_1.email != app_2.email

    response_1 = api_client.get(get_activation_url(app_1.pk))
    response_2 = api_client.get(get_activation_url(app_2.pk))

    app_1.refresh_from_db()
    app_2.refresh_from_db()

    assert app_1.has_youth_summer_voucher
    assert app_1.is_active
    assert app_1.status == YouthApplicationStatus.ACCEPTED
    assert response_1.status_code == status.HTTP_302_FOUND
    assert response_1.url == app_1.accepted_page_url()

    assert not app_2.has_youth_summer_voucher
    assert not app_2.is_active
    assert app_2.status == app_2_old_status
    assert response_2.status_code == status.HTTP_302_FOUND
    assert response_2.url == app_2.already_activated_page_url()


@pytest.mark.django_db
@pytest.mark.parametrize(
    "app_factory,expected_status",
    [
        (
            InactiveNoNeedAdditionalInfoYouthApplicationFactory,
            YouthApplicationStatus.ACCEPTED,
        ),
        (
            InactiveNeedAdditionalInfoYouthApplicationFactory,
            YouthApplicationStatus.ADDITIONAL_INFORMATION_REQUESTED,
        ),
    ],
)
@override_settings(NEXT_PUBLIC_DISABLE_VTJ=False)
def test_youth_applications_reactivate_unexpired_inactive(
    app_factory,
    expected_status,
    api_client,
    make_youth_application_activation_link_unexpired,
):
    """
    When user tries to activate and then reactivate an application, they should
    get redirected to the correct url.

    - Application should get the expected status on the first activation
    - User should get redirected correctly when trying to reactivate the
      application.
    """
    app = app_factory()

    # Activate and reactivate
    for i in range(2):
        response = api_client.get(get_activation_url(app.pk))
        app.refresh_from_db()
        assert app.status == expected_status

        assert response.status_code == status.HTTP_302_FOUND

        if i == 0 and app.status == YouthApplicationStatus.ACCEPTED:
            assert response.url == app.accepted_page_url()
        elif app.status == YouthApplicationStatus.ACCEPTED:
            assert response.url == app.already_activated_page_url()
        else:
            assert response.url == app.additional_info_verification_page_url()


@override_settings(
    NEXT_PUBLIC_MOCK_FLAG=False,
    NEXT_PUBLIC_DISABLE_VTJ=True,
)
@pytest.mark.django_db
@pytest.mark.parametrize(
    "test_value",
    [
        "010203-1230",
        "121212A899H",
        "111111-111C",
        "111111A111C",
        "111111B111C",
        "111111C111C",
        "111111D111C",
        "111111E111C",
        "111111F111C",
        "111111U111C",
        "111111V111C",
        "111111W111C",
        "111111X111C",
        "111111Y111C",
        # Django Rest Framework's serializers.CharField trims leading and trailing
        # whitespace by default, so we allow them here.
        "     111111-111C",
        "111111-111C     ",
        "   111111-111C  ",
    ],
)
def test_youth_application_post_valid_social_security_number(api_client, test_value):
    youth_application = YouthApplicationFactory.build()
    data = YouthApplicationSerializer(youth_application).data
    data["social_security_number"] = test_value
    response = api_client.post(get_list_url(), data)

    assert response.status_code == status.HTTP_201_CREATED
    assert "social_security_number" not in response.data  # Should not be returned back


@override_settings(
    NEXT_PUBLIC_MOCK_FLAG=False,
    NEXT_PUBLIC_DISABLE_VTJ=True,
)
@pytest.mark.django_db
def test_youth_application_post_response_excludes_vtj_data_fields(api_client):
    youth_application = YouthApplicationFactory.build()
    data = YouthApplicationSerializer(youth_application).data
    response = api_client.post(get_list_url(), data)

    assert response.status_code == status.HTTP_201_CREATED

    for vtj_data_field in YouthApplicationSerializer.Meta.vtj_data_fields:
        assert vtj_data_field not in response.data


@freeze_time()
@override_settings(
    NEXT_PUBLIC_MOCK_FLAG=False,
    NEXT_PUBLIC_DISABLE_VTJ=True,
)
@pytest.mark.django_db
@pytest.mark.parametrize("random_seed", list(range(20)))
@pytest.mark.parametrize(
    "extra_data_kwargs",
    [
        {"request_additional_information": True},
        {"request_additional_information": False},
        {},
    ],
)
@pytest.mark.parametrize(
    "allowed_fields",
    [
        get_required_fields(),
        get_required_fields() + get_optional_fields(),
        get_required_fields() + get_optional_fields() + get_read_only_fields(),
    ],
)
def test_youth_application_post_valid_random_data(  # noqa: C901
    api_client, random_seed, allowed_fields, extra_data_kwargs
):
    factory.random.reseed_random(random_seed)
    source_app = YouthApplicationFactory.build()
    data = YouthApplicationSerializer(source_app).data
    data = {key: value for key, value in data.items() if key in allowed_fields}
    assert sorted(data.keys()) == sorted(allowed_fields)
    data.update(extra_data_kwargs)
    response = api_client.post(get_list_url(), data)

    assert response.status_code == status.HTTP_201_CREATED

    # Partition the checkable fields
    manually_checked_fields = [
        "id",
        "created_at",
        "modified_at",
        "encrypted_original_vtj_json",
        "encrypted_handler_vtj_json",
        "attachments",
    ]
    required_fields = sorted(set(get_required_fields()) - set(manually_checked_fields))
    optional_fields = sorted(set(get_optional_fields()) - set(manually_checked_fields))
    read_only_fields = sorted(
        set(get_read_only_fields()) - set(manually_checked_fields)
    )

    # Check that all required, optional and read-only fields are handled
    assert (
        set(manually_checked_fields)
        | set(required_fields)
        | set(optional_fields)
        | set(read_only_fields)
    ) == (
        set(get_required_fields())
        | set(get_optional_fields())
        | set(get_read_only_fields())
    )

    # Check response content
    assert list(response.data.keys()) == ["id"]
    assert YouthApplication.objects.filter(pk=response.data["id"]).exists()

    # VTJ data should not be shown to the applicant
    assert "encrypted_original_vtj_json" not in response.data

    # VTJ data should not be shown to the applicant
    assert "encrypted_handler_vtj_json" not in response.data

    # Check created youth application
    created_app = YouthApplication.objects.get(pk=response.data["id"])

    for manually_checked_field in manually_checked_fields:
        if manually_checked_field == "id":
            assert source_app.pk != created_app.pk
            assert str(created_app.id) == response.data["id"]
        elif manually_checked_field == "created_at":
            assert created_app.created_at == timezone.now()
        elif manually_checked_field == "modified_at":
            assert created_app.modified_at == timezone.now()
        elif manually_checked_field == "encrypted_original_vtj_json":
            assert created_app.encrypted_original_vtj_json is None or isinstance(
                json.loads(created_app.encrypted_original_vtj_json), dict
            )
        elif manually_checked_field == "encrypted_handler_vtj_json":
            assert created_app.encrypted_handler_vtj_json is None or isinstance(
                json.loads(created_app.encrypted_handler_vtj_json), dict
            )
        elif manually_checked_field == "attachments":
            assert not created_app.attachments.exists()
        else:
            raise AssertionError(
                f"Please add manual check for field {manually_checked_field}"
            )

    for required_field in required_fields:
        assert getattr(created_app, required_field) == data[required_field], (
            f"{required_field} created youth application attribute incorrect"
        )

    for optional_field in optional_fields:
        assert getattr(created_app, optional_field) == data.get(
            optional_field,
            YouthApplication._meta.get_field(optional_field).get_default(),
        ), f"{optional_field} created youth application attribute incorrect"

    for read_only_field in read_only_fields:
        if read_only_field == "employer_applications":
            continue
        assert (
            getattr(created_app, read_only_field)
            == YouthApplication._meta.get_field(read_only_field).get_default()
        ), f"{read_only_field} created youth application attribute incorrect"


@override_settings(
    NEXT_PUBLIC_MOCK_FLAG=False,
    NEXT_PUBLIC_DISABLE_VTJ=True,
)
@pytest.mark.django_db
@pytest.mark.parametrize("name_field", YOUTH_APPLICATION_NAME_FIELDS)
@pytest.mark.parametrize("name", VALID_NAMES)
def test_youth_application_post_valid_non_ascii_names(api_client, name_field, name):
    youth_application = YouthApplicationFactory.build()
    data = YouthApplicationSerializer(youth_application).data
    data[name_field] = name
    response = api_client.post(get_list_url(), data)

    assert response.status_code == status.HTTP_201_CREATED
    assert "id" in response.data
    created_youth_application = YouthApplication.objects.get(pk=response.data["id"])
    assert getattr(created_youth_application, name_field) == name


@override_settings(
    NEXT_PUBLIC_MOCK_FLAG=False,
    NEXT_PUBLIC_DISABLE_VTJ=True,
)
@pytest.mark.django_db
@pytest.mark.parametrize("name_field", YOUTH_APPLICATION_NAME_FIELDS)
@pytest.mark.parametrize("name", VALID_NAMES)
def test_youth_application_post_names_with_whitespace(api_client, name_field, name):
    youth_application = YouthApplicationFactory.build()
    data = YouthApplicationSerializer(youth_application).data
    whitespace = "\t\r\n  "
    data[name_field] = whitespace + name + whitespace
    response = api_client.post(get_list_url(), data)

    assert response.status_code == status.HTTP_201_CREATED
    assert "id" in response.data
    created_youth_application = YouthApplication.objects.get(pk=response.data["id"])
    assert getattr(created_youth_application, name_field) == name.strip()


@pytest.mark.django_db
@pytest.mark.parametrize("name_field", YOUTH_APPLICATION_NAME_FIELDS)
@pytest.mark.parametrize("name", INVALID_NAMES)
def test_youth_application_post_invalid_names(api_client, name_field, name):
    youth_application = YouthApplicationFactory.build()
    data = YouthApplicationSerializer(youth_application).data
    data[name_field] = name
    response = api_client.post(get_list_url(), data)

    assert response.status_code == status.HTTP_400_BAD_REQUEST


@override_settings(
    NEXT_PUBLIC_MOCK_FLAG=False,
    NEXT_PUBLIC_DISABLE_VTJ=True,
)
@pytest.mark.django_db
def test_youth_application_post_valid_audit_log(api_client):
    youth_application = YouthApplicationFactory.build()
    data = YouthApplicationSerializer(youth_application).data
    response = api_client.post(get_list_url(), data)
    assert "id" in response.data
    assert response.data["id"]
    assert YouthApplication.objects.filter(pk=response.data["id"]).exists()
    audit_event = LogEntry.objects.first()
    assert audit_event.action == LogEntry.Action.CREATE
    assert audit_event.object_pk == response.data["id"]
    assert audit_event.content_type == ContentType.objects.get_for_model(
        YouthApplication
    )


@pytest.mark.django_db
@override_settings(
    NEXT_PUBLIC_MOCK_FLAG=False,
    NEXT_PUBLIC_DISABLE_VTJ=True,
    EMAIL_USE_TLS=False,
    EMAIL_HOST="",  # Use inexistent email host to ensure emails will never go anywhere
)
@pytest.mark.parametrize(
    "email_backend_override",
    [
        None,  # No override
        "django.core.mail.backends.console.EmailBackend",
    ],
)
def test_youth_application_post_valid_data_with_email_backends(
    api_client,
    settings,
    email_backend_override,
):
    # Use an email address which uses a reserved domain name (See RFC 2606)
    # so even if it'd be sent to an SMTP server it wouldn't go anywhere
    youth_application = YouthApplicationFactory.build(email="test@example.com")
    if email_backend_override is not None:
        settings.EMAIL_BACKEND = email_backend_override
    data = YouthApplicationSerializer(youth_application).data
    start_app_count = YouthApplication.objects.count()
    response = api_client.post(reverse("v1:youthapplication-list"), data)
    end_app_count = YouthApplication.objects.count()
    assert response.status_code == status.HTTP_201_CREATED
    assert end_app_count == start_app_count + 1


@pytest.mark.django_db
@override_settings(
    EMAIL_BACKEND="django.core.mail.backends.smtp.EmailBackend",
    EMAIL_HOST="",  # Use inexistent email host to ensure emails will never go anywhere
)
@pytest.mark.parametrize("language", get_supported_languages())
def test_youth_application_post_valid_data_with_invalid_smtp_server(
    api_client,
    settings,
    language,
):
    settings.NEXT_PUBLIC_MOCK_FLAG = True
    settings.NEXT_PUBLIC_DISABLE_VTJ = True
    # Use an email address which uses a reserved domain name (See RFC 2606)
    # so even if it'd be sent to an SMTP server it wouldn't go anywhere
    youth_application = YouthApplicationFactory.build(
        email="test@example.com", language=language
    )
    data = YouthApplicationSerializer(youth_application).data
    start_app_count = YouthApplication.objects.count()
    response = api_client.post(reverse("v1:youthapplication-list"), data)
    end_app_count = YouthApplication.objects.count()
    assert response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
    assert end_app_count == start_app_count


@pytest.mark.django_db
@pytest.mark.parametrize("language", get_supported_languages())
def test_youth_application_post_valid_language(api_client, language, settings):
    settings.NEXT_PUBLIC_MOCK_FLAG = True
    settings.NEXT_PUBLIC_DISABLE_VTJ = True
    youth_application = YouthApplicationFactory.build(language=language)
    data = YouthApplicationSerializer(youth_application).data
    response = api_client.post(reverse("v1:youthapplication-list"), data)
    assert response.status_code == status.HTTP_201_CREATED


@pytest.mark.django_db
@override_settings(
    EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
    NEXT_PUBLIC_MOCK_FLAG=True,
    NEXT_PUBLIC_DISABLE_VTJ=True,
)
@pytest.mark.parametrize("language", get_supported_languages())
def test_youth_application_activation_email_language(api_client, language):
    youth_application = InactiveNoNeedAdditionalInfoYouthApplicationFactory.build(
        language=language
    )
    data = YouthApplicationSerializer(youth_application).data
    api_client.post(reverse("v1:youthapplication-list"), data)
    assert len(mail.outbox) > 0
    activation_email = mail.outbox[-1]
    assert_email_subject_language(activation_email.subject, language)
    assert_email_body_language(activation_email.body, language)


@pytest.mark.django_db
@override_settings(
    EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
    NEXT_PUBLIC_MOCK_FLAG=True,
    NEXT_PUBLIC_DISABLE_VTJ=True,
)
@pytest.mark.parametrize("language", get_supported_languages())
def test_youth_application_additional_info_request_email_language(api_client, language):
    youth_application = InactiveNeedAdditionalInfoYouthApplicationFactory.build(
        language=language
    )
    data = YouthApplicationSerializer(youth_application).data
    api_client.post(reverse("v1:youthapplication-list"), data)
    assert len(mail.outbox) > 0
    additional_info_request_email = mail.outbox[-1]
    assert_email_subject_language(additional_info_request_email.subject, language)
    assert_email_body_language(additional_info_request_email.body, language)


@freeze_time()
@pytest.mark.django_db
@override_settings(
    NEXT_PUBLIC_MOCK_FLAG=False,
    NEXT_PUBLIC_DISABLE_VTJ=False,
    EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
    DEFAULT_FROM_EMAIL="Test sender <testsender@hel.fi>",
)
@pytest.mark.parametrize("language", get_supported_languages())
def test_youth_application_activation_email_sending(
    api_client, language, make_youth_application_activation_link_unexpired
):
    youth_application = InactiveNoNeedAdditionalInfoYouthApplicationFactory.build(
        language=language
    )
    data = YouthApplicationSerializer(youth_application).data
    start_mail_count = len(mail.outbox)
    with mock.patch(
        "applications.services.VTJService.fetch_vtj_json",
        return_value=youth_application.encrypted_original_vtj_json,
    ) as mock_fetch_vtj_json:
        api_client.post(reverse("v1:youthapplication-list"), data)
        mock_fetch_vtj_json.assert_called_once()
    assert len(mail.outbox) == start_mail_count + 1
    activation_email = mail.outbox[-1]
    expected_subject = EmailTemplate.objects.get(
        type=EmailTemplateType.ACTIVATION, language=language
    ).subject
    assert activation_email.subject == expected_subject
    assert activation_email.from_email == "Test sender <testsender@hel.fi>"
    assert activation_email.to == [youth_application.email]


@pytest.mark.django_db
@override_settings(
    NEXT_PUBLIC_MOCK_FLAG=False,
    NEXT_PUBLIC_DISABLE_VTJ=False,
    EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
    DEFAULT_FROM_EMAIL="Test sender <testsender@hel.fi>",
)
@pytest.mark.parametrize("language", get_supported_languages())
def test_youth_application_additional_info_request_email_sending(api_client, language):
    youth_application = InactiveNeedAdditionalInfoYouthApplicationFactory.build(
        language=language
    )
    data = YouthApplicationSerializer(youth_application).data
    start_mail_count = len(mail.outbox)
    with mock.patch(
        "applications.services.VTJService.fetch_vtj_json",
        return_value=youth_application.encrypted_original_vtj_json,
    ) as mock_fetch_vtj_json:
        api_client.post(reverse("v1:youthapplication-list"), data)
        mock_fetch_vtj_json.assert_called_once()
    assert len(mail.outbox) == start_mail_count + 1
    additional_info_request_email = mail.outbox[-1]
    expected_subject = EmailTemplate.objects.get(
        type=EmailTemplateType.ADDITIONAL_INFO_REQUEST, language=language
    ).subject
    assert additional_info_request_email.subject == expected_subject
    assert additional_info_request_email.from_email == "Test sender <testsender@hel.fi>"
    assert additional_info_request_email.to == [youth_application.email]


@pytest.mark.django_db
def test_youth_application_request_verification_sends_email(api_client):
    youth_application = AdditionalInfoRequestedYouthApplicationFactory()
    request_url = reverse_youth_application_action(
        "request-verification", youth_application.pk
    )

    with mock.patch.object(
        YouthApplication,
        "send_additional_info_verification_email",
        return_value=True,
    ) as send_email:
        response = api_client.post(request_url)

    assert response.status_code == status.HTTP_200_OK
    send_email.assert_called_once()


@pytest.mark.django_db
def test_youth_application_request_verification_rejects_invalid_status(api_client):
    youth_application = AcceptedYouthApplicationFactory()
    request_url = reverse_youth_application_action(
        "request-verification", youth_application.pk
    )

    response = api_client.post(request_url)

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "cannot be requested" in response.data["detail"]


@pytest.mark.django_db
def test_youth_application_request_verification_returns_500_when_email_fails(
    api_client,
):
    youth_application = AdditionalInfoRequestedYouthApplicationFactory()
    request_url = reverse_youth_application_action(
        "request-verification", youth_application.pk
    )

    with mock.patch.object(
        YouthApplication,
        "send_additional_info_verification_email",
        return_value=False,
    ):
        response = api_client.post(request_url)

    assert response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
    assert response.data == {"detail": "Failed to send verification email."}


@pytest.mark.django_db
def test_filter_active_tokens_does_not_lock_queryset():
    youth_application = AdditionalInfoRequestedYouthApplicationFactory()

    queryset = VerificationToken.objects.filter_active_tokens(
        youth_application,
        verification_type=VerificationToken.ADDITIONAL_INFO,
    )

    assert not queryset.query.select_for_update


@pytest.mark.django_db
def test_youth_application_verify_sets_verified_session(api_client):
    youth_application = AdditionalInfoRequestedYouthApplicationFactory()
    token = mock.Mock()
    active_tokens = mock.Mock(
        first=mock.Mock(return_value=token),
        select_for_update=mock.Mock(),
    )
    active_tokens.select_for_update.return_value = active_tokens
    verify_url = reverse_youth_application_action("verify", youth_application.pk)

    with mock.patch(
        "applications.api.v1.views.VerificationToken.objects.filter_active_tokens",
        return_value=active_tokens,
    ) as filter_active_tokens:
        response = api_client.post(verify_url, {"code": "123456"})

    assert response.status_code == status.HTTP_200_OK
    filter_active_tokens.assert_called_once()
    active_tokens.select_for_update.assert_called_once_with()
    token.consume.assert_called_once_with()
    assert api_client.session[f"verified_youth_application_{youth_application.pk}"]


@pytest.mark.django_db
def test_youth_application_verify_rejects_invalid_token(api_client):
    youth_application = AdditionalInfoRequestedYouthApplicationFactory()
    active_tokens = mock.Mock(
        first=mock.Mock(return_value=None),
        select_for_update=mock.Mock(),
    )
    active_tokens.select_for_update.return_value = active_tokens
    verify_url = reverse_youth_application_action("verify", youth_application.pk)

    with mock.patch(
        "applications.api.v1.views.VerificationToken.objects.filter_active_tokens",
        return_value=active_tokens,
    ):
        response = api_client.post(verify_url, {"code": "123456"})

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "invalid or expired" in response.data["detail"]


@pytest.mark.django_db
def test_youth_application_verify_scopes_token_to_application(api_client):
    app_a = AdditionalInfoRequestedYouthApplicationFactory()
    app_b = AdditionalInfoRequestedYouthApplicationFactory()
    token_a = VerificationToken.objects.deactivate_and_create_token(
        app_a,
        VerificationToken.ADDITIONAL_INFO,
        email=app_a.email,
    )
    token_b = VerificationToken.objects.deactivate_and_create_token(
        app_b,
        VerificationToken.ADDITIONAL_INFO,
        email=app_b.email,
    )
    verify_url_a = reverse_youth_application_action("verify", app_a.pk)

    wrong_response = api_client.post(verify_url_a, {"code": token_b.key})
    assert wrong_response.status_code == status.HTTP_400_BAD_REQUEST
    assert f"verified_youth_application_{app_a.pk}" not in api_client.session
    token_b.refresh_from_db()
    assert token_b.is_active is True

    valid_response = api_client.post(verify_url_a, {"code": token_a.key})
    assert valid_response.status_code == status.HTTP_200_OK
    token_a.refresh_from_db()
    assert token_a.is_active is False
    assert api_client.session[f"verified_youth_application_{app_a.pk}"] is True


@pytest.mark.django_db
@override_settings(NEXT_PUBLIC_MOCK_FLAG=False)
def test_youth_application_additional_info_requires_verification_for_non_handler(
    api_client,
):
    youth_application = AdditionalInfoRequestedYouthApplicationFactory()

    response = api_client.post(
        get_additional_info_url(youth_application.pk),
        data=json.dumps(get_test_additional_info()),
        content_type="application/json",
    )

    assert response.status_code == status.HTTP_403_FORBIDDEN
    assert "not been verified" in response.data["detail"]


@pytest.mark.django_db
def test_youth_application_verification_endpoints_allow_csrf_free_post_with_session():
    youth_application = AdditionalInfoRequestedYouthApplicationFactory()
    csrf_client = APIClient(enforce_csrf_checks=True)
    user = UserFactory(is_staff=False, is_superuser=False)
    csrf_client.force_login(user)

    request_url = reverse_youth_application_action(
        "request-verification", youth_application.pk
    )
    verify_url = reverse_youth_application_action("verify", youth_application.pk)

    with mock.patch.object(
        YouthApplication,
        "send_additional_info_verification_email",
        return_value=True,
    ):
        request_response = csrf_client.post(request_url)

    assert request_response.status_code == status.HTTP_200_OK
    token = VerificationToken.objects.get(
        object_id=str(youth_application.pk),
        verification_type=VerificationToken.ADDITIONAL_INFO,
        is_active=True,
    )

    verify_response = csrf_client.post(verify_url, {"code": token.key})
    assert verify_response.status_code == status.HTTP_200_OK
    assert csrf_client.session[f"verified_youth_application_{youth_application.pk}"]


@pytest.mark.django_db
@override_settings(NEXT_PUBLIC_MOCK_FLAG=False)
def test_youth_application_additional_info_clears_verified_session_on_success(
    api_client,
):
    youth_application = AdditionalInfoRequestedYouthApplicationFactory()
    authorize_youth_application_session(api_client, youth_application)
    session_key = f"verified_youth_application_{youth_application.pk}"

    invalid_response = api_client.post(
        get_additional_info_url(youth_application.pk),
        data=json.dumps({}),
        content_type="application/json",
    )
    assert invalid_response.status_code == status.HTTP_400_BAD_REQUEST
    assert api_client.session.get(session_key) is True

    with mock.patch.object(
        YouthApplication,
        "send_processing_email_to_handler",
        return_value=True,
    ):
        valid_response = api_client.post(
            get_additional_info_url(youth_application.pk),
            data=json.dumps(get_test_additional_info()),
            content_type="application/json",
        )

    assert valid_response.status_code == status.HTTP_201_CREATED
    assert session_key not in api_client.session


@pytest.mark.django_db
@override_settings(
    EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
    NEXT_PUBLIC_MOCK_FLAG=True,
    NEXT_PUBLIC_DISABLE_VTJ=True,
)
def test_youth_application_activation_email_link_path(api_client):
    youth_application = InactiveNoNeedAdditionalInfoYouthApplicationFactory.build()
    data = YouthApplicationSerializer(youth_application).data
    response = api_client.post(reverse("v1:youthapplication-list"), data)
    assert len(mail.outbox) > 0
    activation_email = mail.outbox[-1]
    assert "id" in response.data
    assert response.data["id"]
    assert YouthApplication.objects.filter(pk=response.data["id"]).exists()
    # Check that the activation URL path
    # i.e. without the hostname and port is found in the email body
    activation_url = get_activation_url(pk=response.data["id"])
    activation_url_with_path_only = urlparse(activation_url).path
    assert activation_url_with_path_only in activation_email.body


@pytest.mark.django_db
@override_settings(
    EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
    NEXT_PUBLIC_MOCK_FLAG=True,
    NEXT_PUBLIC_DISABLE_VTJ=True,
)
def test_youth_application_additional_info_request_email_link_path(api_client):
    youth_application = InactiveNeedAdditionalInfoYouthApplicationFactory.build()
    data = YouthApplicationSerializer(youth_application).data
    response = api_client.post(reverse("v1:youthapplication-list"), data)
    assert len(mail.outbox) > 0
    additional_info_request_email = mail.outbox[-1]
    assert "id" in response.data
    assert response.data["id"]
    assert YouthApplication.objects.filter(pk=response.data["id"]).exists()
    # Check that the activation URL path
    # i.e. without the hostname and port is found in the email body
    activation_url = get_activation_url(pk=response.data["id"])
    activation_url_with_path_only = urlparse(activation_url).path
    assert activation_url_with_path_only in additional_info_request_email.body


@pytest.mark.django_db
@override_settings(
    EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
    DEFAULT_FROM_EMAIL="Test sender <testsender@hel.fi>",
    HANDLER_EMAIL="Test handler <testhandler@hel.fi>",
)
@pytest.mark.parametrize("disable_vtj", [False, True])
def test_youth_application_processing_email_sending_after_additional_info(
    settings,
    api_client,
    disable_vtj,
):
    settings.NEXT_PUBLIC_DISABLE_VTJ = disable_vtj
    youth_application = AdditionalInfoRequestedYouthApplicationFactory()
    assert youth_application.need_additional_info
    assert youth_application.can_set_additional_info
    authorize_youth_application_session(api_client, youth_application)
    start_mail_count = len(mail.outbox)
    response = api_client.post(
        get_additional_info_url(youth_application.pk),
        data=json.dumps(get_test_additional_info()),
        content_type="application/json",
    )
    assert response.status_code == status.HTTP_201_CREATED
    assert len(mail.outbox) == start_mail_count + 1
    processing_email = mail.outbox[-1]
    template = EmailTemplate.objects.get(
        type=EmailTemplateType.PROCESSING, language=youth_application.language
    )
    expected_subject = Template(template.subject).render(
        Context(
            {
                "first_name": youth_application.first_name,
                "last_name": youth_application.last_name,
            }
        )
    )
    assert processing_email.subject == expected_subject
    assert processing_email.from_email == "Test sender <testsender@hel.fi>"
    assert processing_email.to == ["Test handler <testhandler@hel.fi>"]


@pytest.mark.django_db
@override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
@pytest.mark.parametrize("disable_vtj", [False, True])
@pytest.mark.parametrize(
    "youth_application_language,expected_email_language",
    [(language, "fi") for language in get_supported_languages()],
)
def test_youth_application_processing_email_language_after_additional_info(
    settings,
    api_client,
    disable_vtj,
    youth_application_language,
    expected_email_language,
):
    settings.NEXT_PUBLIC_DISABLE_VTJ = disable_vtj
    youth_application = AdditionalInfoRequestedYouthApplicationFactory(
        language=youth_application_language
    )
    assert youth_application.need_additional_info
    assert youth_application.can_set_additional_info
    authorize_youth_application_session(api_client, youth_application)
    start_mail_count = len(mail.outbox)
    response = api_client.post(
        get_additional_info_url(youth_application.pk),
        data=json.dumps(get_test_additional_info()),
        content_type="application/json",
    )
    assert response.status_code == status.HTTP_201_CREATED
    assert len(mail.outbox) == start_mail_count + 1
    processing_email = mail.outbox[-1]
    assert_email_subject_language(processing_email.subject, expected_email_language)
    assert_email_body_language(processing_email.body, expected_email_language)


@pytest.mark.django_db
@override_settings(
    NEXT_PUBLIC_MOCK_FLAG=True,
    EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
)
@pytest.mark.parametrize("language", get_supported_languages())
def test_youth_summer_voucher_email_language(api_client, language):
    acceptable_youth_application = AcceptableYouthApplicationFactory(language=language)
    api_client.patch(
        get_accept_url(acceptable_youth_application.pk),
        data=json.dumps(get_test_handling_data()),
        content_type="application/json",
    )
    assert len(mail.outbox) > 0
    youth_summer_voucher_email = mail.outbox[-1]
    normalized_subject = normalize_whitespace(
        re.sub(r"\d+", "", youth_summer_voucher_email.subject)  # Remove numbers
    ).lower()
    try:
        assert_email_subject_language(normalized_subject, language)
    except AssertionError:
        # Try fallback detection for short subject lines
        # as their language may not always be detected correctly
        subject_fallbacks = {
            "din sommarsedel": "sv",
            "your summer job voucher": "en",
        }
        if not subject_fallbacks.get(normalized_subject) == language:
            raise
    assert_email_body_language(youth_summer_voucher_email.body, language)
    assert youth_summer_voucher_email.alternatives, "Must have HTML message"
    html_message_without_tags = strip_tags(
        youth_summer_voucher_email.alternatives[0][0]
    )
    assert_email_body_language(html_message_without_tags, language)


@pytest.mark.django_db
@override_settings(
    NEXT_PUBLIC_MOCK_FLAG=True,
    EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
    DEFAULT_FROM_EMAIL="Test sender <testsender@hel.fi>",
    HANDLER_EMAIL="Test handler <testhandler@hel.fi>",
)
@pytest.mark.parametrize("language", get_supported_languages())
def test_youth_summer_voucher_email_sending(api_client, language):
    acceptable_youth_application = AcceptableYouthApplicationFactory(language=language)
    start_mail_count = len(mail.outbox)
    api_client.patch(
        get_accept_url(acceptable_youth_application.pk),
        data=json.dumps(get_test_handling_data()),
        content_type="application/json",
    )
    assert len(mail.outbox) == start_mail_count + 1
    youth_summer_voucher_email = mail.outbox[-1]
    template = EmailTemplate.objects.get(
        type=EmailTemplateType.YOUTH_SUMMER_VOUCHER, language=language
    )
    expected_subject = Template(template.subject).render(
        Context({"year": acceptable_youth_application.youth_summer_voucher.year})
    )
    assert youth_summer_voucher_email.subject == expected_subject
    assert youth_summer_voucher_email.from_email == "Test sender <testsender@hel.fi>"
    assert youth_summer_voucher_email.to == [acceptable_youth_application.email]
    assert youth_summer_voucher_email.bcc == ["Test handler <testhandler@hel.fi>"]


@pytest.mark.django_db
@override_settings(
    NEXT_PUBLIC_MOCK_FLAG=True,
    EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
)
@pytest.mark.parametrize("language", get_supported_languages())
def test_youth_summer_voucher_email_type(api_client, language):
    acceptable_youth_application = AcceptableYouthApplicationFactory(language=language)
    api_client.patch(
        get_accept_url(acceptable_youth_application.pk),
        data=json.dumps(get_test_handling_data()),
        content_type="application/json",
    )
    assert len(mail.outbox) > 0
    youth_summer_voucher_email = mail.outbox[-1]
    assert youth_summer_voucher_email.content_subtype == "plain"
    assert youth_summer_voucher_email.mixed_subtype == "related"
    assert youth_summer_voucher_email.alternatives, "Must have HTML message"
    html_message, html_content_type = youth_summer_voucher_email.alternatives[0]
    assert html_content_type == "text/html"


@pytest.mark.django_db
@override_settings(
    NEXT_PUBLIC_MOCK_FLAG=True,
    EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
)
@pytest.mark.parametrize("language", get_supported_languages())
def test_youth_summer_voucher_email_plaintext_html_similarity(api_client, language):
    acceptable_youth_application = AcceptableYouthApplicationFactory(language=language)
    api_client.patch(
        get_accept_url(acceptable_youth_application.pk),
        data=json.dumps(get_test_handling_data()),
        content_type="application/json",
    )
    assert len(mail.outbox) > 0
    youth_summer_voucher_email = mail.outbox[-1]
    normalized_plaintext_message = normalize_whitespace(
        re.sub(r"-{70,}", "", youth_summer_voucher_email.body)  # Remove long dashes
    )
    normalized_html_message = normalize_whitespace(
        strip_tags(youth_summer_voucher_email.alternatives[0][0])
    )
    assert (
        SequenceMatcher(
            a=normalized_plaintext_message, b=normalized_html_message, autojunk=False
        ).ratio()
        >= 0.9
    ), "Email's plaintext and HTML content should be very similar"


@pytest.mark.django_db
@override_settings(
    NEXT_PUBLIC_MOCK_FLAG=True,
    EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
)
@pytest.mark.parametrize("language", get_supported_languages())
def test_youth_summer_voucher_email_html_content(api_client, language):
    acceptable_youth_application = AcceptableYouthApplicationFactory(language=language)
    api_client.patch(
        get_accept_url(acceptable_youth_application.pk),
        data=json.dumps(get_test_handling_data()),
        content_type="application/json",
    )
    assert len(mail.outbox) > 0
    youth_summer_voucher_email = mail.outbox[-1]
    html_msg = youth_summer_voucher_email.alternatives[0][0]
    acceptable_youth_application.refresh_from_db()
    voucher = acceptable_youth_application.youth_summer_voucher

    with translation.override(acceptable_youth_application.language):
        for field in MANDATORY_YOUTH_SUMMER_VOUCHER_FIELDS_IN_VOUCHER_EMAIL:
            assert str(getattr(voucher, field)) in html_msg

        for field in MANDATORY_YOUTH_APPLICATION_FIELDS_IN_VOUCHER_EMAIL:
            assert str(getattr(acceptable_youth_application, field)) in html_msg


@pytest.mark.django_db
@override_settings(
    NEXT_PUBLIC_MOCK_FLAG=True,
    EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
)
@pytest.mark.parametrize("language", get_supported_languages())
def test_youth_summer_voucher_email_plaintext_content(api_client, language):
    acceptable_youth_application = AcceptableYouthApplicationFactory(language=language)
    api_client.patch(
        get_accept_url(acceptable_youth_application.pk),
        data=json.dumps(get_test_handling_data()),
        content_type="application/json",
    )
    assert len(mail.outbox) > 0
    youth_summer_voucher_email = mail.outbox[-1]
    plaintext_msg = youth_summer_voucher_email.body
    acceptable_youth_application.refresh_from_db()
    voucher = acceptable_youth_application.youth_summer_voucher

    with translation.override(acceptable_youth_application.language):
        for field in MANDATORY_YOUTH_SUMMER_VOUCHER_FIELDS_IN_VOUCHER_EMAIL:
            assert str(getattr(voucher, field)) in plaintext_msg

        for field in MANDATORY_YOUTH_APPLICATION_FIELDS_IN_VOUCHER_EMAIL:
            assert str(getattr(acceptable_youth_application, field)) in plaintext_msg


@pytest.mark.django_db
@override_settings(
    NEXT_PUBLIC_MOCK_FLAG=True,
    EMAIL_BACKEND="django.core.mail.backends.smtp.EmailBackend",
    EMAIL_HOST="",  # Use inexistent email host to ensure emails will never go anywhere
)
@pytest.mark.parametrize("language", get_supported_languages())
def test_youth_applications_accept_acceptable_with_invalid_smtp_server(
    api_client, user, language
):
    # Use an email address which uses a reserved domain name (See RFC 2606)
    # so even if it'd be sent to an SMTP server it wouldn't go anywhere
    acceptable_youth_application = AcceptableYouthApplicationFactory(
        email="test@example.com", language=language
    )
    assert not acceptable_youth_application.is_accepted
    assert acceptable_youth_application.can_accept_manually(
        handler=user,
        encrypted_handler_vtj_json=json.dumps(
            get_test_handling_data()["encrypted_handler_vtj_json"]
        ),
    )
    response = api_client.patch(
        get_accept_url(acceptable_youth_application.pk),
        data=json.dumps(get_test_handling_data()),
        content_type="application/json",
    )
    acceptable_youth_application.refresh_from_db()
    assert response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
    assert not acceptable_youth_application.is_accepted


@pytest.mark.django_db
def test_youth_application_post_invalid_language(api_client):
    youth_application = YouthApplicationFactory.build()
    data = YouthApplicationSerializer(youth_application).data
    data["language"] = "asd"
    response = api_client.post(get_list_url(), data)

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "language" in response.data


@pytest.mark.django_db
@pytest.mark.parametrize("postcode", get_invalid_postcode_values())
def test_youth_application_post_invalid_postcode(api_client, postcode):
    youth_application = YouthApplicationFactory.build()
    data = YouthApplicationSerializer(youth_application).data
    data["postcode"] = "postcode"
    response = api_client.post(get_list_url(), data)

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "postcode" in response.data


@pytest.mark.django_db
@pytest.mark.parametrize("missing_field", get_required_fields())
def test_youth_application_post_missing_required_field(
    api_client,
    missing_field,
):
    youth_application = YouthApplicationFactory.build()
    data = YouthApplicationSerializer(youth_application).data
    del data[missing_field]
    response = api_client.post(get_list_url(), data)

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert missing_field in response.data


@pytest.mark.django_db
@pytest.mark.parametrize(
    "field,value",
    [(field, value) for field in get_required_fields() for value in [None, "", " "]],
)
def test_youth_application_post_empty_required_field(
    api_client,
    field,
    value,
):
    youth_application = YouthApplicationFactory.build()
    data = YouthApplicationSerializer(youth_application).data
    data[field] = value
    response = api_client.post(get_list_url(), data)

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert field in response.data


@pytest.mark.django_db
@pytest.mark.parametrize(
    "test_value",
    [
        # A temporary social security number (900-999)
        "111111-900U",
        "111111-9991",
        # Inner whitespace
        "111111 -111C",
        "111111-111 C",
        " 111111 - 111C ",
        # Not uppercase
        "111111-111c",
        "111111a111C",
        # Invalid century character
        "111111/111C",
        "111111G111C",
        "111111M111C",
        "111111R111C",
        "111111T111C",
        "111111Z111C",
        # Invalid checksum
        "111111-111X",  # "111111-111C" would be valid
        "111111A111W",  # "111111A111C" would be valid
        "010203-123A",  # "010203-1230" would be valid
        "121212A899F",  # "121212A899H" would be valid
        # Combination
        "111111 -111x",  # Invalid checksum, inner whitespace, not uppercase
    ],
)
def test_youth_application_post_invalid_social_security_number(api_client, test_value):
    youth_application = YouthApplicationFactory.build()
    data = YouthApplicationSerializer(youth_application).data
    data["social_security_number"] = test_value
    response = api_client.post(get_list_url(), data)

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "social_security_number" in response.data


class PostErrorCodeTestData(NamedTuple):
    existing_app: YouthApplication
    new_app: YouthApplication


def create_post_error_code_test_data(
    settings,
    same_email: bool,
    same_social_security_number: bool,
    is_existing_active: bool,
    is_existing_expired: bool,
    is_existing_current_year: bool,
    existing_status: YouthApplicationStatus,
) -> PostErrorCodeTestData:
    existing_created_at = timezone.now() - relativedelta(
        years=0 if is_existing_current_year else 1
    )

    # Create the existing youth application
    existing_app = YouthApplicationFactory(status=existing_status)
    existing_app.created_at = existing_created_at
    existing_app.receipt_confirmed_at = (
        existing_created_at if is_existing_active else None
    )

    if is_existing_expired:
        # Make the saved youth application expired
        settings.NEXT_PUBLIC_ACTIVATION_LINK_EXPIRATION_SECONDS = 0
    else:
        # Make the saved youth application unexpired
        settings.NEXT_PUBLIC_ACTIVATION_LINK_EXPIRATION_SECONDS = int(
            timedelta(days=365 * 100).total_seconds()
        )
    existing_app.save()
    existing_app.refresh_from_db()

    # Create the new unsaved youth application
    new_app = YouthApplicationFactory.build()
    if same_email:
        new_app.email = existing_app.email
    if same_social_security_number:
        new_app.social_security_number = existing_app.social_security_number

    # Check that the test objects are set up correctly
    assert is_existing_expired == existing_app.has_activation_link_expired
    assert is_existing_active == existing_app.is_active
    assert is_existing_current_year == (
        localdate(existing_app.created_at).year == localdate().year
    )
    assert existing_status == existing_app.status
    assert same_email == (new_app.email == existing_app.email)
    assert same_social_security_number == (
        new_app.social_security_number == existing_app.social_security_number
    )
    return PostErrorCodeTestData(existing_app=existing_app, new_app=new_app)


def get_expected_reason(
    same_email: bool,
    same_social_security_number: bool,
    is_existing_active: bool,
    is_existing_expired: bool,
    is_existing_current_year: bool,
    existing_status: YouthApplicationStatus,
) -> Optional[YouthApplicationRejectedReason]:
    if (
        existing_status == YouthApplicationStatus.REJECTED
        or not is_existing_current_year
    ):
        return None
    elif (same_email or same_social_security_number) and is_existing_active:
        return YouthApplicationRejectedReason.INADMISSIBLE_DATA
    elif same_email and (is_existing_active or not is_existing_expired):
        return YouthApplicationRejectedReason.INADMISSIBLE_DATA
    else:
        return None


@freeze_time("2022-02-02")
@override_settings(
    NEXT_PUBLIC_DISABLE_VTJ=True,
    NEXT_PUBLIC_MOCK_FLAG=True,
)
@pytest.mark.django_db
@pytest.mark.parametrize(
    "same_email,"
    "same_social_security_number,"
    "is_existing_active,"
    "is_existing_expired,"
    "is_existing_current_year,"
    "existing_status,"
    "expected_reason",
    [
        (
            same_email,
            same_social_security_number,
            is_existing_active,
            is_existing_expired,
            is_existing_current_year,
            existing_status,
            get_expected_reason(
                same_email,
                same_social_security_number,
                is_existing_active,
                is_existing_expired,
                is_existing_current_year,
                existing_status,
            ),
        )
        for same_email in [False, True]
        for same_social_security_number in [False, True]
        for is_existing_active in [False, True]
        for is_existing_expired in [False, True]
        for is_existing_current_year in [False, True]
        for existing_status in [
            YouthApplicationStatus.SUBMITTED,
            YouthApplicationStatus.ADDITIONAL_INFORMATION_PROVIDED,
            YouthApplicationStatus.ACCEPTED,
            YouthApplicationStatus.REJECTED,
        ]
        if get_expected_reason(
            same_email,
            same_social_security_number,
            is_existing_active,
            is_existing_expired,
            is_existing_current_year,
            existing_status,
        )
        is not None
    ],
)
def test_youth_application_post_rejection(
    api_client,
    settings,
    same_email: bool,
    same_social_security_number: bool,
    is_existing_active: bool,
    is_existing_expired: bool,
    is_existing_current_year: bool,
    existing_status: YouthApplicationStatus,
    expected_reason,
):
    test_data: PostErrorCodeTestData = create_post_error_code_test_data(
        settings,
        same_email,
        same_social_security_number,
        is_existing_active,
        is_existing_expired,
        is_existing_current_year,
        existing_status,
    )
    data = YouthApplicationSerializer(test_data.new_app).data
    response = api_client.post(get_list_url(), data)

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert response.headers.get("Content-Type") == "application/json"
    assert response.json() == expected_reason.json()


@freeze_time("2022-02-02")
@override_settings(
    NEXT_PUBLIC_DISABLE_VTJ=True,
    NEXT_PUBLIC_MOCK_FLAG=True,
)
@pytest.mark.django_db
@pytest.mark.parametrize(
    "same_email,"
    "same_social_security_number,"
    "is_existing_active,"
    "is_existing_expired,"
    "is_existing_current_year,"
    "existing_status,"
    "expected_reason",
    [
        (
            same_email,
            same_social_security_number,
            is_existing_active,
            is_existing_expired,
            is_existing_current_year,
            existing_status,
            get_expected_reason(
                same_email,
                same_social_security_number,
                is_existing_active,
                is_existing_expired,
                is_existing_current_year,
                existing_status,
            ),
        )
        for same_email in [False, True]
        for same_social_security_number in [False, True]
        for is_existing_active in [False, True]
        for is_existing_expired in [False, True]
        for is_existing_current_year in [False, True]
        for existing_status in [
            YouthApplicationStatus.SUBMITTED,
            YouthApplicationStatus.ADDITIONAL_INFORMATION_PROVIDED,
            YouthApplicationStatus.ACCEPTED,
            YouthApplicationStatus.REJECTED,
        ]
        if get_expected_reason(
            same_email,
            same_social_security_number,
            is_existing_active,
            is_existing_expired,
            is_existing_current_year,
            existing_status,
        )
        is None
    ],
)
def test_youth_application_post_success(
    api_client,
    settings,
    same_email: bool,
    same_social_security_number: bool,
    is_existing_active: bool,
    is_existing_expired: bool,
    is_existing_current_year: bool,
    existing_status: YouthApplicationStatus,
    expected_reason,
):
    test_data: PostErrorCodeTestData = create_post_error_code_test_data(
        settings,
        same_email,
        same_social_security_number,
        is_existing_active,
        is_existing_expired,
        is_existing_current_year,
        existing_status,
    )
    data = YouthApplicationSerializer(test_data.new_app).data
    response = api_client.post(get_list_url(), data)

    assert response.status_code == status.HTTP_201_CREATED


@pytest.mark.django_db
@pytest.mark.parametrize(
    "mock_flag,client_fixture_func,expected_status_code,expected_redirect_to",
    [
        # Without mock flag
        (False, unauth_api_client, 302, RedirectTo.adfs_login),
        (False, api_client, 302, RedirectTo.handler_403),
        (False, staff_client, 200, None),
        (False, superuser_client, 200, None),
        # With mock flag
        (True, unauth_api_client, 302, RedirectTo.adfs_login),
        (True, api_client, 200, None),
        (True, staff_client, 200, None),
        (True, superuser_client, 200, None),
    ],
)
def test_youth_applications_accept_acceptable(
    request,
    acceptable_youth_application,
    settings,
    mock_flag,
    client_fixture_func,
    expected_status_code,
    expected_redirect_to,
):
    settings.NEXT_PUBLIC_DISABLE_VTJ = False
    settings.NEXT_PUBLIC_MOCK_FLAG = mock_flag
    assert (expected_status_code == status.HTTP_302_FOUND) == (
        expected_redirect_to is not None
    )
    client_fixture = request.getfixturevalue(client_fixture_func.__name__)
    create_same_person_previous_year_accepted_application(acceptable_youth_application)
    old_status = acceptable_youth_application.status
    old_modified_at = acceptable_youth_application.modified_at
    old_youth_summer_voucher_count = YouthSummerVoucher.objects.count()
    assert not acceptable_youth_application.has_youth_summer_voucher
    log_entry_count_before_accepting = LogEntry.objects.count()
    response = client_fixture.patch(
        reverse_youth_application_action("accept", acceptable_youth_application.pk),
        data=json.dumps(get_test_handling_data()),
        content_type="application/json",
    )
    assert response.status_code == expected_status_code

    acceptable_youth_application.refresh_from_db()

    if response.status_code == status.HTTP_200_OK:
        assert acceptable_youth_application.status == YouthApplicationStatus.ACCEPTED
        assert acceptable_youth_application.encrypted_handler_vtj_json == json.dumps(
            get_test_handling_data()["encrypted_handler_vtj_json"]
        )
        assert acceptable_youth_application.has_youth_summer_voucher
        assert YouthSummerVoucher.objects.count() == old_youth_summer_voucher_count + 1
        youth_voucher_audit_event, youth_app_audit_event = LogEntry.objects.all()[:2]
        # Created the youth summer voucher:
        assert youth_voucher_audit_event.action == LogEntry.Action.CREATE
        assert youth_voucher_audit_event.object_pk == str(
            acceptable_youth_application.youth_summer_voucher.pk
        )
        assert (
            youth_voucher_audit_event.content_type
            == ContentType.objects.get_for_model(YouthSummerVoucher)
        )
        # Updated the youth application to accepted status:
        assert youth_app_audit_event.action == LogEntry.Action.UPDATE
        assert youth_app_audit_event.object_pk == str(acceptable_youth_application.pk)
        assert youth_app_audit_event.content_type == ContentType.objects.get_for_model(
            YouthApplication
        )
        assert youth_app_audit_event.changes["status"] == [
            str(old_status),
            str(YouthApplicationStatus.ACCEPTED),
        ]
        handler = response.wsgi_request.user
        assert handler is not None
        assert handler.is_authenticated
        assert handler.pk is not None
        assert acceptable_youth_application.handler == handler
        assert youth_voucher_audit_event.actor_id == handler.pk
        assert youth_app_audit_event.actor_id == handler.pk
    else:
        assert acceptable_youth_application.status == old_status
        assert acceptable_youth_application.modified_at == old_modified_at
        assert not acceptable_youth_application.has_youth_summer_voucher
        assert YouthSummerVoucher.objects.count() == old_youth_summer_voucher_count
        assert LogEntry.objects.count() == log_entry_count_before_accepting

    if response.status_code == status.HTTP_302_FOUND:
        assert response.url == RedirectTo.get_redirect_url(
            expected_redirect_to, "accept", acceptable_youth_application.pk
        )


@pytest.mark.django_db
@pytest.mark.parametrize("send_vtj_data", [True, False])
def test_youth_applications_accept_acceptable__vtj_disabled(
    acceptable_youth_application,
    settings,
    staff_client,
    send_vtj_data,
):
    """
    When VTJ integration has been disabled do not expect any input to
    encrypted_handler_vtj_json field and store it as an empty JSON object.
    """
    settings.NEXT_PUBLIC_DISABLE_VTJ = True
    acceptable_youth_application.encrypted_original_vtj_json = None
    acceptable_youth_application.encrypted_handler_vtj_json = None
    acceptable_youth_application.save()
    create_same_person_previous_year_accepted_application(acceptable_youth_application)
    old_youth_summer_voucher_count = YouthSummerVoucher.objects.count()
    assert not acceptable_youth_application.has_youth_summer_voucher

    response = staff_client.patch(
        reverse_youth_application_action("accept", acceptable_youth_application.pk),
        data=json.dumps(get_test_handling_data()) if send_vtj_data else None,
        content_type="application/json",
    )

    assert response.status_code == status.HTTP_200_OK
    acceptable_youth_application.refresh_from_db()
    assert acceptable_youth_application.status == YouthApplicationStatus.ACCEPTED
    assert acceptable_youth_application.encrypted_original_vtj_json is None
    assert acceptable_youth_application.encrypted_handler_vtj_json is None
    assert acceptable_youth_application.has_youth_summer_voucher
    assert YouthSummerVoucher.objects.count() == old_youth_summer_voucher_count + 1


@pytest.mark.django_db
@override_settings(
    EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
    HANDLER_EMAIL="Test handler <testhandler@hel.fi>",
)
def test_youth_applications_resend_voucher(accepted_youth_application, staff_client):
    start_mail_count = len(mail.outbox)

    response = staff_client.post(
        reverse_youth_application_action(
            "resend-voucher", accepted_youth_application.pk
        )
    )

    assert response.status_code == status.HTTP_200_OK
    assert len(mail.outbox) == start_mail_count + 1
    resent_email = mail.outbox[-1]
    assert resent_email.to == [accepted_youth_application.email]
    assert resent_email.bcc == ["Test handler <testhandler@hel.fi>"]


@pytest.mark.django_db
def test_youth_applications_resend_voucher_email_failure(
    accepted_youth_application, staff_client
):
    with mock.patch.object(
        YouthSummerVoucher, "send_youth_summer_voucher_email", return_value=False
    ) as send_email:
        response = staff_client.post(
            reverse_youth_application_action(
                "resend-voucher", accepted_youth_application.pk
            )
        )

    assert response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
    send_email.assert_called_once_with(language=accepted_youth_application.language)


@pytest.mark.django_db
def test_youth_applications_resend_voucher_requires_existing_voucher(staff_client):
    youth_application = YouthApplicationFactory(
        status=YouthApplicationStatus.ACCEPTED, youth_summer_voucher=None
    )
    assert not youth_application.has_youth_summer_voucher
    start_mail_count = len(mail.outbox)

    response = staff_client.post(
        reverse_youth_application_action("resend-voucher", youth_application.pk)
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert response.data == {
        "detail": "Youth application does not have a summer voucher"
    }
    assert len(mail.outbox) == start_mail_count


@pytest.mark.django_db
@pytest.mark.parametrize(
    "youth_application_status",
    [
        YouthApplicationStatus.SUBMITTED,
        YouthApplicationStatus.REJECTED,
    ],
)
def test_youth_applications_resend_voucher_requires_accepted_application(
    youth_application_status, staff_client
):
    youth_application = YouthApplicationFactory(status=youth_application_status)
    start_mail_count = len(mail.outbox)

    response = staff_client.post(
        reverse_youth_application_action("resend-voucher", youth_application.pk)
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert len(mail.outbox) == start_mail_count


@pytest.mark.django_db
@pytest.mark.parametrize("handling_action", ["accept", "reject"])
@pytest.mark.parametrize(
    "handled_youth_application_factory",
    [
        AcceptedYouthApplicationFactory,
        RejectedYouthApplicationFactory,
    ],
)
@pytest.mark.parametrize(
    "mock_flag,client_fixture_func,expected_status_code,expected_redirect_to",
    [
        # Without mock flag
        (False, unauth_api_client, 302, RedirectTo.adfs_login),
        (False, api_client, 302, RedirectTo.handler_403),
        (False, staff_client, 400, None),
        (False, superuser_client, 400, None),
        # With mock flag
        (True, unauth_api_client, 302, RedirectTo.adfs_login),
        (True, api_client, 400, None),
        (True, staff_client, 400, None),
        (True, superuser_client, 400, None),
    ],
)
def test_youth_applications_handle_handled(
    request,
    handling_action,
    handled_youth_application_factory,
    settings,
    mock_flag,
    client_fixture_func,
    expected_status_code,
    expected_redirect_to,
):
    assert (expected_status_code == status.HTTP_302_FOUND) == (
        expected_redirect_to is not None
    )
    settings.NEXT_PUBLIC_MOCK_FLAG = mock_flag
    client_fixture = request.getfixturevalue(client_fixture_func.__name__)
    handled_youth_application = handled_youth_application_factory()
    assert handled_youth_application.is_handled
    old_status = handled_youth_application.status
    old_modified_at = handled_youth_application.modified_at
    log_entry_count_before_handling = LogEntry.objects.count()
    response = client_fixture.patch(
        reverse_youth_application_action(handling_action, handled_youth_application.pk),
        data=json.dumps(get_test_handling_data()),
        content_type="application/json",
    )
    assert response.status_code == expected_status_code

    handled_youth_application.refresh_from_db()
    assert handled_youth_application.status == old_status
    assert handled_youth_application.modified_at == old_modified_at
    assert LogEntry.objects.count() == log_entry_count_before_handling

    if response.status_code == status.HTTP_302_FOUND:
        assert response.url == RedirectTo.get_redirect_url(
            expected_redirect_to, handling_action, handled_youth_application.pk
        )


@pytest.mark.django_db
@pytest.mark.parametrize(
    "mock_flag,client_fixture_func,expected_status_code,expected_redirect_to",
    [
        # Without mock flag
        (False, unauth_api_client, 302, RedirectTo.adfs_login),
        (False, api_client, 302, RedirectTo.handler_403),
        (False, staff_client, 200, None),
        (False, superuser_client, 200, None),
        # With mock flag
        (True, unauth_api_client, 302, RedirectTo.adfs_login),
        (True, api_client, 200, None),
        (True, staff_client, 200, None),
        (True, superuser_client, 200, None),
    ],
)
def test_youth_applications_reject_rejectable(
    request,
    rejectable_youth_application,
    settings,
    mock_flag,
    client_fixture_func,
    expected_status_code,
    expected_redirect_to,
):
    settings.NEXT_PUBLIC_DISABLE_VTJ = False
    assert (expected_status_code == status.HTTP_302_FOUND) == (
        expected_redirect_to is not None
    )
    settings.NEXT_PUBLIC_MOCK_FLAG = mock_flag
    client_fixture = request.getfixturevalue(client_fixture_func.__name__)
    old_status = rejectable_youth_application.status
    old_modified_at = rejectable_youth_application.modified_at
    assert not rejectable_youth_application.has_youth_summer_voucher
    log_entry_count_before_rejecting = LogEntry.objects.count()
    response = client_fixture.patch(
        reverse_youth_application_action("reject", rejectable_youth_application.pk),
        data=json.dumps(get_test_handling_data()),
        content_type="application/json",
    )
    assert response.status_code == expected_status_code

    rejectable_youth_application.refresh_from_db()
    assert not rejectable_youth_application.has_youth_summer_voucher

    if response.status_code == status.HTTP_200_OK:
        assert rejectable_youth_application.status == YouthApplicationStatus.REJECTED
        assert rejectable_youth_application.encrypted_handler_vtj_json == json.dumps(
            get_test_handling_data()["encrypted_handler_vtj_json"]
        )
        audit_event = LogEntry.objects.first()
        assert audit_event.action == LogEntry.Action.UPDATE
        assert audit_event.object_pk == str(rejectable_youth_application.pk)
        assert audit_event.content_type == ContentType.objects.get_for_model(
            YouthApplication
        )
        assert audit_event.changes["status"] == [
            str(old_status),
            str(YouthApplicationStatus.REJECTED),
        ]
        handler = response.wsgi_request.user
        assert handler is not None
        assert handler.is_authenticated
        assert handler.pk is not None
        assert rejectable_youth_application.handler == handler
        assert audit_event.actor_id == handler.pk
    else:
        assert rejectable_youth_application.status == old_status
        assert rejectable_youth_application.modified_at == old_modified_at
        assert LogEntry.objects.count() == log_entry_count_before_rejecting

    if response.status_code == status.HTTP_302_FOUND:
        assert response.url == RedirectTo.get_redirect_url(
            expected_redirect_to, "reject", rejectable_youth_application.pk
        )


@pytest.mark.django_db
@pytest.mark.parametrize("send_vtj_data", [True, False])
def test_youth_applications_reject_rejectable__vtj_disabled(
    rejectable_youth_application, settings, staff_client, send_vtj_data
):
    """
    When VTJ integration has been disabled do not expect any input to
    encrypted_handler_vtj_json field and store it as an empty JSON object.
    """
    settings.NEXT_PUBLIC_DISABLE_VTJ = True
    rejectable_youth_application.encrypted_original_vtj_json = None
    rejectable_youth_application.encrypted_handler_vtj_json = None
    rejectable_youth_application.save()
    assert not rejectable_youth_application.has_youth_summer_voucher

    response = staff_client.patch(
        reverse_youth_application_action("reject", rejectable_youth_application.pk),
        data=json.dumps(get_test_handling_data()) if send_vtj_data else None,
        content_type="application/json",
    )

    assert response.status_code == status.HTTP_200_OK
    rejectable_youth_application.refresh_from_db()
    assert rejectable_youth_application.status == YouthApplicationStatus.REJECTED
    assert rejectable_youth_application.encrypted_original_vtj_json is None
    assert rejectable_youth_application.encrypted_handler_vtj_json is None
    assert not rejectable_youth_application.has_youth_summer_voucher


@freeze_time()
@pytest.mark.django_db
@pytest.mark.parametrize("mock_flag", [False, True])
@pytest.mark.parametrize("client_fixture_func", [unauth_api_client, staff_client])
@pytest.mark.parametrize(
    "disable_vtj,extra_field_name,extra_field_value,expected_status_code",
    [
        (
            disable_vtj,
            extra_field_name,
            extra_field_value,
            status.HTTP_201_CREATED if disable_vtj else status.HTTP_501_NOT_IMPLEMENTED,
        )
        for disable_vtj in [True]
        for extra_field_name, extra_field_value in [
            ("additional_info_provided_at", "2021-01-01"),
            ("social_security_number", "111111-111C"),
            ("inexistent field name", 3.14),
        ]
    ],
)
def test_youth_applications_set_excess_additional_info(
    request,
    settings,
    mock_flag,
    disable_vtj,
    client_fixture_func,
    extra_field_name,
    extra_field_value,
    expected_status_code,
):
    """
    Test that providing excess POST data when setting additional info for a
    youth application does not matter and does not change anything.
    """
    settings.NEXT_PUBLIC_MOCK_FLAG = mock_flag
    settings.NEXT_PUBLIC_DISABLE_VTJ = disable_vtj
    client_fixture = request.getfixturevalue(client_fixture_func.__name__)

    source_app = AdditionalInfoRequestedYouthApplicationFactory()
    authorize_youth_application_session(client_fixture, source_app)

    # Check that the test objects are set up correctly
    assert source_app.additional_info_provided_at is None
    assert source_app.additional_info_user_reasons == []
    assert source_app.additional_info_description == ""
    assert source_app.can_set_additional_info
    old_extra_field_value = getattr(source_app, extra_field_name, None)

    post_data = get_test_additional_info()
    post_data[extra_field_name] = extra_field_value

    response = client_fixture.post(
        get_additional_info_url(source_app.pk),
        data=json.dumps(post_data),
        content_type="application/json",
    )

    assert response.status_code == expected_status_code

    if expected_status_code != status.HTTP_501_NOT_IMPLEMENTED:
        expected_fields_to_change = [
            "additional_info_user_reasons",
            "additional_info_description",
            "additional_info_provided_at",
        ]

        source_app.refresh_from_db()
        assert source_app.additional_info_user_reasons == [
            AdditionalInfoUserReason.UNDERAGE_OR_OVERAGE
        ]
        assert source_app.additional_info_description == "Test text"
        assert source_app.additional_info_provided_at == timezone.now()
        if extra_field_name not in expected_fields_to_change:
            assert getattr(source_app, extra_field_name, None) == old_extra_field_value
        assert not source_app.can_set_additional_info


@freeze_time()
@pytest.mark.django_db
@pytest.mark.parametrize("mock_flag", [False, True])
@pytest.mark.parametrize("client_fixture_func", [unauth_api_client, staff_client])
@pytest.mark.parametrize(
    "disable_vtj,additional_info_user_reasons,additional_info_description,expected_status_code",
    [
        (
            disable_vtj,
            additional_info_user_reasons,
            additional_info_description,
            status.HTTP_201_CREATED if disable_vtj else status.HTTP_501_NOT_IMPLEMENTED,
        )
        for disable_vtj in [True]
        for additional_info_user_reasons, additional_info_description in [
            (
                [AdditionalInfoUserReason.UNDERAGE_OR_OVERAGE],
                unicodedata.lookup("person with folded hands"),
            ),
            ([AdditionalInfoUserReason.MOVING_TO_HELSINKI], "Test text"),
            (
                [
                    AdditionalInfoUserReason.STUDENT_IN_HELSINKI_BUT_NOT_RESIDENT,
                    AdditionalInfoUserReason.MOVING_TO_HELSINKI,
                    AdditionalInfoUserReason.PERSONAL_INFO_DIFFERS_FROM_VTJ,
                ],
                "Test text",
            ),
            (AdditionalInfoUserReason.values, "1st line.\n2nd line.\n3rd line."),
            (
                [AdditionalInfoUserReason.OTHER],
                " \tLeading\n and trailing whitespace should get removed \n\t ",
            ),
            *[([AdditionalInfoUserReason.OTHER], name) for name in VALID_NAMES],
        ]
    ],
)
def test_youth_applications_set_valid_additional_info(
    request,
    settings,
    mock_flag,
    disable_vtj,
    client_fixture_func,
    additional_info_user_reasons,
    additional_info_description,
    expected_status_code,
):
    settings.NEXT_PUBLIC_MOCK_FLAG = mock_flag
    settings.NEXT_PUBLIC_DISABLE_VTJ = disable_vtj
    client_fixture = request.getfixturevalue(client_fixture_func.__name__)

    source_app = AdditionalInfoRequestedYouthApplicationFactory()
    authorize_youth_application_session(client_fixture, source_app)

    # Check that the test object is set up correctly
    assert source_app.additional_info_provided_at is None
    assert source_app.additional_info_user_reasons == []
    assert source_app.additional_info_description == ""
    assert source_app.can_set_additional_info

    post_data = {
        "additional_info_user_reasons": additional_info_user_reasons,
        "additional_info_description": additional_info_description,
    }

    response = client_fixture.post(
        get_additional_info_url(source_app.pk),
        data=json.dumps(post_data),
        content_type="application/json",
    )

    assert response.status_code == expected_status_code

    if expected_status_code != status.HTTP_501_NOT_IMPLEMENTED:
        source_app.refresh_from_db()
        assert source_app.additional_info_user_reasons == additional_info_user_reasons
        assert (
            source_app.additional_info_description
            == additional_info_description.strip()
        )
        assert source_app.additional_info_provided_at == timezone.now()
        assert not source_app.can_set_additional_info


@pytest.mark.django_db
@pytest.mark.parametrize("mock_flag", [False, True])
@pytest.mark.parametrize("client_fixture_func", [unauth_api_client, staff_client])
@pytest.mark.parametrize(
    "disable_vtj,additional_info_user_reasons,additional_info_description,expected_status_code",
    [
        (
            disable_vtj,
            additional_info_user_reasons,
            additional_info_description,
            status.HTTP_400_BAD_REQUEST,
        )
        for disable_vtj in [False, True]
        for additional_info_user_reasons, additional_info_description in [
            (
                [AdditionalInfoUserReason.OTHER, "Invalid user reason"],
                "Valid description",
            ),
            (list(AdditionalInfoUserReason.values) + [""], "Valid description"),
            (list(AdditionalInfoUserReason.values) + [[]], "Valid description"),
            ([AdditionalInfoUserReason.UNDERAGE_OR_OVERAGE], ""),
            ([AdditionalInfoUserReason.UNDERAGE_OR_OVERAGE], None),
            ([AdditionalInfoUserReason.UNDERAGE_OR_OVERAGE], "   \n  "),
            (["Invalid user reason"], "Valid description"),
            ([""], "Valid description"),
            ([" \n   "], "Valid description"),
            ([None], "Valid description"),
            # additional_info_user_reasons must be a list:
            (AdditionalInfoUserReason.UNDERAGE_OR_OVERAGE, "Valid description"),
            ("Invalid user reason", "Valid description"),
            ("", "Valid description"),
            (" \n   ", "Valid description"),
            (None, "Valid description"),
            (8, "Valid description"),
            (dict(), "Valid description"),
            ({AdditionalInfoUserReason.UNDERAGE_OR_OVERAGE: True}, "Valid description"),
        ]
    ],
)
def test_youth_applications_set_invalid_additional_info(
    request,
    settings,
    mock_flag,
    disable_vtj,
    client_fixture_func,
    additional_info_user_reasons,
    additional_info_description,
    expected_status_code,
):
    settings.NEXT_PUBLIC_MOCK_FLAG = mock_flag
    settings.NEXT_PUBLIC_DISABLE_VTJ = disable_vtj
    client_fixture = request.getfixturevalue(client_fixture_func.__name__)

    source_app = AdditionalInfoRequestedYouthApplicationFactory()
    authorize_youth_application_session(client_fixture, source_app)
    old_additional_info_user_reasons = source_app.additional_info_user_reasons
    old_additional_info_description = source_app.additional_info_description
    old_additional_info_provided_at = source_app.additional_info_provided_at
    old_modified_at = source_app.modified_at

    post_data = {
        "additional_info_user_reasons": additional_info_user_reasons,
        "additional_info_description": additional_info_description,
    }

    response = client_fixture.post(
        get_additional_info_url(source_app.pk),
        data=json.dumps(post_data),
        content_type="application/json",
    )

    assert response.status_code == expected_status_code

    source_app.refresh_from_db()
    assert source_app.additional_info_user_reasons == old_additional_info_user_reasons
    assert source_app.additional_info_description == old_additional_info_description
    assert source_app.additional_info_provided_at == old_additional_info_provided_at
    assert source_app.modified_at == old_modified_at


@pytest.mark.django_db
@pytest.mark.parametrize("mock_flag", [False, True])
@pytest.mark.parametrize("client_fixture_func", [unauth_api_client, staff_client])
@pytest.mark.parametrize(
    "disable_vtj,missing_fields,expected_status_code",
    [
        (
            disable_vtj,
            missing_fields,
            status.HTTP_400_BAD_REQUEST,
        )
        for disable_vtj in [False, True]
        for missing_fields in [
            ["additional_info_user_reasons"],
            ["additional_info_description"],
            ["additional_info_user_reasons", "additional_info_description"],
        ]
    ],
)
def test_youth_applications_set_partial_additional_info(
    request,
    settings,
    mock_flag,
    disable_vtj,
    client_fixture_func,
    missing_fields,
    expected_status_code,
):
    settings.NEXT_PUBLIC_MOCK_FLAG = mock_flag
    settings.NEXT_PUBLIC_DISABLE_VTJ = disable_vtj
    client_fixture = request.getfixturevalue(client_fixture_func.__name__)

    source_app = AdditionalInfoRequestedYouthApplicationFactory()
    authorize_youth_application_session(client_fixture, source_app)
    old_additional_info_user_reasons = source_app.additional_info_user_reasons
    old_additional_info_description = source_app.additional_info_description
    old_additional_info_provided_at = source_app.additional_info_provided_at
    old_modified_at = source_app.modified_at

    post_data = get_test_additional_info()

    for missing_field in missing_fields:
        del post_data[missing_field]

    response = client_fixture.post(
        get_additional_info_url(source_app.pk),
        data=json.dumps(post_data),
        content_type="application/json",
    )

    assert response.status_code == expected_status_code
    source_app.refresh_from_db()
    assert source_app.additional_info_user_reasons == old_additional_info_user_reasons
    assert source_app.additional_info_description == old_additional_info_description
    assert source_app.additional_info_provided_at == old_additional_info_provided_at
    assert source_app.modified_at == old_modified_at


@override_settings(NEXT_PUBLIC_MOCK_FLAG=False)
@pytest.mark.django_db
@pytest.mark.parametrize("last_name", ["Peter", "Åberg"])
@pytest.mark.parametrize("employee_name", ["Ann López", "Marika Ääninen"])
def test_youth_application_fetch_employee_data_uses_fuzzy_match(
    user_client, last_name, employee_name
):
    """
    Test that fetch_employee_data endpoint calls is_last_name_fuzzy_match_in_full_name
    function with the youth application's last_name and employer summer voucher's
    employee name, and that the function's return value changes the returned status code.
    """
    employer_summer_voucher = EmployerSummerVoucherFactory(
        youth_summer_voucher__youth_application__last_name=last_name,
    )
    serial_number = employer_summer_voucher.summer_voucher_serial_number
    url = reverse("v1:youthapplication-fetch-employee-data")
    data = {
        "employer_summer_voucher_id": str(employer_summer_voucher.id),
        "employee_name": employee_name,
        "summer_voucher_serial_number": serial_number,
    }
    mock_path = "applications.api.v1.views.is_last_name_fuzzy_match_in_full_name"

    with mock.patch(mock_path, return_value=True) as mock_fuzzy_match_true:
        response = user_client.post(url, data)
        mock_fuzzy_match_true.assert_called_once_with(
            last_name=last_name, full_name=employee_name
        )
        assert response.status_code == status.HTTP_200_OK

    with mock.patch(mock_path, return_value=False) as mock_fuzzy_match_false:
        response = user_client.post(url, data)
        mock_fuzzy_match_false.assert_called_once_with(
            last_name=last_name, full_name=employee_name
        )
        assert response.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.django_db
@override_settings(
    NEXT_PUBLIC_MOCK_FLAG=False,
    NEXT_PUBLIC_DISABLE_VTJ=False,
    VTJ_USERNAME="u",
    VTJ_PASSWORD="p",
    VTJ_TIMEOUT=30,
    VTJ_PERSONAL_ID_QUERY_URL="https://example.com/vtj",
)
def test_create_youth_application_returns_503_on_vtj_request_exception(api_client):
    """POST /youth-applications/ → 503 when VTJ is unreachable."""
    from requests.exceptions import ConnectionError as RequestsConnectionError

    app = InactiveNoNeedAdditionalInfoYouthApplicationFactory.build()
    data = YouthApplicationSerializer(app).data

    with mock.patch(
        "shared.vtj.vtj_client.requests.post",
        side_effect=RequestsConnectionError("VTJ down"),
    ):
        with mock.patch("sentry_sdk.capture_exception") as mock_capture:
            response = api_client.post(get_list_url(), data)

    assert response.status_code == status.HTTP_503_SERVICE_UNAVAILABLE
    assert response.data["detail"].code == "vtj_service_unavailable"
    mock_capture.assert_called_once()


@pytest.mark.django_db
@override_settings(
    NEXT_PUBLIC_MOCK_FLAG=False,
    NEXT_PUBLIC_DISABLE_VTJ=False,
    VTJ_USERNAME="u",
    VTJ_PASSWORD="p",
    VTJ_TIMEOUT=30,
    VTJ_PERSONAL_ID_QUERY_URL="https://example.com/vtj",
)
def test_retrieve_youth_application_returns_503_on_vtj_request_exception(staff_client):
    """GET /youth-applications/{pk}/ → 503 when VTJ is unreachable."""
    from requests.exceptions import ConnectionError as RequestsConnectionError

    app = AwaitingManualProcessingYouthApplicationFactory.create()

    with mock.patch(
        "shared.vtj.vtj_client.requests.post",
        side_effect=RequestsConnectionError("VTJ down"),
    ):
        with mock.patch("sentry_sdk.capture_exception") as mock_capture:
            response = staff_client.get(get_detail_url(pk=app.pk))

    assert response.status_code == status.HTTP_503_SERVICE_UNAVAILABLE
    assert response.data["detail"].code == "vtj_service_unavailable"
    mock_capture.assert_called_once()


@pytest.mark.django_db
@override_settings(NEXT_PUBLIC_MOCK_FLAG=False)
def test_list_youth_applications_unauthenticated(unauth_api_client):
    response = unauth_api_client.get(get_list_url(), HTTP_ACCEPT="application/json")
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
@override_settings(NEXT_PUBLIC_MOCK_FLAG=False)
def test_list_youth_applications_non_staff_forbidden(api_client):
    response = api_client.get(get_list_url(), HTTP_ACCEPT="application/json")
    assert response.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.django_db
def test_list_youth_applications_staff_success(staff_client):
    app = AcceptedYouthApplicationFactory(
        first_name="Test",
        last_name="User",
        status=YouthApplicationStatus.ACCEPTED,
    )
    response = staff_client.get(get_list_url())
    assert response.status_code == status.HTTP_200_OK

    assert isinstance(response.data, dict)
    assert "results" in response.data
    results = response.data["results"]
    assert len(results) == 1
    item = results[0]

    # Strict snapshot value validation:
    assert item == {
        "id": str(app.id),
        "first_name": "Test",
        "last_name": "User",
        "social_security_number": mask_social_security_number(
            app.social_security_number
        ),
        "status": "accepted",
        "created_at": serializers.DateTimeField().to_representation(app.created_at),
        "target_group": app.target_group,
        "target_group_name": app.get_target_group_display(),
        "summer_voucher_serial_number": app.youth_summer_voucher.user_showable_serial_number,
        "age": app.created_at.year - app.birthdate.year if app.birthdate else None,
        "birth_year": app.birthdate.year if app.birthdate else None,
        "assignee": None,
    }


@pytest.mark.django_db
def test_list_youth_applications_staff_pagination(staff_client):
    AcceptedYouthApplicationFactory.create_batch(size=2)
    response = staff_client.get(get_list_url(), {"limit": 1})
    assert response.status_code == status.HTTP_200_OK
    assert "results" in response.data
    assert len(response.data["results"]) == 1
    assert response.data["count"] == 2


@pytest.mark.django_db
@pytest.mark.parametrize(
    "field",
    [
        "created_at",
        "first_name",
        "last_name",
        "status",
        "target_group",
        "id",
    ],
)
def test_list_youth_applications_staff_sorting(staff_client, field):
    app1 = AcceptedYouthApplicationFactory.create()
    app2 = AcceptedYouthApplicationFactory.create()

    if field == "created_at":
        type(app1).objects.filter(pk=app1.pk).update(
            created_at=timezone.now() - timedelta(days=2)
        )
        type(app2).objects.filter(pk=app2.pk).update(
            created_at=timezone.now() - timedelta(days=1)
        )
        app1.refresh_from_db()
        app2.refresh_from_db()
    elif field == "first_name":
        app1.first_name = "Aapeli"
        app1.save()
        app2.first_name = "Bertta"
        app2.save()
    elif field == "last_name":
        app1.last_name = "Aho"
        app1.save()
        app2.last_name = "Virtanen"
        app2.save()
    elif field == "status":
        app1.status = "submitted"
        app1.save()
        app2.status = "accepted"
        app2.save()
    elif field == "target_group":
        app1.target_group = "target_group_1"
        app1.save()
        app2.target_group = "target_group_2"
        app2.save()

    # Determine expected sort order
    val1 = getattr(app1, field)
    val2 = getattr(app2, field)

    if val1 < val2:
        expected_asc = [str(app1.id), str(app2.id)]
        expected_desc = [str(app2.id), str(app1.id)]
    else:
        expected_asc = [str(app2.id), str(app1.id)]
        expected_desc = [str(app1.id), str(app2.id)]

    # Test ascending
    response_asc = staff_client.get(get_list_url(), {"ordering": field})
    assert response_asc.status_code == status.HTTP_200_OK
    assert "results" in response_asc.data
    assert [r["id"] for r in response_asc.data["results"]] == expected_asc

    # Test descending
    response_desc = staff_client.get(get_list_url(), {"ordering": f"-{field}"})
    assert response_desc.status_code == status.HTTP_200_OK
    assert "results" in response_desc.data
    assert [r["id"] for r in response_desc.data["results"]] == expected_desc


@pytest.mark.django_db
def test_list_youth_applications_filtered_by_start_and_end_date(staff_client):
    """Test filtering youth applications by start_date and end_date on created_at."""
    app_may = AcceptedYouthApplicationFactory.create()
    app_june = AcceptedYouthApplicationFactory.create()
    app_july = AcceptedYouthApplicationFactory.create()

    YouthApplication.objects.filter(pk=app_may.pk).update(
        created_at=timezone.make_aware(timezone.datetime(2024, 5, 15, 10, 0, 0))
    )
    YouthApplication.objects.filter(pk=app_june.pk).update(
        created_at=timezone.make_aware(timezone.datetime(2024, 6, 15, 10, 0, 0))
    )
    YouthApplication.objects.filter(pk=app_july.pk).update(
        created_at=timezone.make_aware(timezone.datetime(2024, 7, 15, 10, 0, 0))
    )

    # Filter by start_date only
    response = staff_client.get(get_list_url(), {"start_date": "2024-06-01"})
    assert response.status_code == status.HTTP_200_OK
    ids = [str(item["id"]) for item in response.data["results"]]
    assert str(app_may.id) not in ids
    assert str(app_june.id) in ids
    assert str(app_july.id) in ids

    # Filter by end_date only
    response = staff_client.get(get_list_url(), {"end_date": "2024-06-30"})
    assert response.status_code == status.HTTP_200_OK
    ids = [str(item["id"]) for item in response.data["results"]]
    assert str(app_may.id) in ids
    assert str(app_june.id) in ids
    assert str(app_july.id) not in ids

    # Filter by both start_date and end_date
    response = staff_client.get(
        get_list_url(), {"start_date": "2024-06-01", "end_date": "2024-06-30"}
    )
    assert response.status_code == status.HTTP_200_OK
    assert len(response.data["results"]) == 1
    assert str(response.data["results"][0]["id"]) == str(app_june.id)


@pytest.mark.django_db
def test_employer_applications_field_not_leaked_to_unauthenticated_user(
    unauth_api_client,
    settings,
):
    settings.NEXT_PUBLIC_MOCK_FLAG = False

    youth_application = AcceptedYouthApplicationFactory.create()
    detail_url = get_detail_url(youth_application.pk)

    # A normal GET request should redirect to the ADFS login page
    response = unauth_api_client.get(detail_url)
    assert response.status_code == status.HTTP_302_FOUND
    assert response.url == RedirectTo.get_redirect_url(
        RedirectTo.adfs_login, "detail", youth_application.pk
    )

    # An API GET request (Accept: json) should return 401 Unauthorized
    response_api = unauth_api_client.get(detail_url, HTTP_ACCEPT="application/json")
    assert response_api.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
def test_employer_applications_field_not_leaked_to_regular_authenticated_user(
    api_client,
    settings,
):
    settings.NEXT_PUBLIC_MOCK_FLAG = False

    youth_application = AcceptedYouthApplicationFactory.create()
    detail_url = get_detail_url(youth_application.pk)

    # A normal GET request should redirect to the handler 403 page
    response = api_client.get(detail_url)
    assert response.status_code == status.HTTP_302_FOUND
    assert response.url == RedirectTo.get_redirect_url(
        RedirectTo.handler_403, "detail", youth_application.pk
    )

    # An API GET request (Accept: json) should return 403 Forbidden
    response_api = api_client.get(detail_url, HTTP_ACCEPT="application/json")
    assert response_api.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.django_db
@pytest.mark.parametrize(
    "client_fixture_name",
    ["staff_client", "superuser_client"],
)
def test_employer_applications_field_accessible_to_handler(
    client_fixture_name,
    request,
    settings,
):
    settings.NEXT_PUBLIC_MOCK_FLAG = False
    client = request.getfixturevalue(client_fixture_name)

    # Create a youth application and an associated youth summer voucher
    youth_application = AcceptedYouthApplicationFactory.create()
    youth_application.refresh_from_db()
    youth_voucher = youth_application.youth_summer_voucher

    # Create a linked employer application and an associated employer summer voucher
    employer_app = EmployerApplicationFactory.create(
        company__name="Test Company", company__business_id="1234567-8"
    )
    EmployerSummerVoucherFactory.create(
        application=employer_app,
        youth_summer_voucher_id=youth_voucher.summer_voucher_serial_number,
    )

    detail_url = get_detail_url(youth_application.pk)

    response = client.get(detail_url)
    assert response.status_code == status.HTTP_200_OK

    employer_apps = response.data.get("employer_applications")
    assert len(employer_apps) == 1

    linked_app = employer_apps[0]
    assert str(linked_app["id"]) == str(employer_app.id)
    assert linked_app["company_name"] == "Test Company"
    assert linked_app["company_business_id"] == "1234567-8"
    assert (
        linked_app["summer_voucher_serial_number"]
        == youth_voucher.user_showable_serial_number
    )


@pytest.mark.django_db
def test_employer_applications_field_accessible_to_regular_user_with_mock_flag(
    api_client,
    settings,
):
    settings.NEXT_PUBLIC_MOCK_FLAG = True

    # Create a youth application and an associated youth summer voucher
    youth_application = AcceptedYouthApplicationFactory.create()
    youth_application.refresh_from_db()
    youth_voucher = youth_application.youth_summer_voucher

    # Create a linked employer application and an associated employer summer voucher
    employer_app = EmployerApplicationFactory.create(
        company__name="Test Company", company__business_id="1234567-8"
    )
    EmployerSummerVoucherFactory.create(
        application=employer_app,
        youth_summer_voucher_id=youth_voucher.summer_voucher_serial_number,
    )

    detail_url = get_detail_url(youth_application.pk)

    response = api_client.get(detail_url)
    assert response.status_code == status.HTTP_200_OK

    employer_apps = response.data.get("employer_applications")
    assert len(employer_apps) == 1

    linked_app = employer_apps[0]
    assert str(linked_app["id"]) == str(employer_app.id)
    assert linked_app["company_name"] == "Test Company"
    assert linked_app["company_business_id"] == "1234567-8"
    assert (
        linked_app["summer_voucher_serial_number"]
        == youth_voucher.user_showable_serial_number
    )
