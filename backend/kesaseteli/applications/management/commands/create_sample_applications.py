"""Django management command for generating sample Kesäseteli applications.

Thin CLI wrapper around ``applications.sample_data`` handling argument
validation, safety guards (``DEBUG`` + disabled/mocked VTJ), user/company
lookup, and summary output.
"""

import uuid

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db.models import Q
from django.utils import timezone

from applications.models import (
    EmployerApplication,
    SummerVoucherConfiguration,
    YouthApplication,
)
from applications.sample_data import (
    EMPLOYER_SCENARIO_KEYS,
    EmployerApplicationBuilder,
    EmployerApplicationSpec,
    ensure_summer_voucher_configuration,
    MIN_CONFIGURATION_YEAR,
    PRESETS,
    resolve_base_datetime,
    SampleDataContext,
    SCENARIO_SPECS,
    ScenarioSpec,
    YOUTH_SCENARIO_KEYS,
    YouthApplicationBuilder,
    YouthApplicationSpec,
)
from companies.models import Company
from shared.common.tests.factories import StaffSuperuserFactory, UserFactory

User = get_user_model()


class Command(BaseCommand):
    help = (
        "Create sample youth and employer applications in various workflow states "
        "using FactoryBoy. Intended strictly for local/dev/test/staging environments "
        "(never production). Requires NEXT_PUBLIC_DISABLE_VTJ=True or "
        "NEXT_PUBLIC_MOCK_FLAG=True so generated SSNs are never sent to live VTJ. "
        "Pass --preset <name> or --scenarios <key ...> to select what to create, "
        "or --list to see options."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--preset",
            type=str,
            choices=list(PRESETS.keys()),
            default=None,
            help="Named bundle of sample application scenarios to create.",
        )
        parser.add_argument(
            "--scenarios",
            nargs="+",
            choices=list(SCENARIO_SPECS.keys()),
            default=None,
            help="One or more individual scenario keys to create.",
        )
        parser.add_argument(
            "--list",
            action="store_true",
            default=False,
            dest="list_options",
            help="List available presets and scenario keys without creating anything.",
        )
        parser.add_argument(
            "--count",
            type=int,
            default=1,
            help="Number of applications to create per selected scenario (default: 1).",
        )
        parser.add_argument(
            "--year",
            type=int,
            default=timezone.localdate().year,
            help=(
                "Target year for timestamps, employment dates, and "
                "SummerVoucherConfiguration (default: current year)."
            ),
        )
        parser.add_argument(
            "--prefix",
            type=str,
            default="",
            help=(
                "Optional prefix prepended to created applicant first names and "
                "fresh company names."
            ),
        )
        parser.add_argument(
            "--business-id",
            type=str,
            default=None,
            help=(
                "Attach generated employer applications to an existing Company "
                "with this business_id (e.g. to view them in Employer UI)."
            ),
        )
        parser.add_argument(
            "--handler-username",
            type=str,
            default=None,
            help=(
                "Username of an existing active handler user (staff or superuser) "
                "to use for assignee/handler/approver and note author."
            ),
        )
        parser.add_argument(
            "--with-attachments",
            action="store_true",
            default=False,
            help=(
                "Also create dummy PDF Attachment files on non-draft employer "
                "vouchers and youth additional-info scenarios."
            ),
        )
        parser.add_argument(
            "--force",
            action="store_true",
            default=False,
            help="Allow running when settings.DEBUG is False.",
        )

    def handle(self, *args, **options):
        if options["list_options"]:
            self._print_available_options()
            return

        selected_specs = self._resolve_selected_specs(
            options["preset"], options["scenarios"]
        )
        self._validate_options(options)

        year = options["year"]
        company = self._resolve_company(options["business_id"])
        handler = self._resolve_handler(options["handler_username"])
        employer_user = self._resolve_employer_user_if_needed(selected_specs)
        config, config_created = ensure_summer_voucher_configuration(year)

        self._log_run_context(config, config_created, handler, company)

        ctx = SampleDataContext(
            year=year,
            base_dt=resolve_base_datetime(year),
            prefix=options["prefix"].strip(),
            handler=handler,
            employer_user=employer_user,
            company=company,
            with_attachments=options["with_attachments"],
        )
        youth_builder = YouthApplicationBuilder(ctx)
        employer_builder = EmployerApplicationBuilder(ctx)

        created_items: list[
            tuple[ScenarioSpec, YouthApplication | EmployerApplication]
        ] = []
        for spec in selected_specs:
            for item_index in range(1, options["count"] + 1):
                if isinstance(spec, YouthApplicationSpec):
                    created = youth_builder.create(spec)
                else:
                    created = employer_builder.create(spec, item_index=item_index)
                created_items.append((spec, created))

        self._print_summary(created_items)

    def _validate_options(self, options: dict) -> None:
        """Enforce non-production, VTJ-disabled/mocked, and argument bounds guards."""
        if not settings.DEBUG and not options["force"]:
            raise CommandError(
                "Refusing to create sample applications when settings.DEBUG is False. "
                "Pass --force to override (never run this in production)."
            )

        if not (settings.NEXT_PUBLIC_DISABLE_VTJ or settings.NEXT_PUBLIC_MOCK_FLAG):
            raise CommandError(
                "Refusing to create sample applications while live VTJ is enabled. "
                "Set NEXT_PUBLIC_DISABLE_VTJ=True or NEXT_PUBLIC_MOCK_FLAG=True "
                "before running this command."
            )

        if options["count"] < 1:
            raise CommandError("--count must be at least 1.")

        if options["year"] < MIN_CONFIGURATION_YEAR:
            raise CommandError(f"--year must be {MIN_CONFIGURATION_YEAR} or later.")

    def _resolve_selected_specs(
        self, preset: str | None, scenarios: list[str] | None
    ) -> list[ScenarioSpec]:
        """Resolve and deduplicate specs from ``--preset`` and ``--scenarios``."""
        if not preset and not scenarios:
            raise CommandError(
                "Nothing to create. Pass --preset <name> or --scenarios <key ...>, "
                "or pass --list to see available options."
            )

        keys: list[str] = []
        if preset:
            keys.extend(PRESETS[preset])
        if scenarios:
            keys.extend(scenarios)

        deduplicated_keys = list(dict.fromkeys(keys))
        return [SCENARIO_SPECS[key] for key in deduplicated_keys]

    def _resolve_company(self, business_id: str | None) -> Company | None:
        if not business_id:
            return None
        company = Company.objects.filter(business_id=business_id).first()
        if company is None:
            raise CommandError(
                f"Company with business_id '{business_id}' was not found."
            )
        return company

    def _resolve_handler(self, handler_username: str | None):
        """Return an active staff/superuser account, creating a fallback if needed."""
        active_handlers = User.objects.filter(
            Q(is_staff=True) | Q(is_superuser=True),
            is_active=True,
        )
        if handler_username:
            handler = active_handlers.filter(username=handler_username).first()
            if handler is None:
                raise CommandError(
                    f"Active handler user with username '{handler_username}' "
                    "was not found (must have is_active=True and is_staff or "
                    "is_superuser)."
                )
            return handler

        existing_handler = active_handlers.order_by("pk").first()
        if existing_handler is not None:
            return existing_handler

        username = "sample_handler"
        if User.objects.filter(username=username).exists():
            username = f"sample_handler_{uuid.uuid4().hex[:6]}"
        return StaffSuperuserFactory(
            username=username,
            first_name="Sample",
            last_name="Handler",
        )

    def _resolve_employer_user_if_needed(self, selected_specs: list[ScenarioSpec]):
        """Reuse or create a shared ``sample_employer`` user for employer scenarios."""
        if not any(isinstance(s, EmployerApplicationSpec) for s in selected_specs):
            return None
        existing_user = User.objects.filter(username="sample_employer").first()
        if existing_user is not None:
            return existing_user
        return UserFactory(
            username="sample_employer",
            first_name="Sample",
            last_name="Employer",
        )

    def _log_run_context(
        self,
        config: SummerVoucherConfiguration,
        config_created: bool,
        handler,
        company: Company | None,
    ) -> None:
        action = "Created" if config_created else "Using existing"
        self.stdout.write(
            f"{action} SummerVoucherConfiguration for year {config.year}."
        )
        self.stdout.write(f"Using handler user: {handler.username} (id={handler.pk})")
        if company is not None:
            self.stdout.write(f"Using company: {company.name} ({company.business_id})")

    def _print_available_options(self) -> None:
        self.stdout.write("Available presets (--preset):")
        for preset_name, keys in PRESETS.items():
            self.stdout.write(f"  - {preset_name} ({len(keys)}): {', '.join(keys)}")

        self.stdout.write("\nAvailable youth scenarios (--scenarios):")
        for key in YOUTH_SCENARIO_KEYS:
            spec = SCENARIO_SPECS[key]
            self.stdout.write(f"  - {spec.key}: {spec.summary}")

        self.stdout.write("\nAvailable employer scenarios (--scenarios):")
        for key in EMPLOYER_SCENARIO_KEYS:
            spec = SCENARIO_SPECS[key]
            self.stdout.write(f"  - {spec.key}: {spec.summary}")

    def _print_summary(
        self,
        created_items: list[
            tuple[ScenarioSpec, YouthApplication | EmployerApplication]
        ],
    ) -> None:
        self.stdout.write(
            self.style.SUCCESS(f"\nCreated {len(created_items)} application(s):")
        )
        for spec, item in created_items:
            if isinstance(item, YouthApplication):
                voucher_info = (
                    f", voucher={item.youth_summer_voucher.user_showable_serial_number}"
                    if item.has_youth_summer_voucher
                    else ""
                )
                self.stdout.write(
                    f"  - [{spec.key}] YouthApplication {item.pk} "
                    f"(status={item.status}, name={item.first_name} {item.last_name}"
                    f"{voucher_info}, notes={item.notes.count()}, "
                    f"attachments={item.attachments.count()})"
                )
            else:
                vouchers = list(item.summer_vouchers.order_by("ordering"))
                serials = [
                    v.youth_summer_voucher.user_showable_serial_number
                    for v in vouchers
                    if v.youth_summer_voucher
                ]
                attachment_count = sum(v.attachments.count() for v in vouchers)
                self.stdout.write(
                    f"  - [{spec.key}] EmployerApplication {item.pk} "
                    f"(status={item.status}, company={item.company.name}, "
                    f"vouchers={len(vouchers)} [{', '.join(serials)}], "
                    f"notes={item.notes.count()}, attachments={attachment_count})"
                )
