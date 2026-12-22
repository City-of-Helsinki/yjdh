import pytest
from django.test import override_settings
from freezegun import freeze_time
from requests.exceptions import ReadTimeout

from applications.enums import (
    AdditionalInfoUserReason,
    EmployerApplicationRejectionReason,
    EmployerApplicationStatus,
    VtjTestCase,
    YouthApplicationStatus,
)
from applications.models import YouthApplication
from applications.services import VTJService
from applications.tests.conftest import *  # noqa
from common.tests.factories import (
    AcceptableNonVtjYouthApplicationFactory,
    AcceptableYouthApplicationFactory,
    AcceptedForPaymentEmployerApplicationFactory,
    AcceptedNonVtjYouthApplicationFactory,
    AcceptedYouthApplicationFactory,
    ActiveUnhandledYouthApplicationFactory,
    ActiveYouthApplicationFactory,
    AdditionalInfoProvidedEmployerApplicationFactory,
    AdditionalInfoProvidedYouthApplicationFactory,
    AdditionalInfoRequestedEmployerApplicationFactory,
    AdditionalInfoRequestedYouthApplicationFactory,
    ApplicationHandlingEmployerApplicationFactory,
    ApplicationHandlingYouthApplicationFactory,
    AwaitingManualProcessingYouthApplicationFactory,
    CancelledEmployerApplicationFactory,
    DraftEmployerApplicationFactory,
    ErrorInPaymentEmployerApplicationFactory,
    InactiveNeedAdditionalInfoYouthApplicationFactory,
    InactiveNoNeedAdditionalInfoYouthApplicationFactory,
    InactiveVtjTestCaseYouthApplicationFactory,
    InactiveYouthApplicationFactory,
    PaymentReviewEmployerApplicationFactory,
    PdfAttachmentFactory,
    ReceivedByPaymentSystemEmployerApplicationFactory,
    RejectableYouthApplicationFactory,
    RejectedEmployerApplicationFactory,
    RejectedNonVtjYouthApplicationFactory,
    RejectedYouthApplicationFactory,
    SubmittedEmployerApplicationFactory,
    UnhandledYouthApplicationFactory,
    YouthApplicationFactory,
    YouthPdfAttachmentFactory,
    YouthSummerVoucherFactory,
)
from shared.common.utils import social_security_number_birthdate

EXPECTED_NON_VTJ_YOUTH_APPLICATION_ATTRIBUTES = {
    "is_unlisted_school": True,
    "social_security_number": "",
    "encrypted_original_vtj_json": None,
    "encrypted_handler_vtj_json": None,
    "additional_info_user_reasons": [AdditionalInfoUserReason.OTHER.value],
}


