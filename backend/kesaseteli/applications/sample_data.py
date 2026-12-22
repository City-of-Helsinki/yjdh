"""Sample application specs, presets, and FactoryBoy builders for Kesäseteli.

Used by the ``create_sample_applications`` management command to populate
realistic youth and employer applications across workflow states in local,
dev, test, and staging environments (never production).

Architecture:
    - ``common.tests.factories`` owns model/status defaults, linked summer
      vouchers, and valid PDF attachments.
    - ``BaseApplicationSpec`` subclasses bind each scenario key in
      ``SCENARIO_SPECS`` to its FactoryBoy factory class and group them into
      ``PRESETS``.
    - ``SampleDataContext`` carries immutable per-run parameters (target year,
      prefix, handler/employer users, optional company, attachments toggle).
    - ``BaseApplicationBuilder`` implements the shared ``create()`` template
      method (atomic transaction, timestamp backdating, optional internal note,
      and DB refresh), specialized by ``YouthApplicationBuilder`` and
      ``EmployerApplicationBuilder``.
"""

import uuid
from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from io import StringIO

import factory
from django.core.management import call_command
from django.db import transaction
from django.utils import timezone

from applications.enums import (
    AttachmentType,
    EMPLOYER_REQUIRED_ATTACHMENT_TYPES,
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
)
from common.tests.factories import (
    AcceptableNonVtjYouthApplicationFactory,
    AcceptedForPaymentEmployerApplicationFactory,
    AcceptedYouthApplicationFactory,
    AdditionalInfoProvidedEmployerApplicationFactory,
    AdditionalInfoProvidedYouthApplicationFactory,
    AdditionalInfoRequestedEmployerApplicationFactory,
    AdditionalInfoRequestedYouthApplicationFactory,
    ApplicationHandlingEmployerApplicationFactory,
    ApplicationHandlingYouthApplicationFactory,
    CancelledEmployerApplicationFactory,
    CompanyFactory,
    DraftEmployerApplicationFactory,
    ErrorInPaymentEmployerApplicationFactory,
    InactiveYouthApplicationFactory,
    PaymentReviewEmployerApplicationFactory,
    PdfAttachmentFactory,
    ReceivedByPaymentSystemEmployerApplicationFactory,
    RejectedEmployerApplicationFactory,
    RejectedYouthApplicationFactory,
    SubmittedEmployerApplicationFactory,
    YouthPdfAttachmentFactory,
)
from common.tests.faker import get_faker
from companies.models import Company
from handler_notes.enums import NoteType
from handler_notes.models import Note
from handler_notes.tests.factories import NoteFactory

MIN_CONFIGURATION_YEAR = 2020


@dataclass(frozen=True)
class BaseApplicationSpec:
    """Common scenario metadata and FactoryBoy class shared by all sample specs."""

    key: str
    summary: str
    factory_cls: type[factory.django.DjangoModelFactory]
    status: str
    assigned: bool = False
    handled: bool = False
    has_additional_info: bool = False
    note_content: str = ""


@dataclass(frozen=True)
class YouthApplicationSpec(BaseApplicationSpec):
    """Scenario specification for a sample ``YouthApplication``."""

    is_non_vtj: bool = False


@dataclass(frozen=True)
class EmployerApplicationSpec(BaseApplicationSpec):
    """Scenario specification for a sample ``EmployerApplication`` and its vouchers."""

    voucher_count: int = 1
    approved: bool = False
    exported: bool = False


ScenarioSpec = YouthApplicationSpec | EmployerApplicationSpec

