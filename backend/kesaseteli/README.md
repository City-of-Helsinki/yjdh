<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->
**Table of Contents**

- [Development without Docker](#development-without-docker)
  - [Installing Python requirements](#installing-python-requirements)
  - [Database](#database)
  - [Daily running](#daily-running)
  - [Updating translations](#updating-translations)
- [Keeping Python requirements up to date](#keeping-python-requirements-up-to-date)
- [Code format](#code-format)
- [Storages](#storages)
- [Authentication Methods Overview](#authentication-methods-overview)
  - [Authentication by User Interface](#authentication-by-user-interface)
  - [Detailed Environment Logic](#detailed-environment-logic)
    - [Youth UI](#youth-ui)
    - [Employer UI](#employer-ui)
    - [Handler UI](#handler-ui)
    - [Mock Mode & Local Development Login](#mock-mode--local-development-login)
  - [Authentication Matrix](#authentication-matrix)
- [Environment Variables](#environment-variables)
- [Audit Logging](#audit-logging)
  - [Request Correlation & Structured Logging (`django-logger-extra`)](#request-correlation--structured-logging-django-logger-extra)
- [Documentation](#documentation)
  - [Handler Timeline](#handler-timeline)
  - [API Documentation](#api-documentation)
  - [Talpa Integration](#talpa-integration)
  - [Reporting Integration](#reporting-integration)
  - [Summer Voucher Configuration](#summer-voucher-configuration)
  - [Management Commands](#management-commands)
    - [Create Summer Voucher Configuration](#create-summer-voucher-configuration)
    - [Ensure Talpa Export Test Applications](#ensure-talpa-export-test-applications)
    - [Create Sample Applications](#create-sample-applications)

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

## Development without Docker

Prerequisites:

* PostgreSQL 17
* Python 3.12
* `xmlsec1` (required by SAML authentication; on macOS install it with
  `brew install libxmlsec1`)
* [uv](https://docs.astral.sh/uv/getting-started/installation/) 0.12.13 or newer

### Installing Python requirements

Run commands from `backend/kesaseteli`. This backend has its own `pyproject.toml`,
`uv.lock`, and `.venv`, independent of Benefit.

* Run `uv sync --locked` to install application and development dependencies into `.venv`.
* The shared backend at `../shared` is installed in editable mode automatically.

**Note on Database Drivers:** This project uses `psycopg` (v3) with the `[binary]` extension. This handles the PostgreSQL client library (`libpq`) requirements automatically for most platforms, including macOS (even with architecture mismatches), Windows, and Linux. No manual installation of `libpq` is usually required.

### Database

To setup a database compatible with default database settings:

Create user and database

    sudo -u postgres createuser -P -R -S kesaseteli  # use password `kesaseteli`
    sudo -u postgres createdb -O kesaseteli kesaseteli

Allow user to create test database

    sudo -u postgres psql -c "ALTER USER kesaseteli CREATEDB;"

### Daily running

* Create `.env.kesaseteli-backend` file: `touch .env.kesaseteli-backend`. An example can be found from monorepo root directory in `.env.kesaseteli-backend.example`. The file may be stored in either `backend/kesaseteli` or the monorepo root.
    * **NOTE:** The app directory is checked first, followed by the monorepo root. You can also use a symlink to the env file.
    * **INFO:** If you want to run only the database from a Docker container, remember to configure `DATABASE_URL` so that it points to the database (e.g. `DATABASE_URL=postgresql://postgres:postgres@localhost:5432/kesaseteli`).
* Set the `DEBUG` environment variable to `1`.
* Run `uv run manage.py migrate`
* Run `uv run manage.py compilemessages --ignore .venv`
* Run `uv run manage.py ensure_email_templates` (populates email templates)
* Run `uv run manage.py setup_admin_permissions` (sets up admin permissions)
* Run `uv run manage.py runserver 0:8000`

The project is now running at [localhost:8000](https://localhost:8000)

**INFO:** Test data for development purposes can be generated with factories that are also used in tests.

### Updating translations

In `backend/kesaseteli/`:
* Run `uv run manage.py makemessages --ignore .venv --no-location -l fi -l sv -l en`
* Run `uv run manage.py compilemessages --ignore .venv`

## Keeping Python requirements up to date

Run these commands from `backend/kesaseteli`:

- Add an application dependency: `uv add <package>`.
- Add a development dependency: `uv add --dev <package>`.
- Add a production-only dependency: `uv add --group prod <package>`.
- Update one dependency: `uv lock --upgrade-package <package>`.
- Update all dependencies: `uv lock --upgrade`.
- After editing `pyproject.toml` manually, run `uv lock`.
- Install the locked application and development dependencies: `uv sync --locked`.

Commit both `pyproject.toml` and `uv.lock` when dependencies change. The
`exclude-newer = "P3D"` setting excludes releases uploaded in the last three days.
Production images use `uv sync --locked --no-dev --group prod`.

Run Python commands through `uv run`, for example `uv run pytest` or
`uv run manage.py shell_plus`. No virtual environment activation is needed.

## Code format

This project uses [Ruff](https://docs.astral.sh/ruff/) for code formatting and quality checking.
The pre-commit hooks install their own pinned Ruff version. To use Ruff without
the hooks, install it separately with `uv tool install ruff`.

Basic `ruff` commands:

* lint: `ruff check`
* apply safe lint fixes: `ruff check --fix`
* check formatting: `ruff format --check`
* format: `ruff format`

[`pre-commit`](https://pre-commit.com/) can be used to install and
run all the formatting tools as git hooks automatically before a
commit.

Run `uv run pre-commit run --all-files` to execute the hooks manually. See the
[repository hook setup](../../.husky/README.md#setup) to enable them on commits.

## Storages

This project uses
[`django-storages`](https://github.com/jschneier/django-storages)
for blob storage handling. Production & staging use
[Azure blob storage](https://github.com/jschneier/django-storages/blob/1.14.6/storages/backends/azure_storage.py)
by setting the `DEFAULT_FILE_STORAGE` env variable to
`"storages.backends.azure_storage.AzureStorage"`. The following
settings are to be [used](https://github.com/jschneier/django-storages/blob/1.14.6/storages/backends/azure_storage.py#L136-L174)
by Azure blob storage:

- `AZURE_ACCOUNT_NAME` ← `AZURE_BLOB_STORAGE_NAME` in DevOps config map
- `AZURE_CONTAINER` ← `AZURE_BLOB_STORAGE_CONTAINER` in DevOps config map
- `AZURE_SAS_TOKEN` ← `AZURE_BLOB_STORAGE_SAS_TOKEN` env variable ← `AZURE-BLOB-STORAGE-SAS-TOKEN` keyvault secret

## Authentication Methods Overview

This section outlines the authentication mechanisms used across the three user interfaces and five environment types (Review, Dev, Test, Stage, and Production).

### Authentication by User Interface

| UI Name | Target Audience | Auth Method | Notes |
| :--- | :--- | :--- | :--- |
| **Youth** | Individual Applicants | **None** | Relies on backend SSN/VTJ validation. |
| **Employer** | Business Users | **Suomi.fi / OIDC** | SAML, except in review env, where it's OpenID Connect. |
| **Handler** | Internal Staff | **ADFS** | Authenticates via ADFS through the API. |

### Detailed Environment Logic

#### Youth UI
The Youth UI does not implement a login flow. To ensure data integrity:
* Applications are sent to the API.
* The API validates the Social Security Number (SSN).
* Personal data is fetched from **VTJ** (Population Information System).

#### Employer UI
Authentication for employers depends on the environment configuration, primarily managed by the `NEXT_PUBLIC_ENABLE_SUOMIFI` variable.

* **Standard Environments (Dev, Test, Stage, Production):**
    * `NEXT_PUBLIC_ENABLE_SUOMIFI=true`
    * Authenticates via **Suomi.fi** through the API's **SAML** endpoint.
    * **Certificate Requirements:** `SUOMIFI_CERT` and `SUOMIFI_KEY` environment variables are required.
* **Review Environments (Pull Requests):**
    * `NEXT_PUBLIC_ENABLE_SUOMIFI=false`
    * Uses `HelsinkiOIDCAuthenticationBackend`.
    * **OIDC Provider:** `https://tunnistus.test.hel.ninja/auth/realms/helsinki-tunnistus`
    * **Note:** This configuration is used because Review environments require dynamic URLs, which are difficult to manage with Suomi.fi's static SAML requirements. It also facilitates easier automated browser testing.

#### Handler UI
The Handler UI uses **ADFS** (Active Directory Federation Services) for all environments. The authentication is brokered through the API.
See [Staff Admin Permissions](staff_admin_permissions/README.md) for details on how ADFS groups map to Django admin permissions.

#### Mock Mode & Local Development Login
When `NEXT_PUBLIC_MOCK_FLAG=true` (typically in local development):
*   **Employer UI**: Bypasses Suomi.fi/OIDC and uses a simulated login.
*   **Youth UI**: Skips VTJ queries and uses mock data; emails use Django's console email backend.
*   **Handler UI & Django Admin**: **Never** mocked or bypassed by `NEXT_PUBLIC_MOCK_FLAG`. `/oauth2/callback` always runs real Azure ADFS (`HelsinkiOAuth2CallbackView`), and `HandlerPermission` / `ApproverPermission` always enforce active staff/superuser/ADFS group roles.
*   **Local Handler UI Login (`ENABLE_LOCAL_DEV_LOGIN`)**: For offline local development without Azure ADFS credentials, setting `ENABLE_LOCAL_DEV_LOGIN=1` alongside `DEBUG=1`, `PASSWORD_LOGIN_DISABLED=0`, and a non-SMTP `EMAIL_BACKEND` enables an interactive Django username/password login form at `/oauth2/login/` (and local session logout at `/oauth2/logout/`) using local Django users (such as the local superuser created by `CREATE_SUPERUSER=1`). Startup raises `ImproperlyConfigured` if `ENABLE_LOCAL_DEV_LOGIN=1` is combined with `DEBUG=0`, `PASSWORD_LOGIN_DISABLED=1`, or `EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend`.

### Authentication Matrix

| Environment | Youth | Employer Auth Method | Handler Auth |
| :--- | :--- | :--- | :--- |
| **Review (PR)** | Open | **Helsinki OIDC** | ADFS |
| **Dev** | Open | **Suomi.fi (SAML)** | ADFS |
| **Test** | Open | **Suomi.fi (SAML)** | ADFS |
| **Stage** | Open | **Suomi.fi (SAML)** | ADFS |
| **Production** | Open | **Suomi.fi (SAML)** | ADFS |


## Environment Variables

| Variable | Description |
| :--- | :--- |
| `PASSWORD_LOGIN_DISABLED` | A boolean value. If set to True, disables username/password login in the admin site. Default is False. |
| `ENABLE_LOCAL_DEV_LOGIN` | A boolean value. Local development ONLY: enables interactive Django password login/logout at `/oauth2/login/` and `/oauth2/logout/`. Requires `DEBUG=True`, `PASSWORD_LOGIN_DISABLED=False`, and a non-SMTP `EMAIL_BACKEND` (raises `ImproperlyConfigured` on startup otherwise). Default is False. |
| `ENABLE_BROWSER_TESTS_JWT_AUTH` | A boolean value. Enables the shared-secret HS256 JWT session-exchange endpoint (`POST /test-auth/jwt-login/`) for automated Playwright E2E tests in local and PR Review environments. Requires `BROWSER_TESTS_JWT_SIGN_SECRET` (>= 32 chars) and a non-SMTP `EMAIL_BACKEND` (raises `ImproperlyConfigured` on startup otherwise). Default is False (endpoint unmounted). |
| `BROWSER_TESTS_JWT_SIGN_SECRET` | Server-only HS256 shared secret (>= 32 chars) used by `POST /test-auth/jwt-login/` when `ENABLE_BROWSER_TESTS_JWT_AUTH=True`. Never expose via `NEXT_PUBLIC_*` or enable in Test/Stage/Production. Default is empty. |
| `EMAIL_BACKEND` | Optional Django email backend override. Defaults to `console.EmailBackend` when `NEXT_PUBLIC_MOCK_FLAG=True`, otherwise `smtp.EmailBackend`. Set to `django.core.mail.backends.console.EmailBackend` in PR Review environments using `ENABLE_BROWSER_TESTS_JWT_AUTH=True` with `NEXT_PUBLIC_MOCK_FLAG=False`. |
| `NEXT_PUBLIC_MOCK_FLAG` | A boolean value. If set to True, mocks non-ADFS integrations (VTJ test cases, console email backend, mock company data, Youth activation shortcut, and OIDC employer mock). Does **not** mock ADFS login or bypass handler/approver permissions. Default is False. |
| `NEXT_PUBLIC_DISABLE_VTJ` | A boolean value. If set to True, VTJ client usage is disabled. Default is False. |
| `CREATE_SUMMERVOUCHER_CONFIGURATION_CURRENT_YEAR` | A boolean value. If set to True, creates a new `SummerVoucherConfiguration` for the current year. Default is False. |
| `CREATE_SUMMERVOUCHER_CONFIGURATION_2026` | A boolean value. If set to True, creates a new `SummerVoucherConfiguration` for the year 2026. Default is False. |
| `ADFS_APPROVER_GROUP_UUIDS` | A comma-separated list of UUIDs of the ADFS groups whose active members are approvers in Kesäseteli handler UI (e.g. they may approve employer applications for payment). |
| `APPROVER_BULK_SIZE_LIMIT` | How many employer applications can the approver at maximum handle in bulk at a time? Used to limit potential for denial of service attack. |
| `AD_ADMIN_GROUP_NAME` | The name of the AD group that maps to Django admin permissions. Default is None (feature disabled). |
| `ENABLE_AUTH_LOGGING` | A boolean value. If set to True, enables DVV compliance logging for Suomi.fi login/logout, mandate (eAuthorization), and VTJ query events. Default is False. |
| `TALPA_WEBHOOK_API_KEY` | API key for the Talpa integration endpoints (`/v1/talpa/export/` and `/v1/talpa/webhook/`). When set, both endpoints accept an `X-Api-Key: <key>` header. Must be at least 32 characters. Required when Talpa integration is active. |
| `TALPA_ROBOT_AUTH_CREDENTIAL` | HTTP Basic Auth fallback for the Talpa integration endpoints. Store as `username:password` (plain text). Both endpoints accept `Authorization: Basic <base64(username:password)>` when this is configured. Used when Talpa cannot send a custom header. |
| `REPORTING_EXPORT_API_KEY` | API key for the employer summer voucher reporting export endpoint (`/v1/reporting/employer-summer-vouchers/`). Must be at least 32 characters. Required when reporting integration is active. |
| `YOUTH_EXPORT_API_KEY` | API key for the youth application export endpoint (`/v1/reporting/youth-applications/`). Must be at least 32 characters. Required when youth application export integration is active. |
| `ANONYMOUS_REPORTING_EXPORT_API_KEY` | API key for the anonymous employer summer voucher reporting export endpoint (`/v1/reporting/employer-summer-vouchers/anonymous/`). Must be at least 32 characters. Required when anonymous reporting integration is active. |
| `ANONYMOUS_YOUTH_EXPORT_API_KEY` | API key for the anonymous youth application export endpoint (`/v1/reporting/youth-applications/anonymous/`). Must be at least 32 characters. Required when anonymous youth application export integration is active. |
| `LOAD_HANDLER_MESSAGE_TEMPLATES` | If set to `1`, missing handler message templates are created during startup (existing templates are not overwritten). |

## Audit Logging

Kesäseteli is the only YJDH backend that uses
[`django-auditlog`](https://github.com/jazzband/django-auditlog) and
[`django-auditlog-extra`](https://github.com/City-of-Helsinki/django-auditlog-extra)
(a City of Helsinki wrapper that fixes issues and adds helpers for the Helsinki
context).

`django-auditlog` automatically records every create, update, and delete event
on registered models to the `auditlog_logentry` table. Configuration lives in
[`kesaseteli/auditlog_settings.py`](kesaseteli/auditlog_settings.py):

- `AUDITLOG_INCLUDE_ALL_MODELS = True` — all models are tracked by default.
- `AUDITLOG_EXCLUDE_TRACKING_MODELS` — models explicitly opted out (internal
  Django/auditlog tables, session data, etc.).
- `AUDITLOG_INCLUDE_TRACKING_MODELS` — models with field-level exclusions (e.g.
  VTJ JSON fields are stripped from `YouthApplication` entries to reduce
  personal data volume in the log).

`django-auditlog-extra` adds:

- `AuditLogConfigurationHelper` — called in `KesaseteliProjectConfig.ready()`
  to raise an error on startup if any model is neither explicitly included nor
  excluded, preventing accidental gaps in coverage.
- `AuditlogAdminViewAccessLogMixin` — logs admin view access for `User` and
  `Group` admin classes in [`kesaseteli/admin.py`](kesaseteli/admin.py) and for others
  in some other `admin.py` files.
- `AuditlogMiddleware` — records the IP address and authenticated user on every
  request so that log entries carry actor context.

`auditlog.LogEntry` records are shipped to Elasticsearch via
`django-resilient-logger`'s `DjangoAuditLogSource`. See
[Auth & Compliance Logging](kesaseteli/AUTH_LOGGING.md) for details on the
shipping pipeline.

### Request Correlation & Structured Logging (`django-logger-extra`)

Kesäseteli uses
[`django-logger-extra`](https://github.com/City-of-Helsinki/django-logger-extra)
(requested by Platta) so that uWSGI access logs (`HTTP_X_REQUEST_ID` in
[`.prod/uwsgi.ini`](.prod/uwsgi.ini)), Django application JSON logs,
`django-auditlog` entries, and `django-resilient-logger` entries can all be
grouped by the same `request_id`:

- **`logger_extra.middleware.XRequestIdMiddleware`** (configured in
  `MIDDLEWARE` directly after `CorsMiddleware`) reads the incoming
  `X-Request-ID` header (or generates a UUID if absent or invalid), binds
  `request_id` to `logger_extra`'s request context, and sets the `X-Request-ID`
  response header.
- **Structured JSON logging**: `LOGGING` attaches
  `logger_extra.filter.LoggerContextFilter` and
  `logger_extra.formatter.JSONFormatter` to the `console` handler so application
  logs include `context.request_id` as structured JSON.
- **Automatic `django-auditlog` context augmentation (CID equivalent)**:
  `LOGGER_EXTRA_AUGMENT_DJANGO_AUDITLOG = True` connects
  `logger_extra.extras.django_auditlog` to `auditlog.LogEntry`'s `pre_save`
  signal, copying the active logger context (including `request_id`) into
  `LogEntry.additional_data`. `DjangoAuditLogSourceEntry` then ships
  `additional_data` to Elasticsearch under `audit_event.extra`.
  - `django-auditlog`'s native `LogEntry.cid` column is intentionally **not**
    used: `auditlog_extra.middleware.AuditlogMiddleware` does not call
    `auditlog.cid.set_cid()`, and `DjangoAuditLogSourceEntry` exports
    `additional_data` rather than `cid`. Using `django-logger-extra` serves the
    same correlation purpose as CID across both application logs and audit logs.

## Documentation

-   [Applications Module](applications/README.md): Documentation for Summer Voucher Configuration, Email Templates, Target Groups, and School Management.
-   [Staff Admin Permissions](staff_admin_permissions/README.md): Documentation for handling staff user permissions and AD group mappings.
-   [Auth & Compliance Logging](kesaseteli/AUTH_LOGGING.md): DVV compliance logging for Suomi.fi login/logout, mandate (eAuthorization), and VTJ query events — retention requirements and log entry structure.

### Handler Timeline

The handler UI presents a unified chronological timeline on application detail pages, combining handler notes and application status changes. Architecture diagrams are in [`docs/diagrams/`](docs/diagrams/):

-   [`application-timeline-01-data-models.mmd`](docs/diagrams/application-timeline-01-data-models.mmd) — Data model relationships (Note, TimelineActivityLog, Attachment, etc.)
-   [`application-timeline-02-assembly-flow.mmd`](docs/diagrams/application-timeline-02-assembly-flow.mmd) — How the API assembles the timeline (signals, queries, merge)

### API Documentation

The OpenAPI schema is served from `/openapi/`.
Swagger UI is served from `/api_docs/swagger/`.
ReDoc is served from `/api_docs/redoc/`.

The schema is generated from the Kesäseteli backend code at runtime. There is no committed OpenAPI schema
artifact in this repository.

### Talpa Integration

The integration with the external Talpa financial system relies on a pull-and-acknowledge workflow. Talpa fetches the invoices via a GET request and must acknowledge successful ingestion via a webhook.

```mermaid
sequenceDiagram
    participant Talpa as Talpa System
    participant KS as Kesäseteli API
    participant DB as Kesäseteli DB

    Talpa->>KS: GET /v1/talpa/export/?exclude_invoiced=true (X-Api-Key or Basic Auth)
    KS->>DB: Fetch un-exported vouchers
    DB-->>KS: Return vouchers
    KS-->>Talpa: JSON list of vouchers
    Talpa->>Talpa: Import & process invoices
    alt Import Successful
        Talpa->>KS: POST /v1/talpa/webhook/ (successful_ids: [...], X-Api-Key or Basic Auth)
        KS->>DB: UPDATE vouchers SET invoiced_at=now, is_exported=true
        DB-->>KS: Success
        KS-->>Talpa: 200 OK (updated: N)
    else Import Failed
        Talpa->>Talpa: Abort / Log error
        Note over Talpa, KS: Webhook is NOT called. Vouchers will be re-sent in next export.
    end
```

### Reporting Integration

The Reporting export endpoints provide a machine-readable JSON view of all
non-draft employer summer vouchers (and youth applications) for a given calendar year.
They are intended for external reporting or analytics systems that previously consumed
the annual Excel exports.

The **Anonymous** versions of these endpoints omit all personally identifiable information (e.g. banking details, names, phone numbers) and use separate API keys. They are the recommended integration point for analytics tools like Power BI.

| Detail | Standard Reporting Export | Anonymous Reporting Export |
|---|---|---|
| Employer Endpoint | `GET /v1/reporting/employer-summer-vouchers/` | `GET /v1/reporting/employer-summer-vouchers/anonymous/` |
| Youth Endpoint | `GET /v1/reporting/youth-applications/` | `GET /v1/reporting/youth-applications/anonymous/` |
| Authentication | `X-Api-Key` header (see `REPORTING_EXPORT_API_KEY` / `YOUTH_EXPORT_API_KEY`) | `X-Api-Key` header (see `ANONYMOUS_REPORTING_EXPORT_API_KEY` / `ANONYMOUS_YOUTH_EXPORT_API_KEY`) |
| Contains PII | Yes (e.g. names, banking details, contacts) | No (Safe for BI tools) |
| Pagination | Limit/Offset (`?limit=N&offset=M`) | Limit/Offset (`?limit=N&offset=M`) |
| Key filters | `year`, date ranges, `exclude_invoiced`, `status`, etc. | `year`, date ranges, `exclude_invoiced`, `status`, etc. |

### Summer Voucher Configuration

A `SummerVoucherConfiguration` for the current year is **required** for creating new `YouthApplication`s. If no configuration exists for the current year, the API will reject creation requests with a 400 Bad Request error.


### Management Commands

#### Create Summer Voucher Configuration

`uv run manage.py create_summervoucher_configuration`

Creates a new `SummerVoucherConfiguration` for the specified year.

**Arguments:**

*   `--year`: Year for the configuration (default: current year)
*   `--voucher-value`: Voucher value in euros (default: 350)
*   `--min-work-compensation`: Minimum work compensation in euros (default: 500)
*   `--min-work-hours`: Minimum work hours (default: 60)
*   `--target-groups`: List of target group identifiers (default: "primary_target_group,secondary_target_group")
*   `--force`: Force creation by overwriting existing configuration if it exists

**Docker Entrypoint:**

The `docker-entrypoint.sh` script can automatically run this command on startup using environment variables:

*   `CREATE_SUMMERVOUCHER_CONFIGURATION_CURRENT_YEAR=1`: Creates configuration for the current year.
*   `CREATE_SUMMERVOUCHER_CONFIGURATION_2026=1`: Creates configuration for the year 2026.

#### Ensure Talpa Export Test Applications

`python manage.py ensure_talpa_export_test_applications --count <count>`

Ensures at least `count` `EmployerSummerVoucher` records are available in the
Talpa export queue (`unhandled`, `for_export`). If the current count is already
at or above the target, the command does nothing. If fewer exist, it creates
clearly labelled dummy applications (names contain `"Autogenerated"` and a
timestamp) to make up the difference.

**Arguments:**

*   `--count` *(required)*: Target number of Talpa-exportable vouchers.

**Intended use:**

This command is designed for **dev and test environments only**. It is meant to
be run by an OpenShift/Kubernetes CronJob (e.g. every 15 minutes) so that the
Talpa payment-platform team always has data to test against. The scheduling and
the environment restriction are enforced at the CronJob manifest level — the
command itself performs no environment check.

**Example:**

```bash
python manage.py ensure_talpa_export_test_applications --count 5
```

#### Create Sample Applications

`uv run manage.py create_sample_applications`

Creates realistic sample youth and employer applications across different workflow
states using FactoryBoy. Automatically ensures a `SummerVoucherConfiguration`
exists for the target year (without overwriting an existing one) and includes
sample internal handler notes on relevant scenarios.

**Intended use & prerequisites:**

Strictly for **local, dev, test, and staging environments — never production**.
- Requires `NEXT_PUBLIC_DISABLE_VTJ=True` or `NEXT_PUBLIC_MOCK_FLAG=True` (not
  bypassable with `--force`) so opening generated youth records in the Handler
  UI never sends generated SSNs to live VTJ.
- Refuses to run when `settings.DEBUG` is `False` unless `--force` is passed.
- Nothing is created unless `--preset` or `--scenarios` is explicitly specified.

**Presets (`--preset`):**

*   `basic`: Balanced mix of common youth and employer application states.
*   `youth`: All 7 youth application scenarios (including non-VTJ).
*   `employer`: All 11 employer application scenarios (draft through Talpa export,
    payment error, rejected, and cancelled).
*   `handler_queue`: Unhandled youth and employer applications waiting in the
    Handler UI queue.
*   `all`: All 18 scenarios.

**Arguments:**

*   `--list`: List available presets and scenario keys without modifying the DB.
*   `--preset`: Named bundle of scenarios (`basic`, `youth`, `employer`,
    `handler_queue`, `all`).
*   `--scenarios`: One or more individual scenario keys to create (combinable
    with `--preset`).
*   `--count`: Number of applications to create per selected scenario (default: `1`).
*   `--year`: Target year for timestamps, employment dates, and
    `SummerVoucherConfiguration` (default: current year).
*   `--prefix`: Optional prefix prepended to applicant first names and fresh
    company names (e.g. `"[Test]"`).
*   `--business-id`: Attach generated employer applications to an existing
    `Company` with this `business_id` (useful for viewing them in the Employer UI).
*   `--handler-username`: Reuse an existing active staff/superuser account for
    `assignee`, `handler`, `approver`, and note `author`.
*   `--with-attachments`: Also create dummy PDF `Attachment` files on non-draft
    employer vouchers (`employment_contract` + `payslip`) and youth
    additional-info scenarios (`unclassified`). Skipped by default so `media/`
    stays clean.
*   `--force`: Allow running when `settings.DEBUG` is `False`.

**Examples:**

```bash
# List available presets and scenario keys
uv run manage.py create_sample_applications --list

# Create the balanced basic preset
uv run manage.py create_sample_applications --preset basic

# Create only specific scenarios with a recognizable prefix
uv run manage.py create_sample_applications --scenarios youth_accepted employer_submitted --prefix "[Sample]"

# Populate handler queue scenarios with dummy PDF attachments
uv run manage.py create_sample_applications --preset handler_queue --with-attachments

# Create previous-year employer applications for annual-previous / reporting exports
uv run manage.py create_sample_applications --preset employer --year 2025

# Attach employer applications to a specific company (for Employer UI testing)
uv run manage.py create_sample_applications --preset employer --business-id 1234567-8
```
