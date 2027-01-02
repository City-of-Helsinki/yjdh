# Changelog

## [2.6.0](https://github.com/City-of-Helsinki/yjdh/compare/kesaseteli-youth-v2.5.2...kesaseteli-youth-v2.6.0) (2027-01-02)


### Features

* **ks,youth:** Youth pin code request ([a5e3da3](https://github.com/City-of-Helsinki/yjdh/commit/a5e3da3ae13db6ad04a8b8d31b021733573a1cae))


### Bug Fixes

* **ks,backend:** Fixes on verification and validation ([e5368a0](https://github.com/City-of-Helsinki/yjdh/commit/e5368a06ed286a83a5dc5017755af6cb83bf107a))
* **ks,youth:** Fix migrations and linting issues ([a19a60d](https://github.com/City-of-Helsinki/yjdh/commit/a19a60d4d34d3e75071acb265dcbf84c1275124a))
* **ks,youth:** Improve PIN error handling, 403 redirect and tests ([15a4d38](https://github.com/City-of-Helsinki/yjdh/commit/15a4d3851a2e810ada5f8fac29a7d777328d91e2))
* **ks,youth:** Keep code form open on failed resend and auth tests ([00e407d](https://github.com/City-of-Helsinki/yjdh/commit/00e407dd8a99356f1c5c9680d35aa08eb466520a))


### Dependencies

* Upgrade next 16.4.1 to 16.5.2 ([38cad18](https://github.com/City-of-Helsinki/yjdh/commit/38cad182f5c38cc61bcbea81f1f0f17b93dc385d))

## [2.5.2](https://github.com/City-of-Helsinki/yjdh/compare/kesaseteli-youth-v2.5.1...kesaseteli-youth-v2.5.2) (2026-11-26)


### Dependencies

* Bump i18next from 25.10.10 to 26.3.4 in /frontend ([5d8d48d](https://github.com/City-of-Helsinki/yjdh/commit/5d8d48dbacd0838e892efcea8746f3daaa585a5a))
* Bump sentry/nextjs to 10.75.2 ([18d96f4](https://github.com/City-of-Helsinki/yjdh/commit/18d96f4dd1150ecd41cc02d70121be658c97166e))

## [2.5.1](https://github.com/City-of-Helsinki/yjdh/compare/kesaseteli-youth-v2.5.0...kesaseteli-youth-v2.5.1) (2026-10-20)


### Dependencies

* Next 16.4.1 critical patch Refs: RATY-401 ([1631241](https://github.com/City-of-Helsinki/yjdh/commit/163124197c5fd15ca8c263187528297705568c68))
* Upgrade next.js to 16.3.3 ([115efe2](https://github.com/City-of-Helsinki/yjdh/commit/115efe2b45a73947f142268b5291a1d21f9af299))

## [2.5.0](https://github.com/City-of-Helsinki/yjdh/compare/kesaseteli-youth-v2.4.0...kesaseteli-youth-v2.5.0) (2026-09-30)


### Features

* **ks,handler,youth:** Add assignee column and refactor lists ([b8580f5](https://github.com/City-of-Helsinki/yjdh/commit/b8580f5df0f7b086a42becfd6a01a94506ebd0d3))
* **ks,handler:** Unify employer application assignee box and status ([80dec8a](https://github.com/City-of-Helsinki/yjdh/commit/80dec8a02ad534235da55ad46ed548292a7e6c62))


### Bug Fixes

* **ks, youth:** Uniform response to ssn and email in use ([bca0510](https://github.com/City-of-Helsinki/yjdh/commit/bca05107a8576ba4f17b4bcf757015302da63cd0))

## [2.4.0](https://github.com/City-of-Helsinki/yjdh/compare/kesaseteli-youth-v2.3.1...kesaseteli-youth-v2.4.0) (2026-09-14)


### Features

* **frontend:** Upgrade React 19 and migrate JSX typings ([70d5fa4](https://github.com/City-of-Helsinki/yjdh/commit/70d5fa453fa446688700e22fef86f87935fe4f83))
* **ks,handler:** Add new employer application statuses & refactor ([da0a41a](https://github.com/City-of-Helsinki/yjdh/commit/da0a41aaeea8b870787291b5714100d5e68f8543))
* Migrate from react-query v3 to @tanstack/react-query v5 ([e374042](https://github.com/City-of-Helsinki/yjdh/commit/e374042c9f1dfe0ff63fee9d2ac1d50b185b3a19))
* Upgrade HDS to v6 and migrate ErrorSummary usage ([bc96633](https://github.com/City-of-Helsinki/yjdh/commit/bc96633c4d0f13cc59d813dbdfed6cc235cff580))


### Bug Fixes

* **frontend:** Restore error summary focus ([b0349ff](https://github.com/City-of-Helsinki/yjdh/commit/b0349ff48459ab42bf37ded148c797a190f1d3c0))
* **frontend:** Stabilize query side effects across frontend hooks ([ee8a9a7](https://github.com/City-of-Helsinki/yjdh/commit/ee8a9a71f79f52c9c150de80c64b7f0229ea2afb))


### Dependencies

* Upgrade styled-components to v6.1.19 ([2503799](https://github.com/City-of-Helsinki/yjdh/commit/25037994d6c5a4f118f107759b5b1ad60e410a0a))

## [2.3.1](https://github.com/City-of-Helsinki/yjdh/compare/kesaseteli-youth-v2.3.0...kesaseteli-youth-v2.3.1) (2026-08-24)


### Bug Fixes

* **ks:** Add required cookie groups to all cookie settings pages ([6c602a0](https://github.com/City-of-Helsinki/yjdh/commit/6c602a0c0fa82f7351a35ecd94c625e0706e1ba1))

## [2.3.0](https://github.com/City-of-Helsinki/yjdh/compare/kesaseteli-youth-v2.2.0...kesaseteli-youth-v2.3.0) (2026-08-18)


### Features

* **frontend:** Migrate package manager from yarn to pnpm ([51d2667](https://github.com/City-of-Helsinki/yjdh/commit/51d2667d40ff3f8f001c91da081ed3ac260ddb94))
* **ks,frontend:** Add csp headers to frontend ([900cbcb](https://github.com/City-of-Helsinki/yjdh/commit/900cbcb00187a41d65cabb24d1d4998b15e3f6a6))
* **ks,handler:** Redesign youth application view layout and alerts ([6dc5c76](https://github.com/City-of-Helsinki/yjdh/commit/6dc5c76939d0be9656465d936e1165382e7c2535))
* Upgrade Node.js to 24.18.1 ([e5e3896](https://github.com/City-of-Helsinki/yjdh/commit/e5e3896008a4b27866d149844bf3aaa268dd78f4))


### Bug Fixes

* **deps:** Declare i18next directly in each next app ([646de0e](https://github.com/City-of-Helsinki/yjdh/commit/646de0ec0dd50d1ab655a33d03f62852db7d8a74))
* **frontend:** Add React type deps and fix related typings ([d588cf3](https://github.com/City-of-Helsinki/yjdh/commit/d588cf383faa437de811f2e72e41d5532ad0fecb))
* **ks,backend:** Unblock django admin without widening global csp ([5b60c6b](https://github.com/City-of-Helsinki/yjdh/commit/5b60c6bad10f8d6bd75fb1bc1deaddd5b5b6aa66))
* **ks,frontend:** Configure missing required cookies to cookie consent ([82ed8e6](https://github.com/City-of-Helsinki/yjdh/commit/82ed8e6323ae05ce326082743eb35d820f771d9d))
* **ks,youth:** Fix browser tests and additional info form selection ([9367dd1](https://github.com/City-of-Helsinki/yjdh/commit/9367dd1fe417ba970fc415077b7d91e0ab4b8d1d))
* **ks:** Add missing and fix wrong favicons ([0d116d0](https://github.com/City-of-Helsinki/yjdh/commit/0d116d0054b160abca1e6fede0c34404ef9e28f8))


### Dependencies

* Bump next to 15.5.22 to patch security advisories ([940e56b](https://github.com/City-of-Helsinki/yjdh/commit/940e56b456b60b1e3103db04dd6f2470511a6bbf))

## [2.2.0](https://github.com/City-of-Helsinki/yjdh/compare/kesaseteli-youth-v2.1.0...kesaseteli-youth-v2.2.0) (2026-06-11)


### Features

* **ks,youth:** Integrate matomo to youth UI ([7589d6a](https://github.com/City-of-Helsinki/yjdh/commit/7589d6a1ca617d46c7931900186921d9bb73322a))


### Bug Fixes

* **ks,shared:** Fix ESLint errors in Matomo-related files ([e947011](https://github.com/City-of-Helsinki/yjdh/commit/e947011dbb65223699c9e93b8317a01a47324329))


### Dependencies

* **ks,shared:** Upgrade direct dependencies for security ([c7bd7af](https://github.com/City-of-Helsinki/yjdh/commit/c7bd7af3effcbc7e9cc4cb5a22d73cdd0973a48e))
* **ks:** Upgrade Sentry to v10 ([b269101](https://github.com/City-of-Helsinki/yjdh/commit/b269101eed021836b3dc23f82667d81ec2a72eda))
* **shared:** Upgrade nextjs to secure version 15.5.19 ([35e894b](https://github.com/City-of-Helsinki/yjdh/commit/35e894b33940c1477ea4e429eff9809ac801dc3d))

## [2.1.0](https://github.com/City-of-Helsinki/yjdh/compare/kesaseteli-youth-v2.0.1...kesaseteli-youth-v2.1.0) (2026-05-27)


### Features

* **ks,youth:** Upgrade hds-react to 5.0.0 in kesaseteli youth UI ([d82241b](https://github.com/City-of-Helsinki/yjdh/commit/d82241b4d28f9943a870ed2309f815445d9992a1))
* **youth:** Add school dropdown filtering and update tests ([11d0d6f](https://github.com/City-of-Helsinki/yjdh/commit/11d0d6f05f3c1e2d58fb0f30d13e110167d13978))

## [2.0.1](https://github.com/City-of-Helsinki/yjdh/compare/kesaseteli-youth-v2.0.0...kesaseteli-youth-v2.0.1) (2026-05-18)


### Bug Fixes

* **ks:** Generate readme for youth UI and handlers UI ([832c569](https://github.com/City-of-Helsinki/yjdh/commit/832c5692777388c6db0b36014dc81c1e9c38f509))

## [2.0.0](https://github.com/City-of-Helsinki/yjdh/compare/kesaseteli-youth-v1.5.2...kesaseteli-youth-v2.0.0) (2026-04-30)


### ⚠ BREAKING CHANGES

* **main:** upgrade Next.js from 14 to 15

### Features

* **benefit:** Enable cloud sentry Ref: HL-1631 HL-1635 ([9c2884d](https://github.com/City-of-Helsinki/yjdh/commit/9c2884d4c5d01c4d0c7d03977bd34f5ffb5509e2))
* **kesaseteli:** Update target group ages from 16 → 16/17 for year 2026 ([a59ac5e](https://github.com/City-of-Helsinki/yjdh/commit/a59ac5ead84407896c45c8035df6c98bf16a3f45))
* **ks,backend,frontend:** Prune & augment env example files ([d1e232a](https://github.com/City-of-Helsinki/yjdh/commit/d1e232a9bae6b41e8bb3549caae6b0f240938d60))
* **ks,backend,frontend:** Use .env.kesaseteli-&lt;app&gt; files ([246be9b](https://github.com/City-of-Helsinki/yjdh/commit/246be9bbfeebc2119238adbaca0d6eff07c27bac))
* **ks,frontend:** Add matomo & cookie consent to employer & youth UIs ([4be9366](https://github.com/City-of-Helsinki/yjdh/commit/4be936621bd5e75e8e841d7f4ec651d6842d6697))
* **ks,youth:** Application not open when config not available ([7267b98](https://github.com/City-of-Helsinki/yjdh/commit/7267b985bba59a1f9e52f39b3b743177292c8bfe))
* **ks,youth:** Target group field in youth application ([e88dfe9](https://github.com/City-of-Helsinki/yjdh/commit/e88dfe95fbd08902768e5a5169c74d97a0355d1a))
* **main:** Upgrade to Next.js 15 ([#3810](https://github.com/City-of-Helsinki/yjdh/issues/3810)) ([4ee66b2](https://github.com/City-of-Helsinki/yjdh/commit/4ee66b2cad3183adcee5917ee04838e0aa723107))
* Use common ci wokflow for frontend HL-1637 ([#3778](https://github.com/City-of-Helsinki/yjdh/issues/3778)) ([c5dbf70](https://github.com/City-of-Helsinki/yjdh/commit/c5dbf7011bef2042f69d515908a45e571d74bf25))


### Bug Fixes

* Axios dependencies ([ab6edd6](https://github.com/City-of-Helsinki/yjdh/commit/ab6edd69a2fa7826bf8621e55824ab57fa5811a7))
* **frontend,all:** Fix use of env vars in /frontend/next.config.js ([2094a07](https://github.com/City-of-Helsinki/yjdh/commit/2094a077c86b575721cf106258494fededcbaad7))
* **ks,shared:** Update axios for consistency and fix Nock test setup ([dec1979](https://github.com/City-of-Helsinki/yjdh/commit/dec19798c171cc6bcfbe3866f24d74525c9f1692))
* **ks,youth:** Fix routing tests following shared useGoToPage changes ([2ffecca](https://github.com/City-of-Helsinki/yjdh/commit/2ffeccac138cacb001d0ec662274d05a5e801050))
* **ks:** Remove unnecessary "julkaisuun" word from form legends ([906c102](https://github.com/City-of-Helsinki/yjdh/commit/906c102bd910c0a83565b8fb1f6d9023d65328e5))
* **ks:** Youth form description should have dynamic voucher value ([0e51c3f](https://github.com/City-of-Helsinki/yjdh/commit/0e51c3fc85e6745f6fe967f020a740303d2d365c))
* **testcafe:** Use --disable-features=LocalNetworkAccessChecks ([1ef2407](https://github.com/City-of-Helsinki/yjdh/commit/1ef24070639929c35aba69133908206829616837))
* Update axios ([6563e30](https://github.com/City-of-Helsinki/yjdh/commit/6563e301a7249dbfdef95955383a9f33aa71e4d5))


### Dependencies

* Update axios versions ([#3907](https://github.com/City-of-Helsinki/yjdh/issues/3907)) ([ea68ee2](https://github.com/City-of-Helsinki/yjdh/commit/ea68ee2d060637682659fd42d0df67f7cd9bfad8))

## [1.5.2](https://github.com/City-of-Helsinki/yjdh/compare/kesaseteli-youth-v1.5.1...kesaseteli-youth-v1.5.2) (2025-06-30)


### Bug Fixes

* **kesaseteli:** Accessibility statement link ([198a6d5](https://github.com/City-of-Helsinki/yjdh/commit/198a6d5f60e6b4ed77e44e2d466712f20e37afbe))
* **kesaseteli:** Change "nuorten.helsinki" links to "nuorten.hel.fi" ([433f064](https://github.com/City-of-Helsinki/yjdh/commit/433f064169250a15bae3ec9ffafe71d946dc0577))
* **kesaseteli:** Fix register information PDF-link in footer ([2cebdfc](https://github.com/City-of-Helsinki/yjdh/commit/2cebdfc3885ae8b1256d72ea7fa73481fabd46c5))
* **kesaseteli:** Privacy policy renamed same as title of related doc ([dbc21fe](https://github.com/City-of-Helsinki/yjdh/commit/dbc21fe986cc78a28f46339ddc92f56080899b7c))
* **kesaseteli:** Swedish common translations to youth app ([270fbed](https://github.com/City-of-Helsinki/yjdh/commit/270fbed6e9d4e413d3ef4daf41e4ec1db40f79a5))
* **kesaseteli:** Terms of service term renamed and link changed ([bbc52d0](https://github.com/City-of-Helsinki/yjdh/commit/bbc52d0202dd71948f413d1802eee3d0d9b9cc36))
* **kesaseteli:** Use lang specific accessibility statement url ([f04c7e2](https://github.com/City-of-Helsinki/yjdh/commit/f04c7e2857a0fe8a5687654dd0af4ec0feae147c))

## [1.5.1](https://github.com/City-of-Helsinki/yjdh/compare/kesaseteli-youth-v1.5.0...kesaseteli-youth-v1.5.1) (2025-06-23)


### Bug Fixes

* Upgrade vulnerable Next.js version ([35259be](https://github.com/City-of-Helsinki/yjdh/commit/35259be9f183beb45638514c612e8d7829eff4da))

## [1.5.0](https://github.com/City-of-Helsinki/yjdh/compare/kesaseteli-youth-v1.4.0...kesaseteli-youth-v1.5.0) (2025-04-28)


### Features

* Make "yarn dev" crossplatform in kesaseteli handler/employer/youth ([46c8d86](https://github.com/City-of-Helsinki/yjdh/commit/46c8d864130172d2010f27adf0b3685409aaf969))
* Upgrade Node to v22.13.1 HL-1583 ([6093cdd](https://github.com/City-of-Helsinki/yjdh/commit/6093cdde2bf6b29517093a08d505ee0a0ca750e0))


### Bug Fixes

* Bump nextjs version ([#3332](https://github.com/City-of-Helsinki/yjdh/issues/3332)) ([8c8935d](https://github.com/City-of-Helsinki/yjdh/commit/8c8935df53c61546fb1909da6bc1e1f6e9b8a1d3))
* Chrome v130 crashes on startup ([#3450](https://github.com/City-of-Helsinki/yjdh/issues/3450)) ([cad4466](https://github.com/City-of-Helsinki/yjdh/commit/cad44663f83bf1a90f4158c68c4f8b4a069ccfe8))

## [1.4.0](https://github.com/City-of-Helsinki/yjdh/compare/kesaseteli-youth-v1.3.0...kesaseteli-youth-v1.4.0) (2024-07-27)


### Features

* **ks-handler:** Add UI for creating youth application without SSN ([e46958c](https://github.com/City-of-Helsinki/yjdh/commit/e46958cdee39abc3fd5c2fada5e2b2e894e8be95))


### Bug Fixes

* **frontend:** Don't use cross-env in scripts, didn't work in pipelines ([628d466](https://github.com/City-of-Helsinki/yjdh/commit/628d466c58fbbff7bf79e11f92a89ef9a2822439))
* **frontend:** Use cross-env in scripts to make them cross-platform ([7307e57](https://github.com/City-of-Helsinki/yjdh/commit/7307e5797d6b0a0bc24eded97d6724a5724a4547))
* Incorrect iban generation; kiss with file uploads ([#3057](https://github.com/City-of-Helsinki/yjdh/issues/3057)) ([b9b3810](https://github.com/City-of-Helsinki/yjdh/commit/b9b38101282a2d48216ea7123e6eb8e8075e5a2c))
* Try fixing failing tests ([#2952](https://github.com/City-of-Helsinki/yjdh/issues/2952)) ([3353dc8](https://github.com/City-of-Helsinki/yjdh/commit/3353dc84ce83906c4fe0bb8e4300b9a56640e47d))

## [1.3.0](https://github.com/City-of-Helsinki/yjdh/compare/kesaseteli-youth-v1.2.0...kesaseteli-youth-v1.3.0) (2024-02-14)


### Features

* Permit more names in frontend NAMES_REGEX, update tests ([6b0e8b0](https://github.com/City-of-Helsinki/yjdh/commit/6b0e8b021db21c42bf44ace0827186abd1ec1625))
* **shared:** Add type for autoComplete property in React ([02df04c](https://github.com/City-of-Helsinki/yjdh/commit/02df04c707d4f6930663f6ce9bbc6cfac3ec1b4b))

## [1.2.0](https://github.com/City-of-Helsinki/yjdh/compare/kesaseteli-youth-v1.1.1...kesaseteli-youth-v1.2.0) (2024-01-29)


### Features

* Don't autocomplete youth/employee's personally identifiable fields ([22a581d](https://github.com/City-of-Helsinki/yjdh/commit/22a581de28358bbfd4d42fb5f2b2a70e86bc9d5a))
* **kesaseteli:** Update summer voucher price for year 2024 to 350e ([22ae6aa](https://github.com/City-of-Helsinki/yjdh/commit/22ae6aa3f3789638aa32edc18b2af49558a948e0))
* **kesaseteli:** Update target groups for year 2024, update tests ([6a527ba](https://github.com/City-of-Helsinki/yjdh/commit/6a527badb87ee83302541cdd82a2391fac149821))

## [1.1.1](https://github.com/City-of-Helsinki/yjdh/compare/kesaseteli-youth-v1.1.0...kesaseteli-youth-v1.1.1) (2024-01-15)


### Bug Fixes

* Upgrade all Finnish SSN related code to support new format ([490fd61](https://github.com/City-of-Helsinki/yjdh/commit/490fd610a11ac9eef0a181350b1a1af4c232a566))

## [1.1.0](https://github.com/City-of-Helsinki/yjdh/compare/kesaseteli-youth-v1.0.0...kesaseteli-youth-v1.1.0) (2023-12-13)


### Features

* **ks-employer-frontend:** Autofill employee data ([f1258f6](https://github.com/City-of-Helsinki/yjdh/commit/f1258f6889ac6dd97fe5e3c621795dbfa2b3a0d8))
* Update finnish-ssn to 2.1.1 (HL-662) ([#2439](https://github.com/City-of-Helsinki/yjdh/issues/2439)) ([caad473](https://github.com/City-of-Helsinki/yjdh/commit/caad47333be57fd04c5fe57272f1b0832fad46e5))


### Bug Fixes

* Downgrade kesaseteli ssn library as the ks is not compliant yet ([#2481](https://github.com/City-of-Helsinki/yjdh/issues/2481)) ([c3756a3](https://github.com/City-of-Helsinki/yjdh/commit/c3756a3000e2d4174c0cb57a0fa609d377a83793))