@freeze_time()
@override_settings(NEXT_PUBLIC_DISABLE_VTJ=False, NEXT_PUBLIC_MOCK_FLAG=True)
@pytest.mark.django_db
@pytest.mark.parametrize(
    "youth_application_factory,expected_statuses,expected_attribute_values",
    [
        (YouthApplicationFactory, YouthApplicationStatus.values, {}),
        (ActiveYouthApplicationFactory, YouthApplicationStatus.active_values(), {}),
        (
            InactiveYouthApplicationFactory,
            [YouthApplicationStatus.SUBMITTED.value],
            {},
        ),
        (
            AcceptableYouthApplicationFactory,
            YouthApplicationStatus.acceptable_values(),
            {},
        ),
        (
            AcceptedYouthApplicationFactory,
            [YouthApplicationStatus.ACCEPTED.value],
            {},
        ),
        (
            ActiveUnhandledYouthApplicationFactory,
            YouthApplicationStatus.active_unhandled_values(),
            {},
        ),
        (
            AdditionalInfoRequestedYouthApplicationFactory,
            [YouthApplicationStatus.ADDITIONAL_INFORMATION_REQUESTED.value],
            {"need_additional_info": True},
        ),
        (
            AdditionalInfoProvidedYouthApplicationFactory,
            [YouthApplicationStatus.ADDITIONAL_INFORMATION_PROVIDED.value],
            {"need_additional_info": True},
        ),
        (
            ApplicationHandlingYouthApplicationFactory,
            [YouthApplicationStatus.APPLICATION_HANDLING.value],
            {"need_additional_info": True},
        ),
        (
            RejectableYouthApplicationFactory,
            YouthApplicationStatus.rejectable_values(),
            {},
        ),
        (
            RejectedYouthApplicationFactory,
            [YouthApplicationStatus.REJECTED.value],
            {},
        ),
        (
            UnhandledYouthApplicationFactory,
            YouthApplicationStatus.unhandled_values(),
            {},
        ),
        (
            AwaitingManualProcessingYouthApplicationFactory,
            [YouthApplicationStatus.AWAITING_MANUAL_PROCESSING.value],
            {},
        ),
        (
            InactiveNoNeedAdditionalInfoYouthApplicationFactory,
            [YouthApplicationStatus.SUBMITTED.value],
            {"need_additional_info": False},
        ),
        (
            InactiveNeedAdditionalInfoYouthApplicationFactory,
            [YouthApplicationStatus.SUBMITTED.value],
            {"need_additional_info": True},
        ),
        (
            InactiveVtjTestCaseYouthApplicationFactory,
            [YouthApplicationStatus.SUBMITTED.value],
            {},
        ),
        (
            AcceptableNonVtjYouthApplicationFactory,
            YouthApplicationStatus.ADDITIONAL_INFORMATION_PROVIDED.value,
            EXPECTED_NON_VTJ_YOUTH_APPLICATION_ATTRIBUTES,
        ),
        (
            AcceptedNonVtjYouthApplicationFactory,
            YouthApplicationStatus.ACCEPTED.value,
            EXPECTED_NON_VTJ_YOUTH_APPLICATION_ATTRIBUTES,
        ),
        (
            RejectedNonVtjYouthApplicationFactory,
            YouthApplicationStatus.REJECTED.value,
            EXPECTED_NON_VTJ_YOUTH_APPLICATION_ATTRIBUTES,
        ),
    ],
)
def test_youth_application_factory(  # noqa: C901
    make_youth_application_activation_link_unexpired,
    youth_application_factory,
    expected_statuses,
    expected_attribute_values: dict,
):
    for _ in range(20):  # Run more than once because factories generate random data
        youth_application: YouthApplication = youth_application_factory()
        status = youth_application.status
        assert status in expected_statuses
        is_active_status = status in YouthApplicationStatus.active_values()
        is_handled_status = status in YouthApplicationStatus.handled_values()
        is_accepted_status = status == YouthApplicationStatus.ACCEPTED.value
        is_rejected_status = status == YouthApplicationStatus.REJECTED.value
        is_additional_information_requested_status = (
            status == YouthApplicationStatus.ADDITIONAL_INFORMATION_REQUESTED.value
        )
        assert youth_application.is_active == is_active_status
        assert youth_application.can_activate == (not is_active_status)
        assert youth_application.is_accepted == is_accepted_status
        assert youth_application.is_rejected == is_rejected_status
        assert (
            youth_application.can_set_additional_info
            == is_additional_information_requested_status
        )
        assert youth_application.is_handled == is_handled_status
        assert (youth_application.handler is not None) == is_handled_status
        assert (youth_application.handled_at is not None) == is_handled_status
        assert youth_application.has_youth_summer_voucher == is_accepted_status

        if status not in YouthApplicationStatus.can_have_additional_info_values():
            assert not youth_application.has_additional_info

        if status in YouthApplicationStatus.must_have_additional_info_values():
            assert youth_application.has_additional_info

        if status == YouthApplicationStatus.ADDITIONAL_INFORMATION_REQUESTED:
            assert youth_application.need_additional_info
            assert youth_application.can_set_additional_info
            assert not youth_application.has_additional_info
        elif status == YouthApplicationStatus.ADDITIONAL_INFORMATION_PROVIDED:
            assert youth_application.need_additional_info
            assert not youth_application.can_set_additional_info
            assert youth_application.has_additional_info

        assert youth_application.has_social_security_number == bool(
            youth_application.social_security_number
        )
        assert bool(youth_application.social_security_number) == (
            not youth_application.non_vtj_birthdate
        )
        assert bool(youth_application.social_security_number) == (
            not youth_application.creator
        )

        # Non-VTJ youth applications, i.e. youth applications without a social
        # security number, are created into state ADDITIONAL_INFORMATION_PROVIDED
        # and can only be either ACCEPTED or REJECTED after that:
        if not youth_application.has_social_security_number:
            assert youth_application.status in [
                YouthApplicationStatus.ADDITIONAL_INFORMATION_PROVIDED.value,
                YouthApplicationStatus.ACCEPTED.value,
                YouthApplicationStatus.REJECTED.value,
            ]

        # non_vtj_home_municipality can only be set if non_vtj_birthdate is set:
        assert not (
            youth_application.non_vtj_home_municipality
            and not youth_application.non_vtj_birthdate
        )

        if youth_application.has_social_security_number:
            assert youth_application.birthdate == social_security_number_birthdate(
                youth_application.social_security_number
            )
        else:
            assert youth_application.birthdate == youth_application.non_vtj_birthdate

        # Test VTJ test cases
        if youth_application.is_vtj_test_case:
            vtj_test_case = youth_application.vtj_test_case

            if vtj_test_case == VtjTestCase.NO_ANSWER:
                with pytest.raises(ReadTimeout):
                    youth_application.encrypted_original_vtj_json = (
                        VTJService.fetch_vtj_json(youth_application, end_user="")
                    )
            else:
                youth_application.encrypted_original_vtj_json = (
                    VTJService.fetch_vtj_json(youth_application, end_user="")
                )
            youth_application.encrypted_handler_vtj_json = (
                youth_application.encrypted_original_vtj_json
            )

            if vtj_test_case == VtjTestCase.DEAD:
                assert youth_application.is_applicant_dead_according_to_vtj
            elif vtj_test_case == VtjTestCase.WRONG_LAST_NAME:
                assert not youth_application.is_last_name_as_in_vtj
            elif vtj_test_case == VtjTestCase.NOT_FOUND:
                assert not youth_application.is_social_security_number_valid_according_to_vtj
            elif vtj_test_case == VtjTestCase.NO_ANSWER:
                assert youth_application.encrypted_original_vtj_json is None
            elif vtj_test_case == VtjTestCase.HOME_MUNICIPALITY_HELSINKI:
                assert youth_application.vtj_home_municipality == "Helsinki"
                assert youth_application.is_helsinkian
            elif vtj_test_case == VtjTestCase.HOME_MUNICIPALITY_UTSJOKI:
                assert youth_application.vtj_home_municipality == "Utsjoki"
                assert not youth_application.is_helsinkian

        # If additional info has been provided it must have been initially needed
        if youth_application.has_additional_info:
            assert youth_application.need_additional_info

        # Test expected attribute values
        for attribute_name, expected_value in expected_attribute_values.items():
            assert hasattr(youth_application, attribute_name)
            assert getattr(youth_application, attribute_name) == expected_value


