const { join } = require('path');

module.exports = {
  extends: ['../../.eslintrc.nextjs.js'],
  rules: {
    'import/no-extraneous-dependencies': [
      'error',
      { packageDir: [__dirname, join(__dirname, '../../')] },
    ],
  },
  overrides: [
    {
      files: ['browser-tests/**/*.ts', 'playwright.config.ts'],
      rules: {
        'import/no-extraneous-dependencies': [
          'error',
          {
            packageDir: [__dirname, join(__dirname, '../../')],
            devDependencies: true,
          },
        ],
        'jest/expect-expect': 'off',
        'jest/valid-expect': 'off',
        'jest/no-done-callback': 'off',
        'jest/no-conditional-expect': 'off',
        'jest/no-standalone-expect': 'off',
        'testing-library/prefer-screen-queries': 'off',
        'testing-library/await-async-query': 'off',
        'testing-library/no-wait-for-multiple-assertions': 'off',
        'no-await-in-loop': 'off',
        'no-restricted-syntax': 'off',
        'no-secrets/no-secrets': 'off',
        'security/detect-non-literal-regexp': 'off',
        'security/detect-non-literal-fs-filename': 'off',
        'sonarjs/no-duplicate-string': 'off',
        'unicorn/prefer-module': 'off',
        '@typescript-eslint/explicit-function-return-type': 'off',
        '@typescript-eslint/explicit-module-boundary-types': 'off',
      },
    },
  ],
};
