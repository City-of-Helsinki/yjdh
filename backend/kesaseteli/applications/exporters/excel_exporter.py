import io
from typing import Iterable, List, Literal, NamedTuple

from django.conf import settings
from django.db.models import QuerySet
from django.http import HttpRequest
from django.shortcuts import reverse
from django.utils import timezone, translation
from django.utils.translation import gettext_lazy as _
from xlsxwriter import Workbook
from xlsxwriter.worksheet import Worksheet

from applications.enums import AdditionalInfoUserReason, ExcelColumns, JobType
from applications.models import EmployerSummerVoucher
from applications.target_groups import get_target_group_class_by_age
from common.utils import get_age, getattr_nested

ExcelFieldType = Literal["int", "str"]


class ExcelField(NamedTuple):
    title: str
    value: str
    model_fields: List[str]
    width: int
    background_color: str
    type: ExcelFieldType = "str"


APPLICATION_LANGUAGE_FIELD_TITLE = _("Hakemuksen kieli")
BANK_ACCOUNT_NUMBER_FIELD_TITLE = _("Tilinumero")
EMPLOYMENT_END_DATE_FIELD_TITLE = _("Työsuhteen päättymispäivämäärä")
EMPLOYMENT_START_DATE_FIELD_TITLE = _("Työsuhteen aloituspäivämäärä")
HIRED_WITHOUT_VOUCHER_ASSESSMENT_FIELD_TITLE = _("Olisitko palkannut?")
ORDER_FIELD_TITLE = _("Järjestys")
RECEIVED_DATE_FIELD_TITLE = _("Saatu pvm")
SALARY_PAID_FIELD_TITLE = _("Maksettu palkka (€)")
SPECIAL_CASE_FIELD_TITLE = _("Erikoistapaus (esim yhdeksäsluokkalainen)")
SUM_FIELD_TITLE = _("Summa (€)")
WORK_HOURS_FIELD_TITLE = _("Työtunnit")
INVOICER_EMAIL_FIELD_TITLE = _("Laskuttajan sähköposti")
INVOICER_NAME_FIELD_TITLE = _("Laskuttajan nimi")
INVOICER_PHONE_NUMBER_FIELD_TITLE = _("Laskuttajan Puhelin")
VOUCHER_NUMBER_FIELD_TITLE = _("Setelin numero")
JOB_TYPE_FIELD_TITLE = _("Työtehtävien pääluokka")
OFFICE_FIELD_TITLE = _("Toimipaikka")
COST_CENTER_FIELD_TITLE = _("Kustannuspaikka")
STATUS_FIELD_TITLE = _("Tila")
REJECTION_REASON_FIELD_TITLE = _("Hylkäyssyy")


def resolve_target_group_and_status(youth_application) -> tuple[str, str]:
    """Resolve the target group display name and calculation status.

    Returns:
        Tuple of (target_group_display_name, calculation_status).
        - target_group_display_name: Finnish display name or "" if unresolvable.
        - calculation_status: One of "annettu", "laskettu", "selvittämätön".
    """
    with translation.override("fi"):
        if not youth_application:
            return "", str(_("selvittämätön"))

        target_group = youth_application.target_group
        if target_group:
            return youth_application.get_target_group_display(), str(_("annettu"))

        reasons = youth_application.additional_info_user_reasons or []
        if AdditionalInfoUserReason.UNDERAGE_OR_OVERAGE.value in reasons:
            return "", str(_("selvittämätön"))

        birthdate = youth_application.birthdate
        if birthdate:
            created_year = (
                youth_application.created_at.year
                if youth_application.created_at
                else timezone.now().year
            )
            age = get_age(birthdate, created_year)
            cls = get_target_group_class_by_age(age)
            if cls:
                return str(cls().name), str(_("laskettu"))

        return "", str(_("selvittämätön"))


# These fields are omitted when exporting the "Reporting" Excel sheet.
# The reporting export should focus on application/voucher content and omit
# handler-specific or detailed company fields.
REMOVABLE_REPORTING_FIELD_TITLES = [
    _("Y-tunnus"),
    _("Yhdyshenkilö"),
    _("Erillinen laskuttaja"),
    INVOICER_NAME_FIELD_TITLE,
    OFFICE_FIELD_TITLE,
    COST_CENTER_FIELD_TITLE,
    _("Raporttiin luokittelu"),
    _("Liite: Työsopimus 1"),
    _("Liite: Työsopimus 2"),
    _("Liite: Työsopimus 3"),
    _("Liite: Työsopimus 4"),
    _("Liite: Työsopimus 5"),
    _("Liite: Palkkalaskelma 1"),
    _("Liite: Palkkalaskelma 2"),
    _("Liite: Palkkalaskelma 3"),
    _("Liite: Palkkalaskelma 4"),
    _("Liite: Palkkalaskelma 5"),
    BANK_ACCOUNT_NUMBER_FIELD_TITLE,
    SUM_FIELD_TITLE,
    _("Tarkastaja etunimi"),
    _("Tarkastaja sukunimi"),
    _("Hyväksyjä etunimi"),
    _("Hyväksyjä sukunimi"),
    STATUS_FIELD_TITLE,
]