@pytest.mark.django_db
@pytest.mark.parametrize(
    "youth_application_factory",
    [
        AdditionalInfoRequestedYouthApplicationFactory,
        AdditionalInfoProvidedYouthApplicationFactory,
        InactiveNeedAdditionalInfoYouthApplicationFactory,
        AcceptableNonVtjYouthApplicationFactory,
        AcceptedNonVtjYouthApplicationFactory,
        RejectedNonVtjYouthApplicationFactory,
    ],
)
@pytest.mark.parametrize("next_public_mock_flag", [False, True])
@pytest.mark.parametrize("next_public_disable_vtj", [False, True])
@pytest.mark.parametrize(
    "freeze_date", ["2021-01-01", "2021-06-15", "2021-12-31", "2023-07-16"]
)
def test_need_additional_info(
    settings,
    make_youth_application_activation_link_unexpired,
    youth_application_factory,
    next_public_mock_flag: bool,
    next_public_disable_vtj: bool,
    freeze_date: str,
):
    settings.NEXT_PUBLIC_MOCK_FLAG = next_public_mock_flag
    settings.NEXT_PUBLIC_DISABLE_VTJ = next_public_disable_vtj
    for _ in range(10):  # Run more than once because factories generate random data
        with freeze_time(freeze_date):
            youth_application: YouthApplication = youth_application_factory()
            assert youth_application.need_additional_info