SCENARIO_SPECS: dict[str, ScenarioSpec] = {
    spec.key: spec
    for spec in (
        YouthApplicationSpec(
            key="youth_submitted",
            summary="Inactive youth application awaiting email confirmation",
            factory_cls=InactiveYouthApplicationFactory,
            status=YouthApplicationStatus.SUBMITTED.value,
        ),
        YouthApplicationSpec(
            key="youth_additional_info_requested",
            summary="Activated youth application awaiting applicant's additional info",
            factory_cls=AdditionalInfoRequestedYouthApplicationFactory,
            status=YouthApplicationStatus.ADDITIONAL_INFORMATION_REQUESTED.value,
        ),
        YouthApplicationSpec(
            key="youth_additional_info_provided",
            summary="Youth application with additional info waiting in handler queue",
            factory_cls=AdditionalInfoProvidedYouthApplicationFactory,
            status=YouthApplicationStatus.ADDITIONAL_INFORMATION_PROVIDED.value,
            has_additional_info=True,
        ),
        YouthApplicationSpec(
            key="youth_application_handling",
            summary="Youth application assigned to a handler with an internal note",
            factory_cls=ApplicationHandlingYouthApplicationFactory,
            status=YouthApplicationStatus.APPLICATION_HANDLING.value,
            assigned=True,
            has_additional_info=True,
            note_content="Sample handler note: verifying school and residency details.",
        ),
        YouthApplicationSpec(
            key="youth_accepted",
            summary="Accepted youth application with an issued YouthSummerVoucher",
            factory_cls=AcceptedYouthApplicationFactory,
            status=YouthApplicationStatus.ACCEPTED.value,
            handled=True,
        ),
        YouthApplicationSpec(
            key="youth_rejected",
            summary="Rejected youth application with a handler note",
            factory_cls=RejectedYouthApplicationFactory,
            status=YouthApplicationStatus.REJECTED.value,
            handled=True,
            note_content="Sample handler note: applicant did not meet target criteria.",
        ),
        YouthApplicationSpec(
            key="youth_non_vtj",
            summary="Non-VTJ youth application (no SSN) waiting in handler queue",
            factory_cls=AcceptableNonVtjYouthApplicationFactory,
            status=YouthApplicationStatus.ADDITIONAL_INFORMATION_PROVIDED.value,
            is_non_vtj=True,
            has_additional_info=True,
        ),
        EmployerApplicationSpec(
            key="employer_draft",
            summary="Unsubmitted employer application draft (1 voucher)",
            factory_cls=DraftEmployerApplicationFactory,
            status=EmployerApplicationStatus.DRAFT.value,
        ),
        EmployerApplicationSpec(
            key="employer_submitted",
            summary="Submitted employer application in handler queue (2 vouchers)",
            factory_cls=SubmittedEmployerApplicationFactory,
            status=EmployerApplicationStatus.SUBMITTED.value,
            voucher_count=2,
        ),
        EmployerApplicationSpec(
            key="employer_additional_info_requested",
            summary="Employer application awaiting additional info from employer",
            factory_cls=AdditionalInfoRequestedEmployerApplicationFactory,
            status=EmployerApplicationStatus.ADDITIONAL_INFORMATION_REQUESTED.value,
            note_content="Sample handler note: requested clearer payslip attachment.",
        ),
        EmployerApplicationSpec(
            key="employer_additional_info_provided",
            summary="Employer application with additional info provided",
            factory_cls=AdditionalInfoProvidedEmployerApplicationFactory,
            status=EmployerApplicationStatus.ADDITIONAL_INFORMATION_PROVIDED.value,
            has_additional_info=True,
        ),
        EmployerApplicationSpec(
            key="employer_application_handling",
            summary="Employer application assigned to a handler with an internal note",
            factory_cls=ApplicationHandlingEmployerApplicationFactory,
            status=EmployerApplicationStatus.APPLICATION_HANDLING.value,
            assigned=True,
            note_content="Sample handler note: reviewing contract and work hours.",
        ),
        EmployerApplicationSpec(
            key="employer_payment_review",
            summary="Employer application ready for approver payment review",
            factory_cls=PaymentReviewEmployerApplicationFactory,
            status=EmployerApplicationStatus.PAYMENT_REVIEW.value,
            handled=True,
            note_content="Sample handler note: checked and ready for payment approval.",
        ),
        EmployerApplicationSpec(
            key="employer_accepted_for_payment",
            summary="Approved employer application ready for Talpa export",
            factory_cls=AcceptedForPaymentEmployerApplicationFactory,
            status=EmployerApplicationStatus.ACCEPTED_FOR_PAYMENT.value,
            handled=True,
            approved=True,
        ),
        EmployerApplicationSpec(
            key="employer_received_by_payment_system",
            summary="Employer application already exported and received by Talpa",
            factory_cls=ReceivedByPaymentSystemEmployerApplicationFactory,
            status=EmployerApplicationStatus.RECEIVED_BY_PAYMENT_SYSTEM.value,
            handled=True,
            approved=True,
            exported=True,
        ),
        EmployerApplicationSpec(
            key="employer_error_in_payment",
            summary="Employer application with a payment system error",
            factory_cls=ErrorInPaymentEmployerApplicationFactory,
            status=EmployerApplicationStatus.ERROR_IN_PAYMENT.value,
            handled=True,
            approved=True,
            note_content="Sample handler note: Talpa reported a payment error.",
        ),
        EmployerApplicationSpec(
            key="employer_rejected",
            summary="Rejected employer application with structured rejection reason",
            factory_cls=RejectedEmployerApplicationFactory,
            status=EmployerApplicationStatus.REJECTED.value,
            handled=True,
            note_content="Sample handler note: work hours below required minimum.",
        ),
        EmployerApplicationSpec(
            key="employer_cancelled",
            summary="Cancelled employer application",
            factory_cls=CancelledEmployerApplicationFactory,
            status=EmployerApplicationStatus.CANCELLED.value,
            handled=True,
        ),
    )
}

