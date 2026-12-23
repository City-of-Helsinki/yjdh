import { defineConfig, devices } from '@playwright/test';
import dotenv from 'dotenv';
import path from 'node:path';

const isRealBackendMode =
  process.argv.some((argument) => argument.includes('e2e')) ||
  process.env.PLAYWRIGHT_REAL_BACKEND === 'true';

if (isRealBackendMode) {
  dotenv.config({
    path: path.resolve(__dirname, '../../../.env.kesaseteli-handler'),
  });
}

const mockedPort = process.env.PLAYWRIGHT_MOCKED_PORT ?? '3201';
const mockedBaseUrl = `http://localhost:${mockedPort}`;
const e2eBaseUrl = process.env.HANDLER_URL ?? 'http://localhost:3200';

const shouldStartMockedWebServer =
  !isRealBackendMode && process.env.PLAYWRIGHT_SKIP_WEBSERVER !== 'true';

export default defineConfig({
  testDir: './browser-tests',
  retries: process.env.CI ? 2 : 0,
  reporter: [
    ['list'],
    ['html', { outputFolder: 'playwright-report', open: 'never' }],
  ],
  use: {
    ignoreHTTPSErrors: true,
    viewport: { width: 1249, height: 720 },
    locale: 'fi-FI',
    trace: 'on-first-retry',
    screenshot: 'only-on-failure',
    video: 'retain-on-failure',
  },
  projects: [
    {
      name: 'mocked',
      testMatch: /specs\/.*\.spec\.ts/,
      fullyParallel: true,
      use: {
        ...devices['Desktop Chrome'],
        viewport: { width: 1249, height: 720 },
        baseURL: mockedBaseUrl,
      },
    },
    {
      name: 'e2e',
      testMatch: /e2e\/.*\.spec\.ts/,
      workers: 1,
      use: {
        ...devices['Desktop Chrome'],
        viewport: { width: 1249, height: 720 },
        baseURL: e2eBaseUrl,
      },
    },
  ],
  webServer: shouldStartMockedWebServer
    ? {
        command: 'node ../../shared/src/server/next-server.js',
        env: {
          NODE_ENV: process.env.CI ? 'production' : 'development',
          PORT: mockedPort,
          TURBOPACK: '',
          NEXT_SERVE_WITH_CUSTOM_CERTS: '',
          NEXT_PUBLIC_BACKEND_URL: 'http://localhost:8000',
          NEXT_PUBLIC_ENABLE_HANDLER_NEW_BETA_UI: 'true',
          NEXT_PUBLIC_ENABLE_HANDLER_EXTERNAL_MESSAGES: 'false',
          NEXT_PUBLIC_MOCK_FLAG: 'false',
          NEXT_PUBLIC_DISABLE_VTJ: 'false',
          NEXT_PUBLIC_MATOMO_ENABLED: 'false',
          NEXT_PUBLIC_SHOW_COOKIE_BANNER: '0',
          NEXTJS_DISABLE_SENTRY: 'true',
          // Use a separate distDir in local dev so Playwright's Next.js server
          // does not collide with the `.next/dev` lock of a running `pnpm dev`.
          // CI builds into `.next` first, so production runs keep using `.next`.
          ...(process.env.CI ? {} : { NEXT_DIST_DIR: '.next-playwright' }),
          // Hides ReactQueryDevtools button in local dev mode (BaseApp.tsx:44)
          // so it does not pollute the accessibility tree or axe scans.
          TEST_CAFE: 'true',
        },
        url: `${mockedBaseUrl}/healthz`,
        // Reuse an already-running local Playwright server on mockedPort (3201)
        // for fast iterative runs while CI always starts fresh.
        reuseExistingServer: !process.env.CI,
        ignoreHTTPSErrors: true,
        timeout: 120_000,
      }
    : undefined,
});