# These fields are omitted from the Talpa Excel export to keep the columns minimal
# and focused on robot-required data.
REMOVABLE_TALPA_FIELD_TITLES = [
    _("Henkilötunnus"),
    _("Koulu"),
    _("Kotipostinumero"),
    _("Puhelin"),
    _("Kotikaupunki"),
    _("Työnantaja muoto"),
    _("Yhdyshenkilö"),
    _("Yhdyshenkilön sähköposti"),
    _("Yhdyshenkilön Puhelin"),
    _("Erillinen laskuttaja"),
    INVOICER_NAME_FIELD_TITLE,
    INVOICER_EMAIL_FIELD_TITLE,
    INVOICER_PHONE_NUMBER_FIELD_TITLE,
    OFFICE_FIELD_TITLE,
    COST_CENTER_FIELD_TITLE,
    _("Yrityksen toimiala"),
    _("Työn suorituspaikan postinumero"),
    EMPLOYMENT_START_DATE_FIELD_TITLE,
    EMPLOYMENT_END_DATE_FIELD_TITLE,
    WORK_HOURS_FIELD_TITLE,
    SALARY_PAID_FIELD_TITLE,
    _("Muut edut"),
    _("Raporttiin luokittelu"),
    _("Työtehtävät"),
    HIRED_WITHOUT_VOUCHER_ASSESSMENT_FIELD_TITLE,
    _("Työnantajan kokemus"),
    _("Muuta"),
    JOB_TYPE_FIELD_TITLE,
    STATUS_FIELD_TITLE,
    REJECTION_REASON_FIELD_TITLE,
]

# These fields are omitted when exporting the "Download" Excel sheet.
# The collection of these fields should contain only necessary information
# for the employer
REMOVABLE_DOWNLOAD_FIELD_TITLES = [
    ORDER_FIELD_TITLE,
    APPLICATION_LANGUAGE_FIELD_TITLE,
    _("Henkilötunnus"),
    _("Koulu"),
    _("Kotipostinumero"),
    _("Puhelin"),
    _("Kotikaupunki"),
    "",
    SPECIAL_CASE_FIELD_TITLE,
    _("VTJ-tietojen luovutuskielto (ts. turvakielto)"),
    _("Työnantaja muoto"),
    _("Erillinen laskuttaja"),
    INVOICER_NAME_FIELD_TITLE,
    INVOICER_EMAIL_FIELD_TITLE,
    INVOICER_PHONE_NUMBER_FIELD_TITLE,
    _("Muut edut"),
    _("Yrityksen toimiala"),
    _("Raporttiin luokittelu"),
    _("Työnantajan kokemus"),
    _("Muuta"),
    _("Liite: Työsopimus 1"),
    _("Liite: Työsopimus 2"),
    _("Liite: Työsopimus 3"),
    _("Liite: Työsopimus 4"),
    _("Liite: Työsopimus 5"),
    _("Liite: Palkkalaskelma 1"),
    _("Liite: Palkkalaskelma 2"),
    _("Liite: Palkkalaskelma 3"),
    _("Liite: Palkkalaskelma 4"),
    _("Liite: Palkkalaskelma 5"),
    BANK_ACCOUNT_NUMBER_FIELD_TITLE,
    _("Maksunsaajan nimi"),
    _("Maksunsaajan osoite"),
    _("Pankin SWIFT / BIC koodi"),
    _("Pankin nimi"),
    _("Pankin käyntiosoite"),
    SUM_FIELD_TITLE,
    _("Tarkastaja etunimi"),
    _("Tarkastaja sukunimi"),
    _("Hyväksyjä etunimi"),
    _("Hyväksyjä sukunimi"),
    _("Erikoistapauksen laskentatila"),
    REJECTION_REASON_FIELD_TITLE,
]