YOUTH_SCENARIO_KEYS: tuple[str, ...] = tuple(
    key
    for key, spec in SCENARIO_SPECS.items()
    if isinstance(spec, YouthApplicationSpec)
)

EMPLOYER_SCENARIO_KEYS: tuple[str, ...] = tuple(
    key
    for key, spec in SCENARIO_SPECS.items()
    if isinstance(spec, EmployerApplicationSpec)
)

PRESETS: dict[str, tuple[str, ...]] = {
    "basic": (
        "youth_additional_info_provided",
        "youth_application_handling",
        "youth_accepted",
        "youth_rejected",
        "employer_draft",
        "employer_submitted",
        "employer_application_handling",
        "employer_payment_review",
        "employer_accepted_for_payment",
        "employer_rejected",
    ),
    "youth": YOUTH_SCENARIO_KEYS,
    "employer": EMPLOYER_SCENARIO_KEYS,
    "handler_queue": (
        "youth_additional_info_provided",
        "youth_application_handling",
        "youth_non_vtj",
        "employer_submitted",
        "employer_additional_info_requested",
        "employer_additional_info_provided",
        "employer_application_handling",
        "employer_payment_review",
    ),
    "all": tuple(SCENARIO_SPECS.keys()),
}


def resolve_base_datetime(year: int) -> datetime:
    """Return a deterministic anchor timestamp in ``year`` on or after Feb 14.

    ``EmployerSummerVoucher.value_in_euros`` falls back to ``year - 1`` before
    Feb 14, so anchoring on/after Feb 20 (or Jun 15 for past/early-year runs)
    ensures voucher values and annual exports resolve against ``year``.
    """
    local_now = timezone.localtime()
    if year == local_now.year and (local_now.month, local_now.day) >= (2, 20):
        return local_now - timedelta(days=5)
    return datetime(year, 6, 15, 10, 0, tzinfo=timezone.get_current_timezone())


def ensure_summer_voucher_configuration(
    year: int,
) -> tuple[SummerVoucherConfiguration, bool]:
    """Ensure a ``SummerVoucherConfiguration`` exists for ``year``.

    Reuses the ``create_summervoucher_configuration`` command when missing and
    never overwrites an existing configuration.
    """
    existing = SummerVoucherConfiguration.objects.filter(year=year).first()
    if existing is not None:
        return existing, False
    call_command("create_summervoucher_configuration", year=year, stdout=StringIO())
    return SummerVoucherConfiguration.objects.get(year=year), True


@dataclass(frozen=True)
class SampleDataContext:
    """Immutable per-run parameters shared across all sample builders."""

    year: int
    base_dt: datetime
    prefix: str
    handler: object
    employer_user: object | None
    company: Company | None
    with_attachments: bool

    def apply_prefix(self, value: str, max_length: int) -> str:
        """Prepend ``self.prefix`` (if set), truncate to ``max_length``, and strip."""
        if not self.prefix:
            return value[:max_length].strip()
        return f"{self.prefix} {value}"[:max_length].strip()