@pytest.mark.django_db
@pytest.mark.parametrize(
    "youth_application_factory", [InactiveNoNeedAdditionalInfoYouthApplicationFactory]
)
@pytest.mark.parametrize("next_public_mock_flag", [False, True])
@pytest.mark.parametrize("next_public_disable_vtj", [False, True])
@pytest.mark.parametrize(
    "freeze_date", ["2021-01-01", "2021-06-15", "2021-12-31", "2023-07-16"]
)
def test_no_need_additional_info(
    settings,
    make_youth_application_activation_link_unexpired,
    youth_application_factory,
    next_public_mock_flag: bool,
    next_public_disable_vtj: bool,
    freeze_date: str,
):
    settings.NEXT_PUBLIC_MOCK_FLAG = next_public_mock_flag
    settings.NEXT_PUBLIC_DISABLE_VTJ = next_public_disable_vtj
    for _ in range(10):  # Run more than once because factories generate random data
        with freeze_time(freeze_date):
            youth_application: YouthApplication = youth_application_factory()
            # If VTJ is disabled, additional info is always needed, otherwise not
            assert youth_application.need_additional_info == next_public_disable_vtj


@pytest.mark.django_db
def test_youth_summer_voucher_factory():
    # Run more than once because factories generate random data
    youth_summer_vouchers = YouthSummerVoucherFactory.create_batch(size=20)

    for youth_summer_voucher in youth_summer_vouchers:
        assert youth_summer_voucher.summer_voucher_serial_number >= 1
        assert youth_summer_voucher.target_group

    summer_voucher_serial_numbers = [
        youth_summer_voucher.summer_voucher_serial_number
        for youth_summer_voucher in youth_summer_vouchers
    ]
    assert len(set(summer_voucher_serial_numbers)) == len(
        summer_voucher_serial_numbers
    ), "Duplicates in youth summer voucher serial numbers"

    youth_application_pks = [
        youth_summer_voucher.youth_application_id
        for youth_summer_voucher in youth_summer_vouchers
    ]
    assert len(set(youth_application_pks)) == len(youth_application_pks), (
        "Duplicates in youth application primary keys"
    )