# The fields introduced in 2026 (including the calculation status field)
# that should be positioned at the very end of the Talpa Excel columns
# to avoid disrupting Talpa robot processing.
TALPA_END_FIELD_TITLES = [
    _("VTJ-tietojen luovutuskielto (ts. turvakielto)"),
    _("Maksunsaajan nimi"),
    _("Maksunsaajan osoite"),
    _("Pankin SWIFT / BIC koodi"),
    _("Pankin nimi"),
    _("Pankin käyntiosoite"),
    _("Erikoistapauksen laskentatila"),
]

FIELDS = [
    # Field title, field value, field names in summer voucher model, column width,
    # background color
    ExcelField(ORDER_FIELD_TITLE, "", [], 15, "white"),  # Specially handled
    ExcelField(
        RECEIVED_DATE_FIELD_TITLE, "%s", ["submitted_at"], 15, "white"
    ),  # Specially handled
    ExcelField(
        APPLICATION_LANGUAGE_FIELD_TITLE, "%s", ["application__language"], 15, "white"
    ),
    ExcelField(
        VOUCHER_NUMBER_FIELD_TITLE, "%s", ["summer_voucher_serial_number"], 30, "white"
    ),
    ExcelField(
        SPECIAL_CASE_FIELD_TITLE,
        "%s",
        ["target_group"],
        30,
        "white",
    ),
    ExcelField("", "", [], 5, "#7F7F7F"),
    ExcelField(_("Nuoren nimi"), "%s", ["employee_name"], 30, "#DCEDF8"),
    ExcelField(_("Henkilötunnus"), "%s", ["employee_ssn"], 30, "#DCEDF8"),
    ExcelField(_("Koulu"), "%s", ["employee_school"], 30, "#DCEDF8"),
    ExcelField(_("Kotipostinumero"), "%s", ["employee_postcode"], 15, "#DCEDF8"),
    ExcelField(_("Puhelin"), "%s", ["employee_phone_number"], 30, "#DCEDF8"),
    ExcelField(_("Kotikaupunki"), "%s", ["employee_home_city"], 30, "#DCEDF8"),
    ExcelField(
        _("VTJ-tietojen luovutuskielto (ts. turvakielto)"),
        "%s",
        ["is_vtj_data_restricted"],
        30,
        "#DCEDF8",
    ),
    ExcelField("", "", [], 5, "#7F7F7F"),
    ExcelField(
        _("Työnantaja muoto"),
        "%s",
        ["application__company__company_form"],
        15,
        "#E7E3F9",
    ),
    ExcelField(_("Työnantaja"), "%s", ["application__company__name"], 30, "#E7E3F9"),
    ExcelField(
        _("Y-tunnus"), "%s", ["application__company__business_id"], 15, "#E7E3F9"
    ),
    ExcelField(_("Toimipaikka"), "%s", ["application__office"], 15, "#E7E3F9"),
    ExcelField(_("Kustannuspaikka"), "%s", ["application__cost_center"], 15, "#E7E3F9"),
    ExcelField(
        _("Työnantajan lähiosoite"),
        "%s",
        ["application__company__street_address"],
        30,
        "#E7E3F9",
    ),
    ExcelField(
        _("Työnantajan postinumero"),
        "%s",
        ["application__company__postcode"],
        15,
        "#E7E3F9",
    ),
    ExcelField(
        _("Työnantajan kunta"), "%s", ["application__company__city"], 15, "#E7E3F9"
    ),
    ExcelField(
        _("Yhdyshenkilö"), "%s", ["application__contact_person_name"], 30, "#E7E3F9"
    ),
    ExcelField(
        _("Yhdyshenkilön sähköposti"),
        "%s",
        ["application__contact_person_email"],
        30,
        "#E7E3F9",
    ),
    ExcelField(
        _("Yhdyshenkilön Puhelin"),
        "%s",
        ["application__contact_person_phone_number"],
        30,
        "#E7E3F9",
    ),
    ExcelField(
        _("Erillinen laskuttaja"),
        "%s",
        ["application__is_separate_invoicer"],
        30,
        "#E7E3F9",
    ),
    ExcelField(
        INVOICER_NAME_FIELD_TITLE, "%s", ["application__invoicer_name"], 30, "#E7E3F9"
    ),
    ExcelField(
        INVOICER_EMAIL_FIELD_TITLE,
        "%s",
        ["application__invoicer_email"],
        30,
        "#E7E3F9",
    ),
    ExcelField(
        INVOICER_PHONE_NUMBER_FIELD_TITLE,
        "%s",
        ["application__invoicer_phone_number"],
        30,
        "#E7E3F9",
    ),
    ExcelField(
        _("Yrityksen toimiala"), "%s", ["application__company__industry"], 30, "#E7E3F9"
    ),
    ExcelField("", "", [], 5, "#7F7F7F"),
    ExcelField(
        _("Työn suorituspaikan postinumero"),
        "%s",
        ["employment_postcode"],
        15,
        "#F7DAE3",
    ),
    ExcelField(
        EMPLOYMENT_START_DATE_FIELD_TITLE,
        "%s",
        ["employment_start_date"],
        30,
        "#F7DAE3",
    ),
    ExcelField(
        EMPLOYMENT_END_DATE_FIELD_TITLE,
        "%s",
        ["employment_end_date"],
        30,
        "#F7DAE3",
    ),
    ExcelField(WORK_HOURS_FIELD_TITLE, "%s", ["employment_work_hours"], 15, "#F7DAE3"),
    ExcelField(
        SALARY_PAID_FIELD_TITLE, "%s", ["employment_salary_paid"], 15, "#F7DAE3"
    ),
    ExcelField(_("Muut edut"), "", [], 15, "#F7DAE3"),
    ExcelField(_("Raporttiin luokittelu"), "", [], 15, "#F7DAE3"),
    ExcelField(_("Työtehtävät"), "%s", ["employment_description"], 30, "#F7DAE3"),
    ExcelField(
        HIRED_WITHOUT_VOUCHER_ASSESSMENT_FIELD_TITLE,
        "%s",
        ["hired_without_voucher_assessment"],
        15,
        "#F7DAE3",
    ),
    ExcelField(JOB_TYPE_FIELD_TITLE, "%s", ["job_type"], 30, "#F7DAE3"),
    ExcelField(_("Työnantajan kokemus"), "", [], 30, "#F7DAE3"),
    ExcelField(_("Muuta"), "", [], 30, "#F7DAE3"),
    ExcelField(_("Liite: Työsopimus 1"), "%s", ["attachments"], 120, "#F7DAE3"),
    ExcelField(_("Liite: Työsopimus 2"), "%s", ["attachments"], 120, "#F7DAE3"),
    ExcelField(_("Liite: Työsopimus 3"), "%s", ["attachments"], 120, "#F7DAE3"),
    ExcelField(_("Liite: Työsopimus 4"), "%s", ["attachments"], 120, "#F7DAE3"),
    ExcelField(_("Liite: Työsopimus 5"), "%s", ["attachments"], 120, "#F7DAE3"),
    ExcelField(_("Liite: Palkkalaskelma 1"), "%s", ["attachments"], 120, "#F7DAE3"),
    ExcelField(_("Liite: Palkkalaskelma 2"), "%s", ["attachments"], 120, "#F7DAE3"),
    ExcelField(_("Liite: Palkkalaskelma 3"), "%s", ["attachments"], 120, "#F7DAE3"),
    ExcelField(_("Liite: Palkkalaskelma 4"), "%s", ["attachments"], 120, "#F7DAE3"),
    ExcelField(_("Liite: Palkkalaskelma 5"), "%s", ["attachments"], 120, "#F7DAE3"),
    ExcelField(
        BANK_ACCOUNT_NUMBER_FIELD_TITLE,
        "%s",
        ["application__bank_account_number"],
        30,
        "#F7DAE3",
    ),
    ExcelField(
        _("Maksunsaajan nimi"),
        "%s",
        ["application__payee_name"],
        30,
        "#F7DAE3",
    ),
    ExcelField(
        _("Maksunsaajan osoite"),
        "%s",
        ["application__payee_address"],
        30,
        "#F7DAE3",
    ),
    ExcelField(
        _("Pankin SWIFT / BIC koodi"),
        "%s",
        ["application__bank_swift_bic_code"],
        30,
        "#F7DAE3",
    ),
    ExcelField(_("Pankin nimi"), "%s", ["application__bank_name"], 30, "#F7DAE3"),
    ExcelField(
        _("Pankin käyntiosoite"), "%s", ["application__bank_address"], 30, "#F7DAE3"
    ),
    ExcelField(SUM_FIELD_TITLE, "%s", ["value_in_euros"], 15, "#F7DAE3", "int"),
    ExcelField(_("Tarkastaja etunimi"), "", [], 30, "#F7DAE3"),
    ExcelField(_("Tarkastaja sukunimi"), "", [], 30, "#F7DAE3"),
    ExcelField(_("Hyväksyjä etunimi"), "", [], 30, "#F7DAE3"),
    ExcelField(_("Hyväksyjä sukunimi"), "", [], 30, "#F7DAE3"),
    ExcelField(
        _("Erikoistapauksen laskentatila"),
        "%s",
        ["target_group_calculation_status"],
        30,
        "white",
    ),
    ExcelField(STATUS_FIELD_TITLE, "%s", ["status"], 30, "#F7DAE3"),
    ExcelField(
        REJECTION_REASON_FIELD_TITLE,
        "%s",
        ["application__rejection_reason"],
        30,
        "#F7DAE3",
    ),
]


