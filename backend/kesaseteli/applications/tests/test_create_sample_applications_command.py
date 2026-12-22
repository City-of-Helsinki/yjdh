"""Unit tests for the ``create_sample_applications`` management command.

Verifies CLI safety guards (DEBUG mode, VTJ disabled/mocked prerequisite,
argument bounds), all presets and scenario invariants, multi-year timestamp and
configuration alignment, export queryset compatibility, user/company targeting,
opt-in PDF attachments, and model validation via ``full_clean()``.
"""

from datetime import date
from io import StringIO

import pytest
from django.core.management import call_command
from django.core.management.base import CommandError

from applications.enums import (
    AttachmentType,
    EmployerApplicationRejectionReason,
    EmployerApplicationStatus,
    YouthApplicationStatus,
)
from applications.models import (
    Attachment,
    EmployerApplication,
    EmployerSummerVoucher,
    SummerVoucherConfiguration,
    TimelineActivityLog,
    YouthApplication,
    YouthSummerVoucher,
)
from applications.sample_data import (
    EMPLOYER_SCENARIO_KEYS,
    PRESETS,
    SCENARIO_SPECS,
    YOUTH_SCENARIO_KEYS,
)
from common.tests.factories import CompanyFactory
from handler_notes.models import Note
from shared.common.tests.factories import StaffUserFactory, UserFactory


@pytest.fixture(autouse=True)
def _disable_vtj_by_default(settings):
    settings.NEXT_PUBLIC_DISABLE_VTJ = True
    settings.NEXT_PUBLIC_MOCK_FLAG = False


@pytest.mark.django_db
@pytest.mark.parametrize("debug_flag", [True, False])
def test_list_outputs_presets_and_scenarios_without_creating_records(
    settings, debug_flag
):
    """``--list`` prints all presets/scenarios without DB writes, even when DEBUG=False or live VTJ is on."""
    settings.DEBUG = debug_flag
    settings.NEXT_PUBLIC_DISABLE_VTJ = False
    settings.NEXT_PUBLIC_MOCK_FLAG = False
    initial_config_count = SummerVoucherConfiguration.objects.count()
    out = StringIO()

    call_command("create_sample_applications", "--list", stdout=out)

    output = out.getvalue()
    for preset_name in PRESETS:
        assert preset_name in output
    for scenario_key in SCENARIO_SPECS:
        assert scenario_key in output

    assert YouthApplication.objects.count() == 0
    assert EmployerApplication.objects.count() == 0
    assert SummerVoucherConfiguration.objects.count() == initial_config_count


@pytest.mark.django_db
def test_requires_preset_or_scenarios(settings):
    """Running without ``--preset`` or ``--scenarios`` raises ``CommandError``."""
    settings.DEBUG = True

    with pytest.raises(CommandError, match="Nothing to create"):
        call_command("create_sample_applications")


@pytest.mark.django_db
def test_refuses_when_debug_is_false_without_force(settings):
    """Refuses to create records when ``DEBUG=False`` unless ``--force`` is passed."""
    settings.DEBUG = False

    with pytest.raises(CommandError, match="settings.DEBUG is False"):
        call_command("create_sample_applications", "--preset", "basic")

    assert YouthApplication.objects.count() == 0
    assert EmployerApplication.objects.count() == 0


@pytest.mark.django_db
def test_allows_when_debug_is_false_with_force(settings):
    """Allows creation when ``DEBUG=False`` if ``--force`` is explicitly passed."""
    settings.DEBUG = False
    out = StringIO()

    call_command(
        "create_sample_applications",
        "--scenarios",
        "youth_accepted",
        "--force",
        stdout=out,
    )

    assert YouthApplication.objects.count() == 1
    assert "Created 1 application(s):" in out.getvalue()