class BaseApplicationBuilder[
    SpecT: BaseApplicationSpec,
    AppT: (YouthApplication, EmployerApplication),
](ABC):
    """Template-method base class for creating sample applications atomically."""

    def __init__(self, ctx: SampleDataContext) -> None:
        self.ctx = ctx

    @transaction.atomic
    def create(self, spec: SpecT, *, item_index: int = 1) -> AppT:
        """Create, backdate, annotate, and refresh a sample application record."""
        timestamps = self._build_timestamps(spec)
        app = self._create_record(spec, timestamps, item_index=item_index)
        created_dt = timestamps.get("created_at") or self.ctx.base_dt
        modified_dt = timestamps["modified_at"]

        self._set_timestamps(app, created_dt, modified_dt)
        self._create_note_if_needed(
            content_object=app,
            content=spec.note_content,
            timestamp=modified_dt,
        )
        app.refresh_from_db()
        return app

    @abstractmethod
    def _build_timestamps(self, spec: SpecT) -> dict[str, datetime | None]:
        """Compute deterministic chronological timestamps for the given spec."""

    @abstractmethod
    def _create_record(
        self,
        spec: SpecT,
        timestamps: dict[str, datetime | None],
        *,
        item_index: int = 1,
    ) -> AppT:
        """Create the primary application record and any child vouchers/attachments."""

    @staticmethod
    def _set_timestamps(
        instance, created_at: datetime, modified_at: datetime | None = None
    ) -> None:
        """Persist ``created_at``/``modified_at`` bypassing ``auto_now*``."""
        instance.__class__.objects.filter(pk=instance.pk).update(
            created_at=created_at,
            modified_at=modified_at or created_at,
        )

    def _create_note_if_needed(
        self,
        *,
        content_object: YouthApplication | EmployerApplication,
        content: str,
        timestamp: datetime,
    ) -> Note | None:
        """Create an internal handler note when ``content`` is non-empty."""
        if not content:
            return None
        note = NoteFactory(
            content_object=content_object,
            author=self.ctx.handler,
            note_type=NoteType.INTERNAL,
            content=content,
        )
        self._set_timestamps(note, timestamp)
        return note

    def _create_pdf_attachment(
        self,
        *,
        attachment_type: str,
        filename: str,
        timestamp: datetime,
        summer_voucher: EmployerSummerVoucher | None = None,
        youth_application: YouthApplication | None = None,
    ) -> Attachment:
        """Create a minimal PDF attachment via FactoryBoy and align timeline logs."""
        if summer_voucher is not None:
            attachment = PdfAttachmentFactory(
                summer_voucher=summer_voucher,
                attachment_type=attachment_type,
                author=self.ctx.handler,
                attachment_file__filename=filename,
            )
        else:
            attachment = YouthPdfAttachmentFactory(
                youth_application=youth_application,
                attachment_type=attachment_type,
                author=self.ctx.handler,
                attachment_file__filename=filename,
            )
        self._set_timestamps(attachment, timestamp)
        TimelineActivityLog.objects.filter(target_object_id=attachment.pk).update(
            created_at=timestamp, modified_at=timestamp
        )
        return attachment


class YouthApplicationBuilder(
    BaseApplicationBuilder[YouthApplicationSpec, YouthApplication]
):
    """Builds sample ``YouthApplication`` records via their status factories."""

    def _build_timestamps(
        self, spec: YouthApplicationSpec
    ) -> dict[str, datetime | None]:
        base_dt = self.ctx.base_dt
        is_submitted_only = spec.status == YouthApplicationStatus.SUBMITTED.value
        created_dt = (
            timezone.now()
            if is_submitted_only and self.ctx.year == timezone.localdate().year
            else base_dt
        )
        receipt_confirmed_at = (
            None if is_submitted_only else base_dt + timedelta(hours=1)
        )
        additional_info_provided_at = (
            base_dt + timedelta(days=1) if spec.has_additional_info else None
        )
        handled_at = base_dt + timedelta(days=2) if spec.handled else None
        modified_dt = (
            handled_at
            or additional_info_provided_at
            or receipt_confirmed_at
            or created_dt
        )
        return {
            "created_at": created_dt,
            "modified_at": modified_dt,
            "receipt_confirmed_at": receipt_confirmed_at,
            "additional_info_provided_at": additional_info_provided_at,
            "handled_at": handled_at,
        }

    def _create_record(
        self,
        spec: YouthApplicationSpec,
        timestamps: dict[str, datetime | None],
        *,
        item_index: int = 1,
    ) -> YouthApplication:
        kwargs: dict = {
            "first_name": self.ctx.apply_prefix(
                get_faker().first_name(), max_length=128
            ),
            "assignee": self.ctx.handler if spec.assigned else None,
            "handler": self.ctx.handler if spec.handled else None,
            **timestamps,
        }
        if spec.is_non_vtj:
            kwargs["creator"] = self.ctx.handler
            kwargs["non_vtj_birthdate"] = date(self.ctx.year - 16, 5, 15)

        youth_app = spec.factory_cls(**kwargs)
        modified_dt = timestamps["modified_at"]

        if youth_app.has_youth_summer_voucher:
            voucher_ts = timestamps["handled_at"] or modified_dt
            self._set_timestamps(youth_app.youth_summer_voucher, voucher_ts)

        if self.ctx.with_attachments and spec.has_additional_info:
            self._create_pdf_attachment(
                youth_application=youth_app,
                attachment_type=AttachmentType.UNCLASSIFIED.value,
                filename=f"sample-youth-{youth_app.pk}.pdf",
                timestamp=timestamps["additional_info_provided_at"] or modified_dt,
            )

        return youth_app