def get_reporting_columns():
    return [
        field for field in FIELDS if field.title not in REMOVABLE_REPORTING_FIELD_TITLES
    ]


def get_talpa_columns():
    """
    Get columns for the Talpa Excel export.

    This function filters the main FIELDS list by excluding fields present in
    REMOVABLE_TALPA_FIELD_TITLES. Additionally:
    - normal_fields: The baseline Talpa columns.
    - end_fields (TALPA_END_FIELD_TITLES): The new columns introduced in 2026 (including
      the target group status calculation column), which are positioned at the very end
      of the sheet to avoid disrupting Talpa robot processing.
    - If settings.EXCLUDE_2026_EXCEL_FIELDS is True, the 2026 end_fields are
      omitted entirely, returning only normal_fields.
    """
    normal_fields = [
        field
        for field in FIELDS
        if field.title not in REMOVABLE_TALPA_FIELD_TITLES
        and field.title not in TALPA_END_FIELD_TITLES
    ]
    if getattr(settings, "EXCLUDE_2026_EXCEL_FIELDS", True):
        return normal_fields
    end_fields = [field for field in FIELDS if field.title in TALPA_END_FIELD_TITLES]
    return normal_fields + end_fields


def get_download_columns():
    """
    Get columns for the Talpa Excel export.

    This function filters the main FIELDS list by excluding fields present in
    REMOVABLE_DOWNLOAD_FIELD_TITLES. Additionally:

    """
    return [
        field for field in FIELDS if field.title not in REMOVABLE_DOWNLOAD_FIELD_TITLES
    ]