@pytest.mark.django_db
@pytest.mark.parametrize("use_force", [False, True])
def test_refuses_when_vtj_is_neither_disabled_nor_mocked(settings, use_force):
    """Refuses creation (even with ``--force``) when live VTJ is enabled."""
    settings.DEBUG = True
    settings.NEXT_PUBLIC_DISABLE_VTJ = False
    settings.NEXT_PUBLIC_MOCK_FLAG = False

    args = ["--scenarios", "youth_additional_info_provided"]
    if use_force:
        args.append("--force")

    with pytest.raises(CommandError, match="live VTJ is enabled"):
        call_command("create_sample_applications", *args)

    assert YouthApplication.objects.count() == 0
    assert EmployerApplication.objects.count() == 0


@pytest.mark.django_db
@pytest.mark.parametrize(
    ("disable_vtj", "mock_flag"),
    [
        (True, False),
        (False, True),
    ],
)
def test_allows_when_vtj_is_disabled_or_mocked(settings, disable_vtj, mock_flag):
    """Allows creation when either ``NEXT_PUBLIC_DISABLE_VTJ`` or ``NEXT_PUBLIC_MOCK_FLAG`` is True."""
    settings.DEBUG = True
    settings.NEXT_PUBLIC_DISABLE_VTJ = disable_vtj
    settings.NEXT_PUBLIC_MOCK_FLAG = mock_flag

    call_command(
        "create_sample_applications",
        "--scenarios",
        "youth_additional_info_provided",
    )

    assert YouthApplication.objects.count() == 1


@pytest.mark.django_db
@pytest.mark.parametrize("invalid_count", [0, -2])
def test_invalid_count_raises_command_error(settings, invalid_count):
    """Rejects ``--count`` values less than 1 with ``CommandError``."""
    settings.DEBUG = True

    with pytest.raises(CommandError, match="--count must be at least 1"):
        call_command(
            "create_sample_applications",
            "--scenarios",
            "youth_submitted",
            "--count",
            str(invalid_count),
        )


@pytest.mark.django_db
def test_invalid_year_raises_command_error(settings):
    """Rejects ``--year`` values earlier than 2020 with ``CommandError``."""
    settings.DEBUG = True

    with pytest.raises(CommandError, match="--year must be 2020 or later"):
        call_command(
            "create_sample_applications",
            "--scenarios",
            "youth_submitted",
            "--year",
            "2019",
        )


@pytest.mark.django_db
def test_preset_youth_creates_all_youth_scenarios(settings):
    """``--preset youth`` creates all 7 youth scenarios with expected statuses, vouchers, notes, and non-VTJ fields."""
    settings.DEBUG = True
    out = StringIO()

    call_command("create_sample_applications", "--preset", "youth", stdout=out)

    assert YouthApplication.objects.count() == len(YOUTH_SCENARIO_KEYS)
    assert EmployerApplication.objects.count() == 0
    assert Attachment.objects.count() == 0

    statuses = set(YouthApplication.objects.values_list("status", flat=True))
    assert statuses == {
        YouthApplicationStatus.SUBMITTED.value,
        YouthApplicationStatus.ADDITIONAL_INFORMATION_REQUESTED.value,
        YouthApplicationStatus.ADDITIONAL_INFORMATION_PROVIDED.value,
        YouthApplicationStatus.APPLICATION_HANDLING.value,
        YouthApplicationStatus.ACCEPTED.value,
        YouthApplicationStatus.REJECTED.value,
    }

    # Non-VTJ application has empty SSN and a creator
    non_vtj_apps = YouthApplication.objects.filter(creator__isnull=False)
    assert non_vtj_apps.count() == 1
    assert non_vtj_apps.first().social_security_number == ""

    # Accepted application has a YouthSummerVoucher
    accepted_app = YouthApplication.objects.get(
        status=YouthApplicationStatus.ACCEPTED.value
    )
    assert accepted_app.has_youth_summer_voucher
    assert accepted_app.handler is not None
    assert accepted_app.handled_at is not None

    # Handling application is assigned and has a note
    handling_app = YouthApplication.objects.get(
        status=YouthApplicationStatus.APPLICATION_HANDLING.value
    )
    assert handling_app.assignee is not None
    assert handling_app.notes.count() == 1

    # Submitted application is inactive
    submitted_app = YouthApplication.objects.get(
        status=YouthApplicationStatus.SUBMITTED.value
    )
    assert submitted_app.receipt_confirmed_at is None
    assert not submitted_app.has_activation_link_expired

    # Additional info requested & provided fields
    info_requested = YouthApplication.objects.get(
        status=YouthApplicationStatus.ADDITIONAL_INFORMATION_REQUESTED.value
    )
    assert info_requested.is_unlisted_school is True
    assert info_requested.receipt_confirmed_at is not None
    assert info_requested.additional_info_provided_at is None

    info_provided = YouthApplication.objects.filter(
        status=YouthApplicationStatus.ADDITIONAL_INFORMATION_PROVIDED.value,
        creator__isnull=True,
    ).get()
    assert info_provided.additional_info_provided_at is not None
    assert len(info_provided.additional_info_user_reasons) >= 1

    # Rejected application has handler, handled_at, note, and no voucher
    rejected_app = YouthApplication.objects.get(
        status=YouthApplicationStatus.REJECTED.value
    )
    assert rejected_app.handler is not None
    assert rejected_app.handled_at is not None
    assert rejected_app.notes.count() == 1
    assert not rejected_app.has_youth_summer_voucher


