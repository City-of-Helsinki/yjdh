const { withThirdPartyLicenses } = require('@city-of-helsinki/license-notices/next');
const { withSentryConfig } = require('@sentry/nextjs');
// https://nextjs.org/docs/api-reference/next.config.js/introduction
// https://docs.sentry.io/platforms/javascript/guides/nextjs/
const pc = require('picocolors');
const packageJson = require('./package.json');
const { thirdPartyLicensesConfig } = require('./scripts/thirdPartyLicenses.config');
const fs = require('fs');
const path = require('path');

const trueEnv = ['true', '1', 'yes'];

// This config lives at the workspace root, where app dependencies aren't declared,
// so resolve from the app's own directory (Next runs with cwd set to it) first.
const resolvePackageDir = (pkg) =>
  path.dirname(require.resolve(`${pkg}/package.json`, { paths: [process.cwd(), __dirname] }));

// Get the app context ...
let appName;
if (process.cwd().indexOf('/app/') === 0) {
  // ... from docker system
  appName = process.cwd().split('/app/').pop();
} else if (process.cwd().includes('/frontend/')) {
  // ... from local system
  appName = process.cwd().split('/frontend/').pop();
}

// Copy pdfjs worker to public/ at config-load time so Turbopack can serve it as a static file.
// This must be at module level — the webpack() callback is never called by Turbopack.
if (appName && appName === 'benefit/applicant') {
  try {
    const workerSrc = path.join(resolvePackageDir('pdfjs-dist'), 'build', 'pdf.worker.min.mjs');
    const publicDir = path.join(process.cwd(), 'public');
    const workerDest = path.join(publicDir, 'pdf.worker.min.mjs');
    fs.mkdirSync(publicDir, { recursive: true });
    fs.copyFileSync(workerSrc, workerDest);
  } catch (e) {
    console.warn('Could not copy pdfjs worker to public/:', e.message);
  }
}

