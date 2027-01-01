<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->
**Table of Contents**

- [Kesäseteli Employer UI](#kes%C3%A4seteli-employer-ui)
  - [Introduction](#introduction)
  - [Tech Stack](#tech-stack)
  - [Getting Started](#getting-started)
    - [Development with Docker](#development-with-docker)
    - [Local Development (Without Docker)](#local-development-without-docker)
  - [Scripts](#scripts)
  - [Testing](#testing)
    - [Unit and Integration Tests](#unit-and-integration-tests)
    - [Browser (End-to-End) Tests](#browser-end-to-end-tests)
      - [Mocked Suite (Default & CI)](#mocked-suite-default--ci)
      - [Real-Backend Smoke Suite (Opt-In)](#real-backend-smoke-suite-opt-in)
      - [External Azure DevOps Pipeline Handoff (`yjdh-kesaseteli-pipelines`)](#external-azure-devops-pipeline-handoff-yjdh-kesaseteli-pipelines)

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

# Kesäseteli Employer UI

User interface for employers to apply for summer job vouchers (Kesäseteli) and manage their applications.

## Introduction

The Kesäseteli Employer UI is a Next.js application integrated into the YJDH monorepo. It allows Finnish business employers to apply for summer job voucher compensation when hiring youth who have received voucher slips from the City of Helsinki.

## Tech Stack

- **Framework:** [Next.js](https://nextjs.org/) (Page Router)
- **Styling:** [Styled Components](https://styled-components.com/) & [Helsinki Design System (HDS)](https://hds.hel.fi/)
- **State & Forms:** [React Hook Form](https://react-hook-form.com/) & [React Query](https://tanstack.com/query/latest)
- **Testing:** [Jest](https://jestjs.io/) & [React Testing Library](https://testing-library.com/docs/react-testing-library/intro/) for Unit/Integration, [Playwright](https://playwright.dev/) & [@axe-core/playwright](https://github.com/dequelabs/axe-core-npm/tree/develop/packages/playwright) for Browser/E2E and WCAG 2.2 AA testing
- **Authentication:** [Suomi.fi Strong Authentication](https://www.suomi.fi/instructions-and-support/information-on-suomifi-services/suomifi-identification) (via Django Backend Integration)

## Getting Started

### Development with Docker

The easiest way to spin up the Employer UI along with its backend stack is using Docker from the monorepo root.

1. Ensure your `.env.kesaseteli-employer` file exists in the repository root. If not:
   ```bash
   cp .env.kesaseteli-employer.example .env.kesaseteli-employer
   ```
2. Start the development stack from the repository root:
   ```bash
   pnpm employer up
   ```
   This will spin up the Employer UI at [https://localhost:3000](https://localhost:3000) and the backend API at `https://localhost:8000`.

### Local Development (Without Docker)

To run the Next.js server locally without Docker (requires Node.js `v24 (LTS)`):

1. Install frontend dependencies from the repository root:
   ```bash
   pnpm --dir frontend install
   ```
2. Start the development server from the `frontend/kesaseteli/employer` directory:
   ```bash
   pnpm dev
   ```
   The UI will be accessible at [http://localhost:3000](http://localhost:3000).

## Scripts

Run these scripts from the `frontend/kesaseteli/employer` directory or use `pnpm --dir frontend/kesaseteli/employer <script-name>`:

- `pnpm dev`: Starts the Next.js development server at [http://localhost:3000](http://localhost:3000).
- `pnpm build`: Builds the production bundle.
- `pnpm start`: Starts the Next.js production server.
- `pnpm lint`: Runs ESLint checks on `src`, `browser-tests`, and `playwright.config.ts`.
- `pnpm typecheck`: Performs TypeScript static type checking.
- `pnpm browser-test`: Runs Playwright mocked browser tests (Chromium, auto-starts Next.js on `http://localhost:3001`).
- `pnpm browser-test:ui`: Opens Playwright interactive UI mode for the mocked suite.
- `pnpm browser-test:ci`: Runs Playwright mocked browser tests with `list` and `html` reporters.
- `pnpm browser-test:e2e`: Runs opt-in read-only real-backend smoke tests against `EMPLOYER_URL`.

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

Browser tests are written using **Playwright** (`@playwright/test`) with Chromium and include automated **WCAG 2.2 AA** scanning via `@axe-core/playwright`.

First-time setup (installs the Chromium binary from `frontend/`):

```bash
pnpm --dir frontend exec playwright install chromium
```

#### Mocked Suite (Default & CI)

The default suite (`browser-tests/specs/*.spec.ts`) intercepts cross-origin backend requests via `page.route()` and auto-starts a dedicated Next.js server on `http://localhost:3001` with deterministic feature flags (`NEXT_PUBLIC_ENABLE_SUOMIFI=0`, `NEXT_PUBLIC_MOCK_FLAG=false`, `NEXT_PUBLIC_MATOMO_ENABLED=false`, `NEXT_PUBLIC_SHOW_COOKIE_BANNER=1`). Non-banner tests pre-seed the `helfi-cookie-consents` cookie so the overlay does not obscure page content, while `cookieConsent.spec.ts` covers both the live banner overlay and `/cookie-settings`.

```bash
# Run mocked browser tests (Chromium)
pnpm browser-test

# Run with Playwright interactive UI
pnpm browser-test:ui

# Run with CI reporters (list + HTML report in playwright-report/)
pnpm browser-test:ci
```

#### Real-Backend Smoke Suite (Opt-In)

The smoke suite (`browser-tests/e2e/employerRealBackendSmoke.spec.ts`) runs strictly read-only checks against a live local stack (`NEXT_PUBLIC_MOCK_FLAG=True`):

```bash
# Run smoke tests against EMPLOYER_URL (defaults to https://localhost:3000)
pnpm browser-test:e2e
```

#### External Azure DevOps Pipeline Handoff (`yjdh-kesaseteli-pipelines`)

The external review pipeline template (`pipelines/yjdh-kesaseteli-review.yml@yjdh-kesaseteli-pipelines`) invokes `browser-test:ci` and must be updated for Playwright in sync with this change:

- **Browser install:** Run `pnpm exec playwright install --with-deps chromium` from `frontend/` before running tests.
- **Script:** `pnpm run ks-empl:browser-test:ci` (from `frontend/`) or `pnpm run browser-test:ci` (from `frontend/kesaseteli/employer/`). The script starts its own production Next.js server on `http://localhost:3001` when `CI=true` (no externally running server required).
- **Required build & runtime env vars:**
  - `NEXTJS_DISABLE_SENTRY=true`
  - `NEXT_PUBLIC_ENABLE_SUOMIFI=0`
  - `NEXT_PUBLIC_MOCK_FLAG=false`
  - `NEXT_PUBLIC_MATOMO_ENABLED=false`
  - `NEXT_PUBLIC_SHOW_COOKIE_BANNER=1`
  - `NEXT_PUBLIC_BACKEND_URL=http://localhost:8000`
- **Artifacts to publish on failure/completion:** `frontend/kesaseteli/employer/playwright-report/` and `frontend/kesaseteli/employer/test-results/`.