@pytest.mark.django_db
def test_preset_employer_creates_all_employer_scenarios_and_export_querysets(settings):
    """``--preset employer`` creates all 11 employer statuses, multi-voucher ordering, Talpa fields, and export querysets."""
    settings.DEBUG = True
    out = StringIO()

    call_command("create_sample_applications", "--preset", "employer", stdout=out)

    assert EmployerApplication.objects.count() == len(EMPLOYER_SCENARIO_KEYS)
    # employer_submitted has 2 vouchers; the other 10 have 1 voucher each -> 12 total
    assert EmployerSummerVoucher.objects.count() == 12
    assert YouthSummerVoucher.objects.count() == 12
    assert Attachment.objects.count() == 0

    statuses = set(EmployerApplication.objects.values_list("status", flat=True))
    assert statuses == set(EmployerApplicationStatus.values)

    # Multi-voucher ordering on employer_submitted
    submitted_app = EmployerApplication.objects.get(
        status=EmployerApplicationStatus.SUBMITTED.value
    )
    assert list(
        submitted_app.summer_vouchers.order_by("ordering").values_list(
            "ordering", flat=True
        )
    ) == [0, 1]

    # Draft has no submitted_at
    draft_app = EmployerApplication.objects.get(
        status=EmployerApplicationStatus.DRAFT.value
    )
    assert draft_app.submitted_at is None

    # Talpa exportable queryset includes employer_accepted_for_payment
    talpa_vouchers = EmployerSummerVoucher.objects.talpa_exportable().for_export()
    assert talpa_vouchers.count() == 1
    accepted_app = talpa_vouchers.first().application
    assert accepted_app.status == EmployerApplicationStatus.ACCEPTED_FOR_PAYMENT.value
    assert accepted_app.approver is not None
    assert accepted_app.accepted_for_payment_at is not None

    # Received by payment system has is_exported, invoiced_at, and talpa_request_id
    received_app = EmployerApplication.objects.get(
        status=EmployerApplicationStatus.RECEIVED_BY_PAYMENT_SYSTEM.value
    )
    received_voucher = received_app.summer_vouchers.first()
    assert received_voucher.is_exported is True
    assert received_voucher.invoiced_at is not None
    assert received_voucher.talpa_request_id == f"sample-talpa-{received_app.pk}"

    # Error in payment has talpa_request_id and note
    error_app = EmployerApplication.objects.get(
        status=EmployerApplicationStatus.ERROR_IN_PAYMENT.value
    )
    error_voucher = error_app.summer_vouchers.first()
    assert error_voucher.is_exported is False
    assert error_voucher.talpa_request_id == f"sample-talpa-err-{error_app.pk}"
    assert error_app.notes.count() == 1

    # Rejected has structured rejection reason and note
    rejected_app = EmployerApplication.objects.get(
        status=EmployerApplicationStatus.REJECTED.value
    )
    assert (
        rejected_app.rejection_reason
        == EmployerApplicationRejectionReason.EMPLOYMENT_CRITERIA_NOT_MET.value
    )
    assert rejected_app.handler is not None
    assert rejected_app.handled_at is not None
    assert rejected_app.notes.count() == 1

    # Cancelled has handler and handled_at
    cancelled_app = EmployerApplication.objects.get(
        status=EmployerApplicationStatus.CANCELLED.value
    )
    assert cancelled_app.handler is not None
    assert cancelled_app.handled_at is not None