@pytest.mark.django_db
@pytest.mark.parametrize(
    ("factory_cls", "expected_status"),
    [
        (DraftEmployerApplicationFactory, EmployerApplicationStatus.DRAFT.value),
        (
            SubmittedEmployerApplicationFactory,
            EmployerApplicationStatus.SUBMITTED.value,
        ),
        (
            AdditionalInfoRequestedEmployerApplicationFactory,
            EmployerApplicationStatus.ADDITIONAL_INFORMATION_REQUESTED.value,
        ),
        (
            AdditionalInfoProvidedEmployerApplicationFactory,
            EmployerApplicationStatus.ADDITIONAL_INFORMATION_PROVIDED.value,
        ),
        (
            ApplicationHandlingEmployerApplicationFactory,
            EmployerApplicationStatus.APPLICATION_HANDLING.value,
        ),
        (
            PaymentReviewEmployerApplicationFactory,
            EmployerApplicationStatus.PAYMENT_REVIEW.value,
        ),
        (
            AcceptedForPaymentEmployerApplicationFactory,
            EmployerApplicationStatus.ACCEPTED_FOR_PAYMENT.value,
        ),
        (
            ReceivedByPaymentSystemEmployerApplicationFactory,
            EmployerApplicationStatus.RECEIVED_BY_PAYMENT_SYSTEM.value,
        ),
        (
            ErrorInPaymentEmployerApplicationFactory,
            EmployerApplicationStatus.ERROR_IN_PAYMENT.value,
        ),
        (RejectedEmployerApplicationFactory, EmployerApplicationStatus.REJECTED.value),
        (
            CancelledEmployerApplicationFactory,
            EmployerApplicationStatus.CANCELLED.value,
        ),
    ],
)
def test_employer_application_status_factories(factory_cls, expected_status):
    """Status-specific employer factories populate workflow fields and auto-create 1 qualifying voucher."""
    app = factory_cls()
    app.full_clean()

    assert app.status == expected_status
    assert (app.submitted_at is None) == (
        expected_status == EmployerApplicationStatus.DRAFT.value
    )
    assert app.summer_vouchers.count() == 1

    voucher = app.summer_vouchers.first()
    voucher.full_clean()
    assert voucher.youth_summer_voucher is not None
    assert voucher.ordering == 0
    assert voucher.is_exported == (
        expected_status == EmployerApplicationStatus.RECEIVED_BY_PAYMENT_SYSTEM.value
    )
    if expected_status == EmployerApplicationStatus.RECEIVED_BY_PAYMENT_SYSTEM.value:
        assert voucher.invoiced_at is not None
        assert voucher.talpa_request_id == f"sample-talpa-{app.pk}"
    elif expected_status == EmployerApplicationStatus.ERROR_IN_PAYMENT.value:
        assert voucher.talpa_request_id == f"sample-talpa-err-{app.pk}"
    else:
        assert voucher.talpa_request_id == ""

    if expected_status == EmployerApplicationStatus.APPLICATION_HANDLING.value:
        assert app.assignee is not None
    if (
        expected_status
        == EmployerApplicationStatus.ADDITIONAL_INFORMATION_PROVIDED.value
    ):
        assert app.additional_info_provided_at is not None
    if expected_status in EmployerApplicationStatus.handled_values():
        assert app.handler is not None
        assert app.handled_at is not None
    if expected_status in (
        EmployerApplicationStatus.ACCEPTED_FOR_PAYMENT.value,
        EmployerApplicationStatus.RECEIVED_BY_PAYMENT_SYSTEM.value,
        EmployerApplicationStatus.ERROR_IN_PAYMENT.value,
    ):
        assert app.approver is not None
        assert app.accepted_for_payment_at is not None
    if expected_status == EmployerApplicationStatus.REJECTED.value:
        assert (
            app.rejection_reason
            == EmployerApplicationRejectionReason.EMPLOYMENT_CRITERIA_NOT_MET.value
        )


@pytest.mark.django_db
def test_employer_application_status_factory_voucher_count_overrides():
    """``vouchers__count`` overrides default voucher creation (0 or multi-voucher ordering)."""
    empty_app = SubmittedEmployerApplicationFactory(vouchers__count=0)
    assert empty_app.summer_vouchers.count() == 0

    multi_app = SubmittedEmployerApplicationFactory(vouchers__count=2)
    assert list(
        multi_app.summer_vouchers.order_by("ordering").values_list(
            "ordering", flat=True
        )
    ) == [0, 1]


@pytest.mark.django_db
def test_pdf_attachment_factories(settings, tmp_path):
    """``PdfAttachmentFactory`` and ``YouthPdfAttachmentFactory`` produce valid PDFs passing ``full_clean()``."""
    settings.MEDIA_ROOT = str(tmp_path)

    employer_attachment = PdfAttachmentFactory()
    youth_attachment = YouthPdfAttachmentFactory()

    for attachment in (employer_attachment, youth_attachment):
        assert attachment.content_type == "application/pdf"
        attachment.full_clean()
        with attachment.attachment_file.open("rb") as f:
            content = f.read()
        assert content.startswith(b"%PDF-1.4\n")
        assert b"startxref\n164\n%%EOF\n" in content
