<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->
**Table of Contents**

- [Kesäseteli Youth UI](#kes%C3%A4seteli-youth-ui)
  - [Introduction](#introduction)
  - [Tech Stack](#tech-stack)
  - [Getting Started](#getting-started)
    - [Development with Containers](#development-with-containers)
    - [Local Development (Without Containers)](#local-development-without-containers)
  - [Scripts](#scripts)
  - [Testing](#testing)
    - [Unit and Integration Tests](#unit-and-integration-tests)
    - [Browser (End-to-End) Tests](#browser-end-to-end-tests)
      - [Mocked Suite (Default & CI)](#mocked-suite-default--ci)
      - [Real-Backend E2E Suites (Opt-In)](#real-backend-e2e-suites-opt-in)
      - [Youth vs. Handler Test Responsibility Boundary](#youth-vs-handler-test-responsibility-boundary)
      - [External Azure DevOps Pipeline Handoff (`yjdh-kesaseteli-pipelines`)](#external-azure-devops-pipeline-handoff-yjdh-kesaseteli-pipelines)

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

# Kesäseteli Youth UI

User interface for young people (ages 15-18) residing in Helsinki to apply for summer job vouchers (Kesäseteli).

## Introduction

The Kesäseteli Youth UI is a Next.js application integrated into the YJDH monorepo. It provides a public form where youth can fill in their information, verify their eligibility via VTJ, activate their application, and submit additional information when needed to receive their summer job vouchers.

## Tech Stack

- **Framework:** [Next.js](https://nextjs.org/) (Page Router)
- **Styling:** [Styled Components](https://styled-components.com/) & [Helsinki Design System (HDS)](https://hds.hel.fi/)
- **State & Forms:** [React Hook Form](https://react-hook-form.com/) & [React Query](https://tanstack.com/query/latest)
- **Testing:** [Jest](https://jestjs.io/) & [React Testing Library](https://testing-library.com/docs/react-testing-library/intro/) for Unit/Integration, [Playwright](https://playwright.dev/) & [`@axe-core/playwright`](https://github.com/dequelabs/axe-core-npm) for Browser/E2E & WCAG 2.2 AA testing

## Getting Started

### Development with Containers

The easiest way to spin up the Youth UI along with its backend stack is using Podman Compose from the monorepo root.

1. Ensure your `.env.kesaseteli-youth` file exists in the repository root. If not:
   ```bash
   cp .env.kesaseteli-youth.example .env.kesaseteli-youth
   ```
2. Start the development stack from the repository root:
   ```bash
   pnpm youth up
   ```
   This will spin up the Youth UI at [http://localhost:3100](http://localhost:3100) and the backend API at `http://localhost:8000`.

### Local Development (Without Containers)

To run the Next.js server locally without containers (requires Node.js `v24 (LTS)`):

1. Install frontend dependencies from the repository root:
   ```bash
   pnpm --dir frontend install
   ```
2. Start the development server from the `frontend/kesaseteli/youth` directory:
   ```bash
   pnpm dev
   ```
   The UI will be accessible at [http://localhost:3100](http://localhost:3100).

## Scripts

Run these scripts from the `frontend/kesaseteli/youth` directory or use `pnpm --dir frontend/kesaseteli/youth <script-name>`:

- `pnpm dev`: Starts the Next.js development server at [http://localhost:3100](http://localhost:3100).
- `pnpm build`: Builds the production bundle.
- `pnpm start`: Starts the Next.js production server.
- `pnpm lint`: Runs ESLint checks on `src`, `browser-tests`, and `playwright.config.ts`.
- `pnpm typecheck`: Performs TypeScript static type checking.
- `pnpm browser-test`: Runs Playwright mocked browser tests (Chromium, auto-starts Next.js on `http://localhost:3101`).
- `pnpm browser-test:ui`: Opens Playwright interactive UI mode for the mocked suite.
- `pnpm browser-test:ci`: Runs Playwright mocked browser tests with `list` and `html` reporters.
- `pnpm browser-test:e2e`: Runs opt-in real-backend E2E suites (read-only smoke + lifecycle) against `YOUTH_URL`.

## Testing

### Unit and Integration Tests

Run unit/integration tests with Jest:

```bash
# Run tests inside this directory
pnpm test

# Run tests with coverage report
pnpm test:coverage
```

### Browser (End-to-End) Tests

Browser tests are written using **Playwright** (`@playwright/test`) with Chromium and include automated **WCAG 2.2 AA** scanning via `@axe-core/playwright` across every Youth UI view and interactive state, plus mobile viewport (`390×844`) checks on core flows.

First-time setup (installs the Chromium binary from `frontend/`):

```bash
pnpm --dir frontend exec playwright install chromium
```

#### Mocked Suite (Default & CI)

The default suite (`browser-tests/specs/*.spec.ts`) requires **no running backend**. It intercepts cross-origin backend requests via `page.route()` using a hybrid mock layer (per-route helpers for isolated specs + a stateful in-memory controller for multi-step lifecycle specs) and auto-starts a dedicated Next.js server on `http://localhost:3101` with deterministic env vars:

- `NEXT_PUBLIC_BACKEND_URL=http://localhost:8000`
- `NEXT_PUBLIC_MOCK_FLAG=true` (exposes `?id=<id>` and the `AKTIVOI` activation link on `/thankyou` so mocked specs click the link and follow mocked `302` activation redirects; `/thankyou` without `?id` is also tested separately)
- `NEXT_PUBLIC_ACTIVATION_LINK_EXPIRATION_SECONDS=43200` (12 hours for realistic copy; expiration in mocked specs is triggered instantaneously without sleeping)
- `NEXT_PUBLIC_MATOMO_ENABLED=false`
- `NEXT_PUBLIC_SHOW_COOKIE_BANNER=1`

Non-banner tests pre-seed the `helfi-cookie-consents` cookie so the overlay does not obscure page content, while `cookieConsent.spec.ts` covers both the live banner overlay and `/cookie-settings`. Shared fixtures automatically fail on unmocked backend requests, uncaught `pageerror` exceptions, and unexpected error toasts.

```bash
# Run mocked browser tests (Chromium)
pnpm browser-test

# Run with Playwright interactive UI
pnpm browser-test:ui

# Run with CI reporters (list + HTML report in playwright-report/)
pnpm browser-test:ci
```

#### Real-Backend E2E Suites (Opt-In)

The opt-in E2E project (`browser-tests/e2e/*.spec.ts`, `workers: 1`) runs against a live Youth UI (`YOUTH_URL`, loaded from `.env.kesaseteli-youth`) and Django backend (`NEXT_PUBLIC_BACKEND_URL`) with **no Playwright network mocking**:

```bash
# Run real-backend E2E suites against YOUTH_URL
pnpm browser-test:e2e
```

It consists of two suites:

1. **`e2e/youthRealBackendSmoke.spec.ts` (Strictly read-only):**
   - **What is real:** Youth UI, browser navigation, and real `GET /v1/summer_voucher_configuration/` + `GET /v1/schools/` responses from Django/PostgreSQL.
   - **What is mocked:** Nothing. Works regardless of `NEXT_PUBLIC_MOCK_FLAG`.
   - **API preconditions:** Active current-year `SummerVoucherConfiguration` (with target groups) and seeded schools in Django DB.
   - **Expected API/DB end result:** Zero records created or mutated.

2. **`e2e/youthRealBackendLifecycle.spec.ts` (Unprivileged real-backend lifecycle):**
   - **What is real:** Youth UI, Chromium navigation, Django REST API, CSRF checks, PostgreSQL persistence, HTTP `302` activation redirects, and real school/configuration records.
   - **What is mocked (server-side in Django via `NEXT_PUBLIC_MOCK_FLAG=True`, NOT in Playwright):**
     - **VTJ:** Django's built-in mock VTJ service evaluates synthetic test names (`VTJ-testi Kotikunta Helsinki`, `VTJ-testi Kotikunta Utsjoki`, `VTJ-testi Kuollut`, `VTJ-testi Ei löydy`, `VTJ-testi Ei vastaa`, `VTJ-testi Väärä sukunimi`).
     - **Activation email shortcut:** Youth UI renders the direct `AKTIVOI` link on `/thankyou?id=<id>`.
   - **Privileges required:** **None** for the 7 core Youth lifecycle tests (`publicYouthApi` calls only the anonymous `GET /v1/youthapplications/:id/status/` endpoint). Two additional opt-in real-backend handler-transition tests (`accept` and `reject -> resubmit`) activate only when `BROWSER_TESTS_JWT_SIGN_SECRET` (>= 32 chars) is set in the Playwright process environment (matching the backend's `ENABLE_BROWSER_TESTS_JWT_AUTH=1` + `BROWSER_TESTS_JWT_SIGN_SECRET` + non-SMTP `EMAIL_BACKEND`) and authenticate via `POST /test-auth/jwt-login/` as a least-privilege `e2e_handler` user (zero Django Admin model permissions); they skip cleanly otherwise. Handler `accept` / `reject` transitions are also covered unconditionally in Django backend pytest (`backend/kesaseteli/applications/tests/test_youth_applications_api.py`) and mocked Playwright (`specs/youthApplicationLifecycle.spec.ts`).
   - **API preconditions:**
     - Both Youth UI and Django backend running with `NEXT_PUBLIC_MOCK_FLAG=True` and `NEXT_PUBLIC_DISABLE_VTJ=False`.
     - Current-year `SummerVoucherConfiguration` (with target groups) and schools seeded in Django DB.
     - Real-time activation expiration tests run only when `NEXT_PUBLIC_ACTIVATION_LINK_EXPIRATION_SECONDS <= 30` (local `.env.kesaseteli-youth` sets `15`, aligned with backend `NEXT_PUBLIC_ACTIVATION_LINK_EXPIRATION_SECONDS`); otherwise they skip with an explanatory message.
   - **Expected API/DB end result:** Each test uses unique randomized SSNs and emails and verifies persisted statuses (`submitted`, `accepted`, `additional_information_requested`, `additional_information_provided`) via public `GET /v1/youthapplications/:id/status/`, real HTTP `201` `POST /additional_info/` responses, and localized backend activation redirects.

#### Youth vs. Handler Test Responsibility Boundary

Youth UI tests keep browser interactions strictly inside Youth UI and verify Youth UI behavior and its backend API contract. Handler UI rendering of youth application details, VTJ warning banners, and handler accept/reject buttons belongs in Handler UI's Playwright suite (`frontend/kesaseteli/handler/browser-tests/`).

#### External Azure DevOps Pipeline Handoff (`yjdh-kesaseteli-pipelines`)

The external review pipeline template (`pipelines/yjdh-kesaseteli-review.yml@yjdh-kesaseteli-pipelines`) invokes `browser-test:ci` and must be updated for Playwright in sync with this change:

- **Browser install:** Run `pnpm exec playwright install --with-deps chromium` from `frontend/` before running tests.
- **Script:** `pnpm run ks-youth:browser-test:ci` (from `frontend/`) or `pnpm run browser-test:ci` (from `frontend/kesaseteli/youth/`). The script starts its own production Next.js server on `http://localhost:3101` when `CI=true` (no externally running server required).
- **Required build & runtime env vars:**
  - `NEXTJS_DISABLE_SENTRY=true`
  - `NEXT_PUBLIC_MOCK_FLAG=true`
  - `NEXT_PUBLIC_ACTIVATION_LINK_EXPIRATION_SECONDS=43200`
  - `NEXT_PUBLIC_MATOMO_ENABLED=false`
  - `NEXT_PUBLIC_SHOW_COOKIE_BANNER=1`
  - `NEXT_PUBLIC_BACKEND_URL=http://localhost:8000`
- **Artifacts to publish on failure/completion:** `frontend/kesaseteli/youth/playwright-report/` and `frontend/kesaseteli/youth/test-results/`.