@pytest.mark.django_db
def test_preset_handler_queue_and_unhandled_export_queryset(settings):
    """``--preset handler_queue`` populates unhandled youth/employer queues and ``unhandled().for_export()``."""
    settings.DEBUG = True

    call_command("create_sample_applications", "--preset", "handler_queue")

    # 3 youth + 5 employer (employer_submitted has 2 vouchers -> 6 employer vouchers)
    assert EmployerApplication.objects.count() == 5
    assert EmployerSummerVoucher.objects.unhandled().for_export().count() == 6
    assert (
        YouthApplication.objects.filter(
            status__in=[
                YouthApplicationStatus.ADDITIONAL_INFORMATION_PROVIDED.value,
                YouthApplicationStatus.APPLICATION_HANDLING.value,
            ]
        ).count()
        == 3
    )


@pytest.mark.django_db
def test_preset_basic_and_all(settings):
    """``--preset basic`` and ``--preset all`` create the expected cumulative application and voucher counts."""
    settings.DEBUG = True

    call_command("create_sample_applications", "--preset", "basic")
    # basic: 4 standalone youth + 6 employer (employer_submitted has 2 vouchers -> 7 linked youth)
    assert EmployerApplication.objects.count() == 6
    assert EmployerSummerVoucher.objects.count() == 7
    assert YouthApplication.objects.count() == 11

    call_command("create_sample_applications", "--preset", "all")
    # all adds: 7 standalone youth + 11 employer (12 linked youth)
    assert EmployerApplication.objects.count() == 6 + len(EMPLOYER_SCENARIO_KEYS)
    assert EmployerSummerVoucher.objects.count() == 7 + 12
    assert YouthApplication.objects.count() == 11 + len(YOUTH_SCENARIO_KEYS) + 12


@pytest.mark.django_db
def test_scenarios_deduplicates_with_preset(settings):
    """Combining ``--preset`` and ``--scenarios`` deduplicates overlapping scenario keys."""
    settings.DEBUG = True
    out = StringIO()

    call_command(
        "create_sample_applications",
        "--preset",
        "youth",
        "--scenarios",
        "youth_accepted",
        "employer_draft",
        stdout=out,
    )

    # 7 youth scenarios (youth_accepted not duplicated) + 1 employer_draft
    assert EmployerApplication.objects.count() == 1
    assert f"Created {len(YOUTH_SCENARIO_KEYS) + 1} application(s):" in out.getvalue()


