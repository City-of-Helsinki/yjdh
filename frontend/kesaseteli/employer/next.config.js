const nextConfig = require('../../next.config');
const { withKesaseteliSecurityHeaders } = require('../shared/src/config/csp');
const { i18n } = require('./next-i18next.config');
const { parsed: parsedEnv = {} } = require('dotenv').config({
  path: '../../../.env.kesaseteli-employer',
});
const env = {
  ...Object.fromEntries(
    Object.entries(parsedEnv).map(([key, value]) => [
      key,
      process.env[key] ?? value,
    ])
  ),
  ...(process.env.TEST_CAFE ? { TEST_CAFE: process.env.TEST_CAFE } : {}),
};

module.exports = withKesaseteliSecurityHeaders(
  nextConfig({
    ...(process.env.NEXT_DIST_DIR
      ? { distDir: process.env.NEXT_DIST_DIR }
      : {}),
    i18n,
    env,
  })
);