class EmployerApplicationBuilder(
    BaseApplicationBuilder[EmployerApplicationSpec, EmployerApplication]
):
    """Builds sample ``EmployerApplication`` records via their status factories."""

    def _build_timestamps(
        self, spec: EmployerApplicationSpec
    ) -> dict[str, datetime | None]:
        base_dt = self.ctx.base_dt
        is_draft = spec.status == EmployerApplicationStatus.DRAFT.value
        submitted_at = None if is_draft else base_dt + timedelta(days=1)
        additional_info_provided_at = (
            base_dt + timedelta(days=1, hours=12) if spec.has_additional_info else None
        )
        handled_at = base_dt + timedelta(days=2) if spec.handled else None
        accepted_for_payment_at = base_dt + timedelta(days=3) if spec.approved else None
        invoiced_at = base_dt + timedelta(days=4) if spec.exported else None
        modified_dt = (
            invoiced_at
            or accepted_for_payment_at
            or handled_at
            or additional_info_provided_at
            or submitted_at
            or base_dt
        )
        return {
            "created_at": base_dt,
            "submitted_at": submitted_at,
            "additional_info_provided_at": additional_info_provided_at,
            "handled_at": handled_at,
            "accepted_for_payment_at": accepted_for_payment_at,
            "invoiced_at": invoiced_at,
            "modified_at": modified_dt,
        }

    def _create_record(
        self,
        spec: EmployerApplicationSpec,
        timestamps: dict[str, datetime | None],
        *,
        item_index: int = 1,
    ) -> EmployerApplication:
        target_company = self.ctx.company or self._create_fresh_company(item_index)
        app = spec.factory_cls(
            company=target_company,
            user=self.ctx.employer_user,
            submitted_at=timestamps["submitted_at"],
            additional_info_provided_at=timestamps["additional_info_provided_at"],
            assignee=self.ctx.handler if spec.assigned else None,
            handler=self.ctx.handler if spec.handled else None,
            handled_at=timestamps["handled_at"],
            approver=self.ctx.handler if spec.approved else None,
            accepted_for_payment_at=timestamps["accepted_for_payment_at"],
            vouchers__count=spec.voucher_count,
            vouchers__year=self.ctx.year,
            vouchers__handler=self.ctx.handler,
            vouchers__first_name_prefix=self.ctx.prefix,
            vouchers__invoiced_at=timestamps["invoiced_at"],
        )

        self._align_vouchers(app, spec, timestamps)
        return app

    def _create_fresh_company(self, item_index: int) -> Company:
        base_name = get_faker().company()
        short_id = uuid.uuid4().hex[:6]
        if self.ctx.prefix:
            raw_name = f"{self.ctx.prefix} {base_name} #{item_index}-{short_id}"
        else:
            raw_name = f"{base_name} ({short_id})"
        return CompanyFactory(name=raw_name[:256].strip())

    def _align_vouchers(
        self,
        app: EmployerApplication,
        spec: EmployerApplicationSpec,
        timestamps: dict[str, datetime | None],
    ) -> None:
        """Backdate auto-created vouchers/youth records and attach optional PDFs."""
        base_dt = self.ctx.base_dt
        modified_dt = timestamps["modified_at"]
        youth_handled_dt = base_dt + timedelta(hours=2)
        is_draft = spec.status == EmployerApplicationStatus.DRAFT.value

        for voucher in app.summer_vouchers.select_related(
            "youth_summer_voucher__youth_application"
        ):
            self._set_timestamps(voucher, base_dt, modified_dt)
            if voucher.youth_summer_voucher is not None:
                self._set_timestamps(voucher.youth_summer_voucher, youth_handled_dt)
                youth_app = voucher.youth_summer_voucher.youth_application
                youth_updates = {
                    "created_at": base_dt,
                    "modified_at": youth_handled_dt,
                    "receipt_confirmed_at": base_dt + timedelta(hours=1),
                    "handled_at": youth_handled_dt,
                }
                if youth_app.additional_info_provided_at is not None:
                    youth_updates["additional_info_provided_at"] = base_dt + timedelta(
                        hours=1, minutes=30
                    )
                YouthApplication.objects.filter(pk=youth_app.pk).update(**youth_updates)
            if self.ctx.with_attachments and not is_draft:
                attachment_ts = timestamps["submitted_at"] or modified_dt
                for attachment_type in EMPLOYER_REQUIRED_ATTACHMENT_TYPES:
                    self._create_pdf_attachment(
                        summer_voucher=voucher,
                        attachment_type=attachment_type.value,
                        filename=f"sample-{attachment_type.value}-{voucher.pk}.pdf",
                        timestamp=attachment_ts,
                    )