@pytest.mark.django_db
def test_year_flag_aligns_timestamps_config_and_annual_export(settings):
    """``--year`` backdates all model timestamps, preserves existing config values, and populates ``annual(year)``."""
    settings.DEBUG = True
    existing_config, _ = SummerVoucherConfiguration.objects.update_or_create(
        year=2024,
        defaults={
            "target_group": settings.SUMMER_VOUCHER_DEFAULT_TARGET_GROUPS,
            "voucher_value_in_euros": 325,
            "min_work_compensation_in_euros": 500,
            "min_work_hours": 60,
        },
    )

    call_command(
        "create_sample_applications",
        "--scenarios",
        "youth_application_handling",
        "employer_submitted",
        "employer_rejected",
        "--year",
        "2024",
    )

    # Existing config was not overwritten
    existing_config.refresh_from_db()
    assert existing_config.voucher_value_in_euros == 325

    for youth_app in YouthApplication.objects.all():
        assert youth_app.created_at.year == 2024
    for youth_voucher in YouthSummerVoucher.objects.all():
        assert youth_voucher.created_at.year == 2024
    for emp_app in EmployerApplication.objects.all():
        assert emp_app.created_at.year == 2024
        assert emp_app.submitted_at.year == 2024
    for emp_voucher in EmployerSummerVoucher.objects.all():
        assert emp_voucher.created_at.year == 2024
        assert emp_voucher.employment_start_date == date(2024, 6, 1)
        assert emp_voucher.employment_end_date == date(2024, 7, 31)
        assert emp_voucher.value_in_euros == 325
    for note in Note.objects.all():
        assert note.created_at.year == 2024

    # 2 vouchers from employer_submitted + 1 from employer_rejected = 3
    assert EmployerSummerVoucher.objects.annual(2024).for_export().count() == 3


@pytest.mark.django_db
def test_auto_creates_summer_voucher_configuration_when_missing(settings):
    """Creates a default ``SummerVoucherConfiguration`` for ``--year`` when none exists."""
    settings.DEBUG = True
    SummerVoucherConfiguration.objects.filter(year=2025).delete()
    assert not SummerVoucherConfiguration.objects.filter(year=2025).exists()

    call_command(
        "create_sample_applications",
        "--scenarios",
        "youth_accepted",
        "--year",
        "2025",
    )

    config = SummerVoucherConfiguration.objects.get(year=2025)
    assert (
        config.voucher_value_in_euros == settings.SUMMER_VOUCHER_DEFAULT_VOUCHER_VALUE
    )


@pytest.mark.django_db
def test_business_id_attaches_employer_apps_to_existing_company(settings):
    """``--business-id`` attaches all generated employer applications to the specified existing ``Company``."""
    settings.DEBUG = True
    company = CompanyFactory(business_id="1234567-8", name="Test Target Co")

    call_command(
        "create_sample_applications",
        "--scenarios",
        "employer_draft",
        "employer_submitted",
        "--business-id",
        "1234567-8",
    )

    assert EmployerApplication.objects.count() == 2
    assert list(EmployerApplication.objects.values_list("company_id", flat=True)) == [
        company.pk,
        company.pk,
    ]


@pytest.mark.django_db
def test_unknown_business_id_raises_command_error(settings):
    """Unknown ``--business-id`` raises ``CommandError``."""
    settings.DEBUG = True

    with pytest.raises(CommandError, match="was not found"):
        call_command(
            "create_sample_applications",
            "--scenarios",
            "employer_draft",
            "--business-id",
            "9999999-9",
        )


@pytest.mark.django_db
def test_handler_username_reuses_specified_handler_without_spawning_extras(settings):
    """``--handler-username`` reuses that staff user for assignee/handler/approver/notes without creating extra staff."""
    settings.DEBUG = True
    handler = StaffUserFactory(username="my_handler")

    call_command(
        "create_sample_applications",
        "--scenarios",
        "youth_application_handling",
        "employer_accepted_for_payment",
        "--handler-username",
        "my_handler",
    )

    # No extra staff users created
    assert handler.__class__.objects.filter(is_staff=True).count() == 1
    emp_app = EmployerApplication.objects.get()
    assert emp_app.handler == handler
    assert emp_app.approver == handler
    linked_youth = (
        emp_app.summer_vouchers.first().youth_summer_voucher.youth_application
    )
    assert linked_youth.handler == handler
    handling_youth = YouthApplication.objects.get(
        status=YouthApplicationStatus.APPLICATION_HANDLING.value
    )
    assert handling_youth.assignee == handler
    assert handling_youth.notes.first().author == handler