def get_exportable_fields(columns: ExcelColumns):
    return {
        ExcelColumns.REPORTING.value: get_reporting_columns,
        ExcelColumns.TALPA.value: get_talpa_columns,
        ExcelColumns.DOWNLOAD.value: get_download_columns,
    }[columns]()


def get_xlsx_filename(columns: ExcelColumns) -> str:
    """
    Get the name of the excel file.

    Example filename:
    talpa-kesasetelihakemukset_2021-01-01_23-59-59.xlsx
    """
    local_datetime_now_as_str = timezone.localtime(timezone.now()).strftime(
        "%Y-%m-%d_%H-%M-%S"
    )
    filename = f"{columns}-kesasetelihakemukset_{local_datetime_now_as_str}.xlsx"
    return filename


def set_header_and_formatting(
    wb: Workbook, ws: Worksheet, column: int, field: ExcelField, header_format
):
    ws.write(0, column, str(_(field.title)), header_format)

    cell_format = wb.add_format()
    cell_format.set_border(1)
    cell_format.set_bg_color(field.background_color)
    ws.set_column(column, column, field.width, cell_format)


def get_attachment_uri(
    summer_voucher: EmployerSummerVoucher,
    field: ExcelField,
    value,
    request: HttpRequest,
):
    field_name = field.title
    attachment_number = int(field_name.split(" ")[-1])
    attachment_type = field_name.split(" ")[1]

    if attachment_type == "Työsopimus":
        attachment_type = "employment_contract"
    elif attachment_type == "Palkkalaskelma":
        attachment_type = "payslip"

    # Get attachment of type `attachment_type` and use the OFFSET and LIMIT to get only
    # the n'th entry
    # where n is `attachment_number`.
    attachment = (
        value.filter(attachment_type=attachment_type)
        .order_by("created_at")[attachment_number - 1 : attachment_number]  # noqa
        .first()
    )
    if not attachment:
        return ""

    path = reverse(
        "v1:employersummervoucher-handle-attachment",
        kwargs={"pk": summer_voucher.id, "attachment_pk": attachment.id},
    )
    return request.build_absolute_uri(path)