const nextConfig = ({ env: envOverrides, ...restOverrides }) => {
  // Reserved runtime-only variables that must never be inlined into bundles via
  // Next.js `env` / webpack DefinePlugin. For example `DEBUG` is a runtime toggle
  // for the `debug` logging library; inlining it rewrites `process.env.DEBUG = ...`
  // inside bundled packages into invalid assignments like `"1" = ...`.
  const RESERVED_ENV_KEYS = new Set(['DEBUG']);
  const safeEnvOverrides = Object.fromEntries(
    Object.entries(envOverrides ?? {}).filter(([key]) => !RESERVED_ENV_KEYS.has(key)),
  );

  const NEXTJS_IGNORE_TYPECHECK = trueEnv.includes(process.env?.NEXTJS_IGNORE_TYPECHECK ?? 'false');
  const NEXTJS_DISABLE_SENTRY = trueEnv.includes(process.env?.NEXTJS_DISABLE_SENTRY ?? 'false');
  const NEXTJS_SENTRY_UPLOAD_DRY_RUN = trueEnv.includes(process.env?.NEXTJS_SENTRY_UPLOAD_DRY_RUN ?? 'false');
  const NEXTJS_SENTRY_DEBUG = trueEnv.includes(process.env?.NEXTJS_SENTRY_DEBUG ?? 'false');
  const NEXTJS_SENTRY_TRACING = trueEnv.includes(process.env?.NEXTJS_SENTRY_TRACING ?? 'false');
  const WATCHPACK_POLLING = trueEnv.includes(process.env?.WATCHPACK_POLLING ?? 'false');

  // Next.js enables Turbopack on any truthy TURBOPACK value, so mirror that check here.
  const TURBOPACK = Boolean(process.env?.TURBOPACK);

  // See https://nextjs.org/docs/advanced-features/source-maps
  const disableSourceMaps = trueEnv.includes(process.env?.NEXT_DISABLE_SOURCEMAPS ?? 'false');

  if (disableSourceMaps) {
    console.warn(`${pc.yellow('notice')}- Sourcemaps generation have been disabled through NEXT_DISABLE_SOURCEMAPS`);
  }

  if (NEXTJS_SENTRY_DEBUG) {
    console.warn(`${pc.yellow('notice')}- Build won't use sentry treeshaking (NEXTJS_SENTRY_DEBUG)`);
  }

  const baseConfig = {
    // The third-party license notices are read from these source maps, so
    // NEXT_DISABLE_SOURCEMAPS makes `next build` fail.
    productionBrowserSourceMaps: !disableSourceMaps,
    poweredByHeader: false,
    // Disable the dev static/build indicator. Its HMR `isrManifest` handler still
    // throws "Cannot read properties of undefined (reading 'components')" in
    // next@16.3.3 when it runs before window.next.router is ready, polluting the
    // browser-test console. The indicator is a cosmetic dev-only badge.
    devIndicators: false,
    compiler: {
      styledComponents: true,
    },
    output: 'standalone',
    outputFileTracingRoot: require('path').join(__dirname, '../../'),
    typescript: {
      /** Do not run TypeScript during production builds (`next build`). */
      ignoreBuildErrors: NEXTJS_IGNORE_TYPECHECK,
    },
    transpilePackages: ['@frontend', 'styled-components', 'uuid'],
    experimental: {
      agentUpgrade: 'security',
      // Page-data collection otherwise uses all detected CPUs. Limit its worker
      // pool so constrained CI build containers do not run out of memory.
      cpus: 4,
      // Allow CJS packages (e.g. hds-react) to require ESM-only packages such as
      // `uuid`. With pnpm's strict resolution these packages resolve to their ESM
      // builds, which Next.js otherwise refuses to import from CJS by default.
      // Turbopack handles that interop itself and hard-fails on this option with
      // `TurbopackInternalError: esmExternals = "loose" is not supported`.
      ...(TURBOPACK ? {} : { esmExternals: 'loose' }),
    },
    webpack: (config, { webpack, isServer }) => {
      config.resolve.fallback = {
        fs: false,
      };

      // Keep next-i18next's serverSideTranslations external in the server build so
      // it runs as real Node code. It performs a hidden dynamic
      // `require('./next-i18next.config.js')`; when bundled (which happens under
      // pnpm's symlinked layout) that require is handled by webpack and fails with
      // MODULE_NOT_FOUND at prerender time. As an external it uses Node's require,
      // so each app's own next-i18next.config.js resolves correctly at runtime.
      // Only the SSR config loader is externalized; the React integration
      // (appWithTranslation / useTranslation) stays bundled to avoid duplicate
      // module instances.
      if (isServer) {
        const existing = config.externals ?? [];
        const existingList = Array.isArray(existing) ? existing : [existing];
        config.externals = [
          ...existingList.filter(Boolean),
          ({ request }, callback) => {
            if (request === 'next-i18next/serverSideTranslations') {
              return callback(null, `commonjs ${request}`);
            }
            return callback();
          },
        ];
      }

      config.plugins.push(new webpack.IgnorePlugin({ resourceRegExp: /\/(__tests__|test)\// }));

      // https://docs.sentry.io/platforms/javascript/guides/nextjs/configuration/tree-shaking/
      config.plugins.push(
        new webpack.DefinePlugin({
          __SENTRY_DEBUG__: NEXTJS_SENTRY_DEBUG,
          __SENTRY_TRACING__: NEXTJS_SENTRY_TRACING,
        }),
      );

      config.module.rules.push({
        test: /\.test.tsx$/,
        loader: 'ignore-loader',
      });

      // Enable file watching using polling if WATCHPACK_POLLING is enabled.
      // This makes hot reload work in Docker on e.g. Windows using data on
      // host filesystem. NOTE: Enabling Turbopack makes this not work!
      if (WATCHPACK_POLLING) {
        config.watchOptions = {
          ...config.watchOptions,
          // https://webpack.js.org/configuration/watch/#watchoptions
          poll: 1000, // Check for changes every second
          aggregateTimeout: 300, // Delay 0.3s before rebuilding to group changes
          ignored: ['**/node_modules', '**/.git', '**/.next'],
        };
        console.info('Polling enabled for webpack file watching');
      } else {
        console.info('Using native file watching for webpack');
      }

      return config;
    },
    env: {
      APP_NAME: packageJson.name,
      NEXT_PUBLIC_APP_NAME: appName,
      APP_VERSION: packageJson.version,
      BUILD_TIME: new Date().toISOString(),
      ...safeEnvOverrides,
    },
    ...restOverrides,
  };

  // Writes public/third-party-licenses.txt and public/oss-licenses.json during
  // `next build`. Must wrap the config before withSentryConfig, see
  // https://github.com/City-of-Helsinki/license-notices#nextjs
  const config = withThirdPartyLicenses(baseConfig, thirdPartyLicensesConfig);

  const cloudSentryEnabled =
    process.env?.NEXT_PUBLIC_SENTRY_ENVIRONMENT &&
    process.env?.NEXT_PUBLIC_SENTRY_DSN &&
    process.env?.NEXT_PUBLIC_SENTRY_TRACES_SAMPLE_RATE &&
    process.env?.NEXT_PUBLIC_SENTRY_TRACE_PROPAGATION_TARGETS &&
    process.env?.NEXT_PUBLIC_SENTRY_REPLAYS_SESSION_SAMPLE_RATE !== undefined &&
    process.env?.NEXT_PUBLIC_SENTRY_REPLAYS_ON_ERROR_SAMPLE_RATE !== undefined;

  if (cloudSentryEnabled) {
    console.warn(`${pc.yellow('notice')}- Cloud Sentry variables detected:`, {
      SENTRY_ENVIRONMENT: process.env?.NEXT_PUBLIC_SENTRY_ENVIRONMENT,
      SENTRY_DSN: process.env?.NEXT_PUBLIC_SENTRY_DSN ? 'SET' : 'NOT SET',
      SENTRY_TRACES_SAMPLE_RATE: process.env?.NEXT_PUBLIC_SENTRY_TRACES_SAMPLE_RATE,
      SENTRY_TRACE_PROPAGATION_TARGETS: process.env?.NEXT_PUBLIC_SENTRY_TRACE_PROPAGATION_TARGETS,
      SENTRY_REPLAYS_SESSION_SAMPLE_RATE: process.env?.NEXT_PUBLIC_SENTRY_REPLAYS_SESSION_SAMPLE_RATE,
      SENTRY_REPLAYS_ON_ERROR_SAMPLE_RATE: process.env?.NEXT_PUBLIC_SENTRY_REPLAYS_ON_ERROR_SAMPLE_RATE,
    });
  }

  if (!NEXTJS_DISABLE_SENTRY) {
    console.warn(`${pc.yellow('notice')}- Sentry is enabled (NEXTJS_DISABLE_SENTRY)`);
    // @ts-ignore because sentry does not match nextjs current definitions
    return withSentryConfig(config, {
      // For all available options, see:
      // https://www.npmjs.com/package/@sentry/webpack-plugin#options
      ...(cloudSentryEnabled
        ? {
            // Only print logs for uploading source maps in CI
            silent: !process.env.CI,
            // Disable sourcemap uploading to Sentry
            sourcemaps: {
              disable: true,
            },
            // Automatically tree-shake Sentry logger statements to reduce bundle size
            disableLogger: true,
            reactComponentAnnotation: {
              enabled: true,
            },
          }
        : {
            dryRun: NEXTJS_SENTRY_UPLOAD_DRY_RUN,
            disableLogger: !NEXTJS_SENTRY_DEBUG,
            // By default the Sentry webpack plugin deletes the client source maps
            // right after compiling, even when it has no auth token to upload
            // them, so the license notices hook could not read them. Upload and
            // delete in runAfterProductionCompile instead, which Sentry chains
            // after the license notices hook.
            useRunAfterProductionCompileHook: true,
            sourcemaps: {
              deleteSourcemapsAfterUpload: true,
            },
          }),
    });
  } else {
    console.warn(`${pc.yellow('notice')}- Sentry is disabled (NEXTJS_DISABLE_SENTRY)`);
  }

  return config;
};

module.exports = nextConfig;