@pytest.mark.django_db
def test_fallback_handler_handles_existing_inactive_sample_handler(settings):
    """Fallback handler avoids username collision when an inactive ``sample_handler`` already exists."""
    settings.DEBUG = True
    UserFactory(username="sample_handler", is_active=False, is_staff=True)

    call_command(
        "create_sample_applications",
        "--scenarios",
        "employer_accepted_for_payment",
    )

    emp_app = EmployerApplication.objects.get()
    assert emp_app.approver is not None
    assert emp_app.approver.is_active is True
    assert emp_app.approver.is_superuser is True
    assert emp_app.approver.username.startswith("sample_handler_")


@pytest.mark.django_db
def test_invalid_or_non_staff_handler_username_raises_command_error(settings):
    """Rejects non-staff, inactive staff, and nonexistent ``--handler-username`` values."""
    settings.DEBUG = True
    UserFactory(username="regular_user", is_staff=False, is_superuser=False)
    StaffUserFactory(username="inactive_staff", is_active=False)

    for bad_username in ("regular_user", "inactive_staff", "nonexistent"):
        with pytest.raises(CommandError, match="Active handler user"):
            call_command(
                "create_sample_applications",
                "--scenarios",
                "youth_accepted",
                "--handler-username",
                bad_username,
            )


@pytest.mark.django_db
def test_with_attachments_creates_valid_pdf_attachments(settings, tmp_path):
    """``--with-attachments`` writes valid PDF files and backdates both attachments and ``TimelineActivityLog``."""
    settings.DEBUG = True
    settings.MEDIA_ROOT = str(tmp_path)

    call_command(
        "create_sample_applications",
        "--scenarios",
        "youth_additional_info_provided",
        "employer_draft",
        "employer_submitted",
        "--year",
        "2024",
        "--with-attachments",
    )

    # 1 youth attachment + 2 employer vouchers * 2 attachments (contract + payslip) = 5
    # (employer_draft gets 0 attachments)
    assert Attachment.objects.count() == 5
    for attachment in Attachment.objects.all():
        assert attachment.content_type == "application/pdf"
        assert attachment.author is not None
        assert attachment.created_at.year == 2024
        with attachment.attachment_file.open("rb") as f:
            assert f.read().startswith(b"%PDF-1.4")
        attachment.full_clean()

    for log in TimelineActivityLog.objects.all():
        assert log.created_at.year == 2024

    youth_attachments = Attachment.objects.filter(youth_application__isnull=False)
    assert youth_attachments.count() == 1
    assert (
        youth_attachments.first().attachment_type == AttachmentType.UNCLASSIFIED.value
    )

    employer_attachments = Attachment.objects.filter(summer_voucher__isnull=False)
    assert employer_attachments.count() == 4
    assert set(employer_attachments.values_list("attachment_type", flat=True)) == {
        AttachmentType.EMPLOYMENT_CONTRACT.value,
        AttachmentType.PAYSLIP.value,
    }


@pytest.mark.django_db
def test_prefix_and_count_and_full_clean(settings):
    """``--prefix`` and ``--count`` tag/multiply records and every generated model passes ``full_clean()``."""
    settings.DEBUG = True

    call_command(
        "create_sample_applications",
        "--scenarios",
        "youth_accepted",
        "employer_submitted",
        "employer_rejected",
        "--prefix",
        "[Sample]",
        "--count",
        "2",
    )

    assert EmployerApplication.objects.count() == 4
    for emp_app in EmployerApplication.objects.all():
        assert emp_app.company.name.startswith("[Sample] ")
        emp_app.full_clean()

    for emp_voucher in EmployerSummerVoucher.objects.all():
        emp_voucher.full_clean()

    for youth_voucher in YouthSummerVoucher.objects.all():
        youth_voucher.full_clean()

    for note in Note.objects.all():
        note.full_clean()

    # 2 standalone youth_accepted + (2*2 + 2*1) linked youth apps = 8
    assert YouthApplication.objects.count() == 8
    for youth_app in YouthApplication.objects.all():
        assert youth_app.first_name.startswith("[Sample] ")
        youth_app.full_clean()