def handle_special_cases(
    value,
    attr_str,
    summer_voucher: EmployerSummerVoucher,
    field: ExcelField,
    request: HttpRequest,
):
    if isinstance(value, bool):
        value = str(_("Kyllä")) if value else str(_("Ei"))
    elif attr_str == "attachments":
        value = get_attachment_uri(summer_voucher, field, value, request)
    elif "application__invoicer" in attr_str and getattr(
        summer_voucher, "application", None
    ):
        value = value if summer_voucher.application.is_separate_invoicer else ""
    elif attr_str == "target_group":
        if not value:
            youth_app = (
                summer_voucher.youth_summer_voucher.youth_application
                if getattr(summer_voucher, "youth_summer_voucher", None)
                else None
            )
            value = resolve_target_group_and_status(youth_app)[0]
    elif attr_str == "target_group_calculation_status":
        youth_app = (
            summer_voucher.youth_summer_voucher.youth_application
            if getattr(summer_voucher, "youth_summer_voucher", None)
            else None
        )
        value = resolve_target_group_and_status(youth_app)[1]
    elif attr_str == "job_type":
        if value:
            try:
                value = str(JobType(value).label)
            except ValueError:
                pass  # keep raw value if unknown
    elif attr_str == "application__rejection_reason":
        value = value or ""
    return value


def generate_data_row(
    summer_voucher: EmployerSummerVoucher,
    fields: List[ExcelField],
    request: HttpRequest,
    is_template: bool = False,
) -> list:
    result = []
    for field in fields:
        if field.title == ORDER_FIELD_TITLE:
            cell_value = summer_voucher.row_number
        elif field.title == RECEIVED_DATE_FIELD_TITLE:
            submitted_at = getattr(summer_voucher, "submitted_at", None)
            cell_value = (
                submitted_at.astimezone().strftime("%d/%m/%Y") if submitted_at else ""
            )
        else:
            attr_names = field.model_fields
            values = []
            for attr_str in attr_names:
                value = getattr_nested(summer_voucher, attr_str.split("__"))
                value = handle_special_cases(
                    value, attr_str, summer_voucher, field, request
                )
                values.append(value)

            cell_value = field.value % tuple(values)
            if field.type == "int" and cell_value.isdigit():
                cell_value = int(cell_value)

        if is_template and cell_value in [None, ""]:
            # Place a placeholder for xlsx-streaming package to infer cell type from
            if field.type == "int":
                cell_value = 0  # Integer placeholder
            else:
                cell_value = "placeholder value"  # String placeholder

        result.append(cell_value)

    return result


def generate_data_rows(
    summer_vouchers: Iterable[EmployerSummerVoucher],
    fields: List[ExcelField],
    request: HttpRequest,
    is_template: bool = False,
):
    return (
        generate_data_row(summer_voucher, fields, request, is_template)
        for summer_voucher in summer_vouchers
    )


def write_data_row(
    ws: Worksheet,
    row_number: int,
    summer_voucher: EmployerSummerVoucher,
    fields: List[ExcelField],
    request: HttpRequest,
    is_template: bool = False,
):
    data_row = generate_data_row(summer_voucher, fields, request, is_template)
    for column_number, cell_value in enumerate(data_row):
        ws.write(row_number, column_number, cell_value)


def populate_workbook(
    wb: Workbook,
    summer_vouchers: QuerySet[EmployerSummerVoucher],
    columns: ExcelColumns,
    request: HttpRequest,
    is_template: bool = False,
):
    """
    Fill the workbook with information from the summer vouchers queryset.

    Field names and values are fetched from the FIELDS tuple.
    """
    ws = wb.add_worksheet(name=str(_("Setelit")))
    wrapped_cell_format = wb.add_format()
    wrapped_cell_format.set_text_wrap()

    header_format = wb.add_format({"bold": True})
    exportable_fields = get_exportable_fields(columns)
    for column, field in enumerate(exportable_fields):
        set_header_and_formatting(wb, ws, column, field, header_format)
    for row_number, summer_voucher in enumerate(summer_vouchers, 1):
        write_data_row(
            ws, row_number, summer_voucher, exportable_fields, request, is_template
        )
    wb.close()


def generate_xlsx_template(
    summer_vouchers: QuerySet[EmployerSummerVoucher],
    columns: ExcelColumns,
    request: HttpRequest,
):
    output = io.BytesIO()
    wb = Workbook(output)
    # Use the first row in the queryset to generate the .xlsx template for the
    # xlsx-streaming package which uses the template for determining column names and
    # types (supports at least boolean, integer and string types) in Excel output
    populate_workbook(wb, summer_vouchers[0:1], columns, request, is_template=True)
    return output
