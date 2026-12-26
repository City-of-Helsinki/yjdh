# Changelog

## [5.5.3](https://github.com/City-of-Helsinki/yjdh/compare/benefit-handler-v5.5.2...benefit-handler-v5.5.3) (2026-12-26)


### Dependencies

* Upgrade next 16.4.1 to 16.5.2 ([38cad18](https://github.com/City-of-Helsinki/yjdh/commit/38cad182f5c38cc61bcbea81f1f0f17b93dc385d))

## [5.5.2](https://github.com/City-of-Helsinki/yjdh/compare/benefit-handler-v5.5.1...benefit-handler-v5.5.2) (2026-11-26)


### Bug Fixes

* **bf-handler:** Alterations page auth query Refs: HL-1876 ([33c99ed](https://github.com/City-of-Helsinki/yjdh/commit/33c99ed3e3bb4d3b86eb18fa4521a4b7b2238f2d))
* **bf-handler:** Alterations query authenticated Refs: HL-1876 ([84af5e5](https://github.com/City-of-Helsinki/yjdh/commit/84af5e5b2a4d6390a768c6c33851cbee26352235))
* Only major sonar fixes ([5e8512c](https://github.com/City-of-Helsinki/yjdh/commit/5e8512c837955675abdc682a77af951c8e38941c))


### Dependencies

* Bump i18next from 25.10.10 to 26.3.4 in /frontend ([5d8d48d](https://github.com/City-of-Helsinki/yjdh/commit/5d8d48dbacd0838e892efcea8746f3daaa585a5a))
* Bump sentry/nextjs to 10.75.2 ([18d96f4](https://github.com/City-of-Helsinki/yjdh/commit/18d96f4dd1150ecd41cc02d70121be658c97166e))

## [5.5.1](https://github.com/City-of-Helsinki/yjdh/compare/benefit-handler-v5.5.0...benefit-handler-v5.5.1) (2026-11-02)


### Dependencies

* **benefit:** Sentry-cli Refs: RATY-432 ([7b75cf7](https://github.com/City-of-Helsinki/yjdh/commit/7b75cf7fc4d9f359dc87e70aa5d4da6b946e5b28))

## [5.5.0](https://github.com/City-of-Helsinki/yjdh/compare/benefit-handler-v5.4.2...benefit-handler-v5.5.0) (2026-10-15)


### Features

* **frontend:** Migrate package manager from yarn to pnpm ([51d2667](https://github.com/City-of-Helsinki/yjdh/commit/51d2667d40ff3f8f001c91da081ed3ac260ddb94))
* **frontend:** Replace react-input-mask with Maskito across apps ([566bb92](https://github.com/City-of-Helsinki/yjdh/commit/566bb9230ae03f65bdb7a259e47984a96e1f39f4))
* **frontend:** Upgrade React 19 and migrate JSX typings ([70d5fa4](https://github.com/City-of-Helsinki/yjdh/commit/70d5fa453fa446688700e22fef86f87935fe4f83))
* Migrate from react-query v3 to @tanstack/react-query v5 ([e374042](https://github.com/City-of-Helsinki/yjdh/commit/e374042c9f1dfe0ff63fee9d2ac1d50b185b3a19))
* Upgrade HDS to v6 and migrate ErrorSummary usage ([bc96633](https://github.com/City-of-Helsinki/yjdh/commit/bc96633c4d0f13cc59d813dbdfed6cc235cff580))


### Bug Fixes

* Add react-i18next to app runtimes and clean root workspace config ([b4a8d3c](https://github.com/City-of-Helsinki/yjdh/commit/b4a8d3cb82756cd4f4b270a65d4eed8d40f96b08))
* **benefit-handler:** Preserve rapid consent selections ([453024b](https://github.com/City-of-Helsinki/yjdh/commit/453024b826e4c4b8850eb308fae39365771d8514))
* **benefit:** Prevent consent checkbox race in handler form ([fcf39ae](https://github.com/City-of-Helsinki/yjdh/commit/fcf39ae80c096cef0305e2fa0942ceca669ebb40))
* **benefit:** Prevent duplicate message error toasts ([159f62f](https://github.com/City-of-Helsinki/yjdh/commit/159f62f691238df4dcee6b60c7b34921c7047aaa))
* **bf-handler:** Fix S6478 inline component definitions in table columns ([508303e](https://github.com/City-of-Helsinki/yjdh/commit/508303e70fc53c3492f9b85b54d2183977440aed))
* **bf-handler:** Memoize context provider values ([3281ed8](https://github.com/City-of-Helsinki/yjdh/commit/3281ed8946a62f4c63191fadc728f640ee83a37a))
* **bf-handler:** Remove useless void operator from useApplicationForm ([ca4f3f9](https://github.com/City-of-Helsinki/yjdh/commit/ca4f3f97d045391d0a4c4e9db7c82b8280e71788))
* **bf-handler:** Replace bare globals with Number.* equivalents ([1469c45](https://github.com/City-of-Helsinki/yjdh/commit/1469c45f2e308185c36ba3acb239b51e5c1a75c7))
* **bf-handler:** Rewrite groupCalculatorRows loop to fix S1994 ([8c902a6](https://github.com/City-of-Helsinki/yjdh/commit/8c902a6b0324c3b22e5df31419fb1e154648c5d3))
* **bf:** Fix Sentry edge runtime configuration ([accb89b](https://github.com/City-of-Helsinki/yjdh/commit/accb89b392c0780aa990585d3287878811c0aa40))
* **deps:** Declare i18next directly in each next app ([646de0e](https://github.com/City-of-Helsinki/yjdh/commit/646de0ec0dd50d1ab655a33d03f62852db7d8a74))
* Enhance test coverage ([c13dee8](https://github.com/City-of-Helsinki/yjdh/commit/c13dee8f39f4ffd6c3caf6288873d0a0556318b7))
* **frontend:** Add React type deps and fix related typings ([d588cf3](https://github.com/City-of-Helsinki/yjdh/commit/d588cf383faa437de811f2e72e41d5532ad0fecb))
* **frontend:** Resolve lint and type issues ([78f3c0d](https://github.com/City-of-Helsinki/yjdh/commit/78f3c0d8b96c415297a0d656f33712557e639bbe))
* **frontend:** Stabilize query side effects across frontend hooks ([ee8a9a7](https://github.com/City-of-Helsinki/yjdh/commit/ee8a9a71f79f52c9c150de80c64b7f0229ea2afb))
* **handler:** Skip login redirect when already on login page ([8f9f8f7](https://github.com/City-of-Helsinki/yjdh/commit/8f9f8f7b35f6bdafb2c49f17214fb07e52c0bbf1))
* Resolve handler build failure from cross-app import ([8d2671d](https://github.com/City-of-Helsinki/yjdh/commit/8d2671d8944cce4154192e242678b3edfffa3baa))
* Restore Sentry reporting for query failures ([c3d7337](https://github.com/City-of-Helsinki/yjdh/commit/c3d7337678e4757d6a8eab7aa022f06590c2fad3))
* Separate batch query cache entries ([2ab7fd0](https://github.com/City-of-Helsinki/yjdh/commit/2ab7fd0a9d8ab6abbb02219fa92fcbee83e0d495))


### Dependencies

* Bump dompurify to &gt;=3.4.11 to fix ALLOWED_ATTR pollution ([7c92929](https://github.com/City-of-Helsinki/yjdh/commit/7c929297f1a8356acaeab5c1faa02a8684be7bdf))
* Bump dompurify to 3.4.13 for detached-subtree XSS ([ed0c61c](https://github.com/City-of-Helsinki/yjdh/commit/ed0c61cdcd87c2279d9a2c33e61fff41ddad22f7))
* Bump next to 15.5.22 to patch security advisories ([940e56b](https://github.com/City-of-Helsinki/yjdh/commit/940e56b456b60b1e3103db04dd6f2470511a6bbf))
* Next 16.4.1 critical patch Refs: RATY-401 ([1631241](https://github.com/City-of-Helsinki/yjdh/commit/163124197c5fd15ca8c263187528297705568c68))
* Upgrade @types/react to 19.2.18 and fix type compatibility ([fe768b0](https://github.com/City-of-Helsinki/yjdh/commit/fe768b0baa591a3151898c9b41a47a1958837f35))
* Upgrade next.js to 16.3.3 ([115efe2](https://github.com/City-of-Helsinki/yjdh/commit/115efe2b45a73947f142268b5291a1d21f9af299))
* Upgrade styled-components to v6.1.19 ([2503799](https://github.com/City-of-Helsinki/yjdh/commit/25037994d6c5a4f118f107759b5b1ad60e410a0a))

## [5.4.2](https://github.com/City-of-Helsinki/yjdh/compare/benefit-handler-v5.4.1...benefit-handler-v5.4.2) (2026-06-30)


### Bug Fixes

* **benefit:** Update readme to trigger release-please ([3370b9d](https://github.com/City-of-Helsinki/yjdh/commit/3370b9da2b45f7288c7d941ea684ac35c6cdf8df))

## [5.4.1](https://github.com/City-of-Helsinki/yjdh/compare/benefit-handler-v5.4.0...benefit-handler-v5.4.1) (2026-06-25)


### Bug Fixes

* **bf:** Fixes to main from pre-commit complains ([201c961](https://github.com/City-of-Helsinki/yjdh/commit/201c961879daf82c731aba08c4e66679b6277a02))
* **bf:** Preserve old terms in applic. approvals ([fa42b5b](https://github.com/City-of-Helsinki/yjdh/commit/fa42b5bd22548baaa23b2ec4d91c86924e9f4c14))

## [5.4.0](https://github.com/City-of-Helsinki/yjdh/compare/benefit-handler-v5.3.0...benefit-handler-v5.4.0) (2026-06-23)


### Features

* **benefit:** New fields for handler ([a197bde](https://github.com/City-of-Helsinki/yjdh/commit/a197bde18b6edb86ad381e86ce33defbc07cf55d))
* **benefit:** New fields to handler review ([5ccaf92](https://github.com/City-of-Helsinki/yjdh/commit/5ccaf927ac9ff6e6824f1b5ad433da366f41434b))
* **benefit:** Pdf dl button,archived applications ([4bfdb65](https://github.com/City-of-Helsinki/yjdh/commit/4bfdb6513191544a7fcb445e41f8e8bfe633309b))
* **benefit:** Remove 2nd sum from instalments ([8c7cb91](https://github.com/City-of-Helsinki/yjdh/commit/8c7cb913141dca1096c4b035d7d71f814badccce))
* **benefit:** Test for usedownloadapplicationpdf ([3306e7e](https://github.com/City-of-Helsinki/yjdh/commit/3306e7e61aa22d4d846fe3bce63bac8e8081c23a))


### Bug Fixes

* **benefit:** Review fixes ([a18bae4](https://github.com/City-of-Helsinki/yjdh/commit/a18bae4e5ce980c5d0895256c23753a9f82dab7e))
* **bf:** Ensure pdf download works in all browsers ([639ad9b](https://github.com/City-of-Helsinki/yjdh/commit/639ad9b84df6a51b5d5b28ea87581000b2dc4d88))
* **ks,shared:** Upgrade ibantools & validate IBAN ([eb9eba0](https://github.com/City-of-Helsinki/yjdh/commit/eb9eba0a1ebce0615ba038ee4dc13379d04434bd))

## [5.3.0](https://github.com/City-of-Helsinki/yjdh/compare/benefit-handler-v5.2.1...benefit-handler-v5.3.0) (2026-06-22)


### Features

* **benefit:** De minimis with radio buttons ([4e031a0](https://github.com/City-of-Helsinki/yjdh/commit/4e031a031f33460d5d41a146464f896f3ea50a23))
* **benefit:** Error toast for failing tol code ([1489c62](https://github.com/City-of-Helsinki/yjdh/commit/1489c6210f3336d76129fbd74a6c6b171972b1d6))
* **benefit:** Test for manual industrycode update ([1dc82f1](https://github.com/City-of-Helsinki/yjdh/commit/1dc82f16a7f6d6edcfbdb6b680fd6628fd43d663))
* **benefit:** Tol-code helper text ([3bfb97a](https://github.com/City-of-Helsinki/yjdh/commit/3bfb97a21e6f4af1b8461b58cc231fca7dd8f9ed))
* **benefit:** Tol-code type and handler API endpoint ([9c45021](https://github.com/City-of-Helsinki/yjdh/commit/9c45021c625788dc02bde910bf8128e4b593e31a))
* **benefit:** Trim tol code input ([e7a4850](https://github.com/City-of-Helsinki/yjdh/commit/e7a48500356a25c62af7b02668087f46e1c1c6d0))


### Bug Fixes

* **benefit:** Add delay to failing test ([f1f06d2](https://github.com/City-of-Helsinki/yjdh/commit/f1f06d225063c8ed7c772b24e4808d51dc2303a2))
* **benefit:** OnChange/onBlur race condition fix ([fdfa72f](https://github.com/City-of-Helsinki/yjdh/commit/fdfa72f46826255fa3428798ab38fff6bffceff4))

## [5.2.1](https://github.com/City-of-Helsinki/yjdh/compare/benefit-handler-v5.2.0...benefit-handler-v5.2.1) (2026-06-12)


### Bug Fixes

* **benefit:** Apprenticeship decoupling from pay subsidy ([1f546c5](https://github.com/City-of-Helsinki/yjdh/commit/1f546c5980b0472af4ef21c8c9f7695e0f3ae1c7))
* **benefit:** Normalize undefined granted subsidy ([db6ff35](https://github.com/City-of-Helsinki/yjdh/commit/db6ff3570c386725b134307df85462fd9991be25))


### Dependencies

* **benefit,shared:** Upgrade direct dependencies ([f107e93](https://github.com/City-of-Helsinki/yjdh/commit/f107e938b5c6fdbd08d12cc370db4d85bd0d8e48))
* **shared:** Upgrade nextjs to secure version 15.5.19 ([35e894b](https://github.com/City-of-Helsinki/yjdh/commit/35e894b33940c1477ea4e429eff9809ac801dc3d))

## [5.2.0](https://github.com/City-of-Helsinki/yjdh/compare/benefit-handler-v5.1.0...benefit-handler-v5.2.0) (2026-06-01)


### Features

* **benefit,handler:** Upgrade hds-react to 5.0.0 ([10b7e32](https://github.com/City-of-Helsinki/yjdh/commit/10b7e32e305985862ae9d0896ad3d09eccaaf697))
* **benefit:** Applications with requested payslips ([4dc99a5](https://github.com/City-of-Helsinki/yjdh/commit/4dc99a5319abc4b96bb98530e83773cc87dbfaac))
* **benefit:** Handler ui changes for new fields ([0d5e791](https://github.com/City-of-Helsinki/yjdh/commit/0d5e791ed728bab089f035ebd8a4f89402ddb38f))
* **benefit:** Minor alterations to UI ([668937d](https://github.com/City-of-Helsinki/yjdh/commit/668937d769ab5cfb743e9f54e66c84076c25aeb4))


### Bug Fixes

* **benefit:** Empty strings removed from new translations ([436af21](https://github.com/City-of-Helsinki/yjdh/commit/436af217611f8566e588885e11bc3f0f44b0b8e2))
* **benefit:** Fix accordion component styling and size prop ([5354f46](https://github.com/City-of-Helsinki/yjdh/commit/5354f46eedb0ce31e3f998f08635f9e2cb4475d8))
* **benefit:** Fixes from copilot ([8e066ec](https://github.com/City-of-Helsinki/yjdh/commit/8e066ecf4011ac8c721b24b2de9f65bd905b53fe))
* **benefit:** Handler number of employees normalization ([04383f2](https://github.com/City-of-Helsinki/yjdh/commit/04383f2f3d0bd3c5fa2801507b8b1be6540b50aa))
* **benefit:** Set APPLICATION_START_DATE to start of current date ([7007471](https://github.com/City-of-Helsinki/yjdh/commit/7007471c446ddcd602c4577b43336da0308636ee))
* **benefit:** Small fixes to handler ui ([0c305c2](https://github.com/City-of-Helsinki/yjdh/commit/0c305c2bd58037895fe1a160002654f5540ec7ff))
* **benefit:** Update tag selector styles for HDS CSS modules ([a575f12](https://github.com/City-of-Helsinki/yjdh/commit/a575f123a07c0620537810fa664674600cd6fb2e))
* **shared-modal:** Use Extract for dialog-compatible variants ([7e1855d](https://github.com/City-of-Helsinki/yjdh/commit/7e1855d35298de8d8a61eaf3e38890b20860c40c))


### Dependencies

* Bump uuid from 8.3.2 to 14.0.0 in /frontend ([#4020](https://github.com/City-of-Helsinki/yjdh/issues/4020)) ([a7162b2](https://github.com/City-of-Helsinki/yjdh/commit/a7162b2e04aa8f2d93d6bf26b1c5613b5048a127))

## [5.1.0](https://github.com/City-of-Helsinki/yjdh/compare/benefit-handler-v5.0.1...benefit-handler-v5.1.0) (2026-04-29)


### Features

* **benefit:** Created tests ([62969c4](https://github.com/City-of-Helsinki/yjdh/commit/62969c43dd6e339ac6cac44ce2691d6b3efa34ea))
* **benefit:** Paid salaries to handler view ([189526c](https://github.com/City-of-Helsinki/yjdh/commit/189526c997f46a41e357a868c14b9bd67971793e))
* **benefit:** Tests and fix to buttons ([9cea826](https://github.com/City-of-Helsinki/yjdh/commit/9cea8269f1e4a58a620c734dec2f27bb77fbfae3))


### Bug Fixes

* **benefit:** Fixes to file input and serializer ([1027fe2](https://github.com/City-of-Helsinki/yjdh/commit/1027fe2b9f5719af10e9ac13423c5f56d2f70570))
* **benefit:** Handling assurance, payslips and button visibility ([1f24d2b](https://github.com/City-of-Helsinki/yjdh/commit/1f24d2bb9baaa3780ed0136426836416b7acd295))

## [5.0.1](https://github.com/City-of-Helsinki/yjdh/compare/benefit-handler-v5.0.0...benefit-handler-v5.0.1) (2026-04-22)


### Bug Fixes

* 403 errors on language change HL-1777 ([#3985](https://github.com/City-of-Helsinki/yjdh/issues/3985)) ([4b6b982](https://github.com/City-of-Helsinki/yjdh/commit/4b6b982f991e715e4c514ecba7f2f66255b87675))
* **benefit:** Due date changing label fixed ([265952c](https://github.com/City-of-Helsinki/yjdh/commit/265952c3a19ee4551f2b1ea49d840052afa96c08))
* **benefit:** Fix test for reintroduced signer section ([5871045](https://github.com/City-of-Helsinki/yjdh/commit/5871045bbda527809cc88c595717e33da7e6fe84))
* **benefit:** Reintroduce signer section ([6dabbce](https://github.com/City-of-Helsinki/yjdh/commit/6dabbce8fc308eacba519d310a8c0a0d53a8bc49))

## [5.0.0](https://github.com/City-of-Helsinki/yjdh/compare/benefit-handler-v4.14.0...benefit-handler-v5.0.0) (2026-04-10)


### ⚠ BREAKING CHANGES

* **main:** upgrade Next.js from 14 to 15

### Features

* **main:** Upgrade to Next.js 15 ([#3810](https://github.com/City-of-Helsinki/yjdh/issues/3810)) ([4ee66b2](https://github.com/City-of-Helsinki/yjdh/commit/4ee66b2cad3183adcee5917ee04838e0aa723107))


### Bug Fixes

* Add support for new shared OIDC login ([39b45fb](https://github.com/City-of-Helsinki/yjdh/commit/39b45fbd3cae360d4d622cc6bafe5d8069f9a8ed))

## [4.14.0](https://github.com/City-of-Helsinki/yjdh/compare/benefit-handler-v4.13.1...benefit-handler-v4.14.0) (2026-03-19)


### Features

* **benefit:** New actions for instalments ([9777640](https://github.com/City-of-Helsinki/yjdh/commit/977764040c50bfd68297ba5be5741a3e351b8ca2))
* **benefit:** New states for instalments ([124ab1f](https://github.com/City-of-Helsinki/yjdh/commit/124ab1ffa9eabec36f5528d3aee2285a0ae6624d))
* **benefit:** Set default value for date picker ([09494c7](https://github.com/City-of-Helsinki/yjdh/commit/09494c76eeb765b61825b88f1689ae1cb0fcea6a))
* **benefit:** Test for changing date ([6676462](https://github.com/City-of-Helsinki/yjdh/commit/66764626a85c605582c44b58a0d2764c4276c387))


### Bug Fixes

* **benefit:** Corrected states for instalment actions ([d168935](https://github.com/City-of-Helsinki/yjdh/commit/d168935dc3b5194037edf178d758b5d37c262b09))
* **benefit:** Fixed frontend test ([f1a463c](https://github.com/City-of-Helsinki/yjdh/commit/f1a463c23bf32d2bf5f7dc0c3bfd7352321b2535))
* **benefit:** Fixes according to review ([aa9ee8a](https://github.com/City-of-Helsinki/yjdh/commit/aa9ee8a24b5628420084217d5726420ac1c7c8a9))
* **benefit:** Fixes from Sentry bot and refactoring ([b7beef3](https://github.com/City-of-Helsinki/yjdh/commit/b7beef33058fd5210954b9d5db915ddd2175d883))
* **benefit:** Remove 2nd sum ([578e206](https://github.com/City-of-Helsinki/yjdh/commit/578e2060ac1aa6a8d6c2cef3264020833f476dcf))
* **frontend,all:** Fix use of env vars in /frontend/next.config.js ([2094a07](https://github.com/City-of-Helsinki/yjdh/commit/2094a077c86b575721cf106258494fededcbaad7))


### Dependencies

* Update axios versions ([#3907](https://github.com/City-of-Helsinki/yjdh/issues/3907)) ([ea68ee2](https://github.com/City-of-Helsinki/yjdh/commit/ea68ee2d060637682659fd42d0df67f7cd9bfad8))

## [4.13.1](https://github.com/City-of-Helsinki/yjdh/compare/benefit-handler-v4.13.0...benefit-handler-v4.13.1) (2026-02-17)


### Bug Fixes

* **benefit:** Applications show up on wrong tab ([bcadd21](https://github.com/City-of-Helsinki/yjdh/commit/bcadd21d18bfc6c2c82a688e684d1c6f9fc308c9))
* **benefit:** Number of applications is zero ([282f1ad](https://github.com/City-of-Helsinki/yjdh/commit/282f1ad00d61da42319e5bc34800b2474a4fab77))

## [4.13.0](https://github.com/City-of-Helsinki/yjdh/compare/benefit-handler-v4.12.0...benefit-handler-v4.13.0) (2026-01-12)


### Features

* Use common ci wokflow for frontend HL-1637 ([#3778](https://github.com/City-of-Helsinki/yjdh/issues/3778)) ([c5dbf70](https://github.com/City-of-Helsinki/yjdh/commit/c5dbf7011bef2042f69d515908a45e571d74bf25))


### Bug Fixes

* Check authentication before calling for messages ([11391ed](https://github.com/City-of-Helsinki/yjdh/commit/11391ed2aa88ae6c15dd21b8be51b7fa1e3e2804))

## [4.12.0](https://github.com/City-of-Helsinki/yjdh/compare/benefit-handler-v4.11.1...benefit-handler-v4.12.0) (2025-12-15)


### Features

* Increase max override monthly benefit ([68431a5](https://github.com/City-of-Helsinki/yjdh/commit/68431a5ebad0e60f901a55bc749e37a72e1555df))

## [4.11.1](https://github.com/City-of-Helsinki/yjdh/compare/benefit-handler-v4.11.0...benefit-handler-v4.11.1) (2025-12-10)


### Dependencies

* **benefit:** Upgrade @sentry/nextjs @sentry/browser to latest ([6cea0cf](https://github.com/City-of-Helsinki/yjdh/commit/6cea0cf8f45659a2e338f514c5d5bf719f53733a))

## [4.11.0](https://github.com/City-of-Helsinki/yjdh/compare/benefit-handler-v4.10.1...benefit-handler-v4.11.0) (2025-12-04)


### Features

* **benefit:** Enable cloud sentry Ref: HL-1631 HL-1635 ([9c2884d](https://github.com/City-of-Helsinki/yjdh/commit/9c2884d4c5d01c4d0c7d03977bd34f5ffb5509e2))


### Bug Fixes

* **benefit:** Benefit handler install @sentry/nextjs Ref: HL-1631 ([9e4b5b5](https://github.com/City-of-Helsinki/yjdh/commit/9e4b5b5c1fe78080e45428150c61650c1a03ed0e))
* **benefit:** Cloud sentry config fixes Ref: HL-1631 ([9e4b5b5](https://github.com/City-of-Helsinki/yjdh/commit/9e4b5b5c1fe78080e45428150c61650c1a03ed0e))
* **benefit:** Cloud sentry migration fixes Ref: HL-1631 ([9e4b5b5](https://github.com/City-of-Helsinki/yjdh/commit/9e4b5b5c1fe78080e45428150c61650c1a03ed0e))
* **benefit:** Import benefit shared sentry config Ref: HL-1631 ([9e4b5b5](https://github.com/City-of-Helsinki/yjdh/commit/9e4b5b5c1fe78080e45428150c61650c1a03ed0e))
* **benefit:** Parse CSP policy correctly Ref: HL-1631 ([9e4b5b5](https://github.com/City-of-Helsinki/yjdh/commit/9e4b5b5c1fe78080e45428150c61650c1a03ed0e))
* **benefit:** Sentry-config lint issue Ref: HL-1631 ([9e4b5b5](https://github.com/City-of-Helsinki/yjdh/commit/9e4b5b5c1fe78080e45428150c61650c1a03ed0e))
* **benefit:** Separate cloud sentry config Ref: HL-1631 ([9e4b5b5](https://github.com/City-of-Helsinki/yjdh/commit/9e4b5b5c1fe78080e45428150c61650c1a03ed0e))
* **testcafe:** Use --disable-features=LocalNetworkAccessChecks ([1ef2407](https://github.com/City-of-Helsinki/yjdh/commit/1ef24070639929c35aba69133908206829616837))

## [4.10.1](https://github.com/City-of-Helsinki/yjdh/compare/benefit-handler-v4.10.0...benefit-handler-v4.10.1) (2025-06-23)


### Bug Fixes

* Upgrade vulnerable Next.js version ([35259be](https://github.com/City-of-Helsinki/yjdh/commit/35259be9f183beb45638514c612e8d7829eff4da))

## [4.10.0](https://github.com/City-of-Helsinki/yjdh/compare/benefit-handler-v4.9.1...benefit-handler-v4.10.0) (2025-04-28)


### Features

* Upgrade Node to v22.13.1 HL-1583 ([6093cdd](https://github.com/City-of-Helsinki/yjdh/commit/6093cdde2bf6b29517093a08d505ee0a0ca750e0))

## [4.9.1](https://github.com/City-of-Helsinki/yjdh/compare/benefit-handler-v4.9.0...benefit-handler-v4.9.1) (2024-12-19)


### Bug Fixes

* Issues with 2nd instalment not showing up in frontpage ([#3661](https://github.com/City-of-Helsinki/yjdh/issues/3661)) ([ee39926](https://github.com/City-of-Helsinki/yjdh/commit/ee39926333de4c0ff88369ca6d8090baebe569fe))
* Missing translation key ([95c2794](https://github.com/City-of-Helsinki/yjdh/commit/95c2794d1fbcc5a15b88742b32019670fea0a5aa))

## [4.9.0](https://github.com/City-of-Helsinki/yjdh/compare/benefit-handler-v4.8.0...benefit-handler-v4.9.0) (2024-12-17)


### Features

* Hl 1575 instalment to accepted ([#3642](https://github.com/City-of-Helsinki/yjdh/issues/3642)) ([9981a73](https://github.com/City-of-Helsinki/yjdh/commit/9981a73f2626473cdc3c960a1b8f7b4e2ae1f87e))
* Ui to recover from first instalment talpa error (hl-1582) ([#3654](https://github.com/City-of-Helsinki/yjdh/issues/3654)) ([801797f](https://github.com/City-of-Helsinki/yjdh/commit/801797f6e717ebf5b1370903e45692a9d9344302))


### Bug Fixes

* Issues with addtional_information_required (hl-1566) ([#3649](https://github.com/City-of-Helsinki/yjdh/issues/3649)) ([3aa9281](https://github.com/City-of-Helsinki/yjdh/commit/3aa92816c4f06e7206dffd9603b9890ef31686ee))

## [4.8.0](https://github.com/City-of-Helsinki/yjdh/compare/benefit-handler-v4.7.0...benefit-handler-v4.8.0) (2024-12-09)


### Features

* Restrict date picker min/max year ranges ([#3619](https://github.com/City-of-Helsinki/yjdh/issues/3619)) ([42226ab](https://github.com/City-of-Helsinki/yjdh/commit/42226ab9ac88f3372a663c2f24d6bdbe5c5fee12))


### Bug Fixes

* Change logo and text in for archival application in archive ([a86b9f3](https://github.com/City-of-Helsinki/yjdh/commit/a86b9f3a12810c363ad3bfe30d9f4891861b567a))
* Try to parse all kinds of ahjo errors ([#3639](https://github.com/City-of-Helsinki/yjdh/issues/3639)) ([eb0f8be](https://github.com/City-of-Helsinki/yjdh/commit/eb0f8be2e8f1af6ae4a434a33378c386e1504843))

## [4.7.0](https://github.com/City-of-Helsinki/yjdh/compare/benefit-handler-v4.6.0...benefit-handler-v4.7.0) (2024-11-26)


### Features

* Add two calculation and application fields as notes (hl-1550) ([#3549](https://github.com/City-of-Helsinki/yjdh/issues/3549)) ([823e5cd](https://github.com/City-of-Helsinki/yjdh/commit/823e5cd5c745a88b9bce916a14183f9b96a1641b))
* HL 1426 ahjo signer ([#3540](https://github.com/City-of-Helsinki/yjdh/issues/3540)) ([a4479bf](https://github.com/City-of-Helsinki/yjdh/commit/a4479bf7da77a74b4e6cf7b0cdb665d5f425d476))
* Visualise instalments and alterations (hl-1496) ([#3547](https://github.com/City-of-Helsinki/yjdh/issues/3547)) ([f56e581](https://github.com/City-of-Helsinki/yjdh/commit/f56e5813a178b6aa89d38fc27e7300b9e6db6169))


### Bug Fixes

* Instalment issues (hl-1496 cont.) ([#3576](https://github.com/City-of-Helsinki/yjdh/issues/3576)) ([b9c3fcb](https://github.com/City-of-Helsinki/yjdh/commit/b9c3fcbfb7af0a4be4f51c10a2687f787af89cee))
* Make sidebar opening/closing possible even if application is cancelled ([#3594](https://github.com/City-of-Helsinki/yjdh/issues/3594)) ([6abf5fd](https://github.com/City-of-Helsinki/yjdh/commit/6abf5fd410b15d864e40ca0c10628478c0f6b689))
* Various cloning issues (hl-1539) ([#3577](https://github.com/City-of-Helsinki/yjdh/issues/3577)) ([9c4f4ea](https://github.com/City-of-Helsinki/yjdh/commit/9c4f4ea7306cabf10503046c8393e349ab7b1f38))

## [4.6.0](https://github.com/City-of-Helsinki/yjdh/compare/benefit-handler-v4.5.0...benefit-handler-v4.6.0) (2024-11-12)


### Features

* Add accordion to decision box to list instalments (hl-1497) ([#3515](https://github.com/City-of-Helsinki/yjdh/issues/3515)) ([34e6201](https://github.com/City-of-Helsinki/yjdh/commit/34e620124426afbfd232e73eb88c46de0b7d6d15))
* Implement instalments gui for handler (hl-1494) ([#3498](https://github.com/City-of-Helsinki/yjdh/issues/3498)) ([aaff375](https://github.com/City-of-Helsinki/yjdh/commit/aaff375519aa7f7defd8ede4beceaae96352982c))
* Use own endpoint for requesting more information ([#3523](https://github.com/City-of-Helsinki/yjdh/issues/3523)) ([18406f6](https://github.com/City-of-Helsinki/yjdh/commit/18406f66e6b8dd3826ee63570f4140b5556522ea))


### Bug Fixes

* Allow for talpa-rejected batches to be seen ([#3501](https://github.com/City-of-Helsinki/yjdh/issues/3501)) ([d405af5](https://github.com/City-of-Helsinki/yjdh/commit/d405af537040874de4e2ca19b2a1911e5d3307d3))
* Issues persist with chosing decision maker role (hl-1530 cont.) ([#3529](https://github.com/City-of-Helsinki/yjdh/issues/3529)) ([1a8467c](https://github.com/City-of-Helsinki/yjdh/commit/1a8467c132e04d1c261c2873a2361a32f5121244))
* Preselect decision maker if it was selected before (hl-1530) ([#3522](https://github.com/City-of-Helsinki/yjdh/issues/3522)) ([45095c5](https://github.com/City-of-Helsinki/yjdh/commit/45095c53a41f3bbf7101effe34b6aac44c2a06c3))
* Show applications with 2nd instalments only they are in payment ([#3528](https://github.com/City-of-Helsinki/yjdh/issues/3528)) ([db2f099](https://github.com/City-of-Helsinki/yjdh/commit/db2f0995f26a51d882765f6a5f73f0e7f0fb749b))

## [4.5.0](https://github.com/City-of-Helsinki/yjdh/compare/benefit-handler-v4.4.0...benefit-handler-v4.5.0) (2024-11-04)


### Features

* Fix issues with applicant changes (hl-1222) ([#3440](https://github.com/City-of-Helsinki/yjdh/issues/3440)) ([3610df9](https://github.com/City-of-Helsinki/yjdh/commit/3610df9c52a0a2eb9579e35fb9a632afb98409ce))
* UseRouterNavigation hook to centralize and perform "back" actions througout the app ([#3394](https://github.com/City-of-Helsinki/yjdh/issues/3394)) ([b933b1f](https://github.com/City-of-Helsinki/yjdh/commit/b933b1fe7dc8f774e810b09a1dba78a86955f3eb))


### Bug Fixes

* Chrome v130 crashes on startup ([#3450](https://github.com/City-of-Helsinki/yjdh/issues/3450)) ([cad4466](https://github.com/City-of-Helsinki/yjdh/commit/cad44663f83bf1a90f4158c68c4f8b4a069ccfe8))
* Repair some app crashing bugs when drafting the decision proposal (hl-1522) ([#3478](https://github.com/City-of-Helsinki/yjdh/issues/3478)) ([4cb17ac](https://github.com/City-of-Helsinki/yjdh/commit/4cb17ac7fadedbdd308e41eae44cfe390f400a98))
* Text improvements & added localizations (Hl-1425 & HL-1486) ([#3451](https://github.com/City-of-Helsinki/yjdh/issues/3451)) ([6105923](https://github.com/City-of-Helsinki/yjdh/commit/6105923d44818a3ddf32c787f206ba45d1a7f429))

## [4.4.0](https://github.com/City-of-Helsinki/yjdh/compare/benefit-handler-v4.3.0...benefit-handler-v4.4.0) (2024-10-16)


### Features

* Add ahjo errors to handler's application lists (hl-1421) ([#3289](https://github.com/City-of-Helsinki/yjdh/issues/3289)) ([ddb4fe4](https://github.com/City-of-Helsinki/yjdh/commit/ddb4fe44b7453c5d2a8ed1974107096e2bc86d9f))
* Add application number to 'Ahjo submission complete' splash screen ([#3409](https://github.com/City-of-Helsinki/yjdh/issues/3409)) ([415e2fe](https://github.com/City-of-Helsinki/yjdh/commit/415e2fe385ef50a9ea2ed2dc421aae870ee21692))
* Add talpa status and decision date to apps which are "in payment" state ([#3444](https://github.com/City-of-Helsinki/yjdh/issues/3444)) ([3fd9088](https://github.com/City-of-Helsinki/yjdh/commit/3fd908882ef32a403f64a89f7d5c3e433d34ca3c))
* Clone entire application (hl-1464) ([#3369](https://github.com/City-of-Helsinki/yjdh/issues/3369)) ([26051e4](https://github.com/City-of-Helsinki/yjdh/commit/26051e4935f3ba0c752ec805972a3f930f163ac0))
* Disable CSV download on invalid alteration calculation ([#3406](https://github.com/City-of-Helsinki/yjdh/issues/3406)) ([26453a8](https://github.com/City-of-Helsinki/yjdh/commit/26453a8de8229967d2299e19c841f1f970583742))
* Disable handle button until CSV has been downloaded (hl-1433) ([#3407](https://github.com/City-of-Helsinki/yjdh/issues/3407)) ([20f005e](https://github.com/City-of-Helsinki/yjdh/commit/20f005e097e843ced910552100ef17631d13cb70))
* Find related applications for a single employee (hl-1354) ([#3321](https://github.com/City-of-Helsinki/yjdh/issues/3321)) ([c0dc2e7](https://github.com/City-of-Helsinki/yjdh/commit/c0dc2e7ef1dbff6968481a2e26f9e28b2c38761f))
* Hl 1134 ([#3239](https://github.com/City-of-Helsinki/yjdh/issues/3239)) decionMaker from ahjo API ([ac1a6df](https://github.com/City-of-Helsinki/yjdh/commit/ac1a6df0a58aedd046daa1a3ed0457cab98dc9c3))
* Include attachment additions to change set (hl-1209) ([#3423](https://github.com/City-of-Helsinki/yjdh/issues/3423)) ([e33c704](https://github.com/City-of-Helsinki/yjdh/commit/e33c7045c50f73edfb791ef76f563f4121767367))
* Offset application content when sidebar is open ([#3234](https://github.com/City-of-Helsinki/yjdh/issues/3234)) ([0d7e32a](https://github.com/City-of-Helsinki/yjdh/commit/0d7e32a7a6421a23cd139a02433912a9c603ba21))
* Remove decimals from alteration sum ([#3436](https://github.com/City-of-Helsinki/yjdh/issues/3436)) ([2979d18](https://github.com/City-of-Helsinki/yjdh/commit/2979d18dc82338ff2f9eee641823783105cfb73a))
* Use applicant's startDate as initial value for calculation ([#3422](https://github.com/City-of-Helsinki/yjdh/issues/3422)) ([6b815cf](https://github.com/City-of-Helsinki/yjdh/commit/6b815cf1d0b62e112e2836989deed4f1f690fa7b))


### Bug Fixes

* Add current tab number clicks to uri when each tab is clicked ([#3288](https://github.com/City-of-Helsinki/yjdh/issues/3288)) ([a7f2d71](https://github.com/City-of-Helsinki/yjdh/commit/a7f2d716ad0cc330520fe3ae03ef42a4b1f630f8))
* Application history did not include change reasons with 0 diffs (hl-1484) ([#3413](https://github.com/City-of-Helsinki/yjdh/issues/3413)) ([031d5bf](https://github.com/City-of-Helsinki/yjdh/commit/031d5bfee7ea4b6e330b13dc7e7c43dc62a3404f))
* Benefit calculation amount in decision summary was 0,00 € ([#3415](https://github.com/City-of-Helsinki/yjdh/issues/3415)) ([c284214](https://github.com/City-of-Helsinki/yjdh/commit/c2842141dd66fbdea339c70fb8efa1ecf7a0c681))
* Bump nextjs version ([#3332](https://github.com/City-of-Helsinki/yjdh/issues/3332)) ([8c8935d](https://github.com/City-of-Helsinki/yjdh/commit/8c8935df53c61546fb1909da6bc1e1f6e9b8a1d3))
* Change outer &lt;a&gt; to &lt;button&gt; to avoid having &lt;a&gt; inside &lt;a&gt; ([#3287](https://github.com/City-of-Helsinki/yjdh/issues/3287)) ([d266b86](https://github.com/City-of-Helsinki/yjdh/commit/d266b86e12d100c8ca45e7116c2f8bb56b10a691))
* Fix a rare case where messages center would crash the app ([cc727a0](https://github.com/City-of-Helsinki/yjdh/commit/cc727a02a2a2c167b2cf7a5ee3f8608f834bda9e))
* **handler:** Remove section and end date when application is not accepted ([#3232](https://github.com/City-of-Helsinki/yjdh/issues/3232)) ([38c2b66](https://github.com/City-of-Helsinki/yjdh/commit/38c2b66303c4a9a06607bdd84955a3af82beb8d4))
* **handler:** Remove unnecessary restrictions for new messages or notes ([#3231](https://github.com/City-of-Helsinki/yjdh/issues/3231)) ([f85cb31](https://github.com/City-of-Helsinki/yjdh/commit/f85cb3140bec8c7435832e4543e964c46232a3ba))
* **handler:** Z-fight issues with header, sidebar, and toasts ([cc7ff47](https://github.com/City-of-Helsinki/yjdh/commit/cc7ff476367ac117346b859dae664f06541258f7))
* Locked user notice bar was on top of new messages list ([#3286](https://github.com/City-of-Helsinki/yjdh/issues/3286)) ([7021896](https://github.com/City-of-Helsinki/yjdh/commit/7021896548bbcdec0f47850faca232db44d3c0c9))
* No need to check batch on application cancel ([#3411](https://github.com/City-of-Helsinki/yjdh/issues/3411)) ([ecdde64](https://github.com/City-of-Helsinki/yjdh/commit/ecdde64bb4fa171c8051e2a7d32c4a67daec2e8a))
* Prevent submit of paperApplicationDate to application of applicant origin ([#3412](https://github.com/City-of-Helsinki/yjdh/issues/3412)) ([78ca125](https://github.com/City-of-Helsinki/yjdh/commit/78ca125e0b71a495adda91f9a7fcb21bd7ccdbe3))
* Remove unnecessary import ([b0b70ee](https://github.com/City-of-Helsinki/yjdh/commit/b0b70ee821e5303d2fcdf7ec147b840dc35d1b7a))
* Remove unnecessary print and useEffect ([687f620](https://github.com/City-of-Helsinki/yjdh/commit/687f6202448bb3c43d2500d8b1b28b6cf073df0d))

## [4.3.0](https://github.com/City-of-Helsinki/yjdh/compare/benefit-handler-v4.2.0...benefit-handler-v4.3.0) (2024-08-26)


### Features

* Add 'other attachments' file upload dialog to all applications ([#3190](https://github.com/City-of-Helsinki/yjdh/issues/3190)) ([de917de](https://github.com/City-of-Helsinki/yjdh/commit/de917dea4e16652d7b7e6a64369260d8ca1804c6))
* Add alteration count and state to archive listing ([#3198](https://github.com/City-of-Helsinki/yjdh/issues/3198)) ([09a645e](https://github.com/City-of-Helsinki/yjdh/commit/09a645e7a5b5be4638702d5ea639e2965a04e248))
* Add unread messages notifier into header (hl-1410) ([#3214](https://github.com/City-of-Helsinki/yjdh/issues/3214)) ([56a47c3](https://github.com/City-of-Helsinki/yjdh/commit/56a47c304cd1ce866eee81779509ada4d0707f9d))
* Allow handler to mark last application message as unread ([#3120](https://github.com/City-of-Helsinki/yjdh/issues/3120)) (HL-1117) ([79efe24](https://github.com/City-of-Helsinki/yjdh/commit/79efe243d59c113e51182363b7c8ed15029c21e0))
* Improve on table listings (HL-1325) ([#3119](https://github.com/City-of-Helsinki/yjdh/issues/3119)) ([349858f](https://github.com/City-of-Helsinki/yjdh/commit/349858f653e6c7f8926c28821f445fba76e836f7))
* Offset application content when sidebar is open (hl-1200) ([#3189](https://github.com/City-of-Helsinki/yjdh/issues/3189)) ([c1e05a2](https://github.com/City-of-Helsinki/yjdh/commit/c1e05a2923916de27c1966b08feb034416eb8731))


### Bug Fixes

* Add missing localization keys and fix one ([#3224](https://github.com/City-of-Helsinki/yjdh/issues/3224)) ([69ac2d5](https://github.com/City-of-Helsinki/yjdh/commit/69ac2d58715b9c5304104f046abc4b9def8b3329))
* Add monthly pay for manual calculation for accepted application ([#3203](https://github.com/City-of-Helsinki/yjdh/issues/3203)) ([0d59e8d](https://github.com/City-of-Helsinki/yjdh/commit/0d59e8d35171a144159664fc8839f37586e9c996))
* Allow handler to use messenger on accepted/rejected applications ([#3124](https://github.com/City-of-Helsinki/yjdh/issues/3124)) ([b1f72a7](https://github.com/City-of-Helsinki/yjdh/commit/b1f72a751d63e3e69b8bff9ba8717d32b46f5333))
* For some reason new ahjo mode is not on ([3423b9d](https://github.com/City-of-Helsinki/yjdh/commit/3423b9d8fd956ba03af1caef0a5616a38ca70ee2))
* Hotfix table list not crashing the app ([e8acb5b](https://github.com/City-of-Helsinki/yjdh/commit/e8acb5b93ab060080930b74fb9cd486127290fb1))
* New ahjo mode is not on in e2e tests ([faf3c75](https://github.com/City-of-Helsinki/yjdh/commit/faf3c7523644f9d24a5fed598825fb9343302193))
* Remove float to string conversion ([d16171c](https://github.com/City-of-Helsinki/yjdh/commit/d16171cdd30f542d8cfacd33d2e1a60edee24c55))
* Remove irrelevant fields from decision box et cetera ([#3123](https://github.com/City-of-Helsinki/yjdh/issues/3123)) ([46dfc21](https://github.com/City-of-Helsinki/yjdh/commit/46dfc2195c568e6e4ea292eb77e7434ed45d9c7d))
* Remove list items that are handled with new ahjo mode ([#3113](https://github.com/City-of-Helsinki/yjdh/issues/3113)) ([5ea5967](https://github.com/City-of-Helsinki/yjdh/commit/5ea59679d5fd6218639186352d9369d369cd4f8f))
* Reset a few values when apprenticeship or pay subsidy type is changed ([#3218](https://github.com/City-of-Helsinki/yjdh/issues/3218)) ([bed8592](https://github.com/City-of-Helsinki/yjdh/commit/bed859218d78d185d2aaf41bb219ae9129cd5c33))
* Retain or remove training compensation on applicant changes (hl-1184)  ([#3205](https://github.com/City-of-Helsinki/yjdh/issues/3205)) ([de58e4b](https://github.com/City-of-Helsinki/yjdh/commit/de58e4b9e35132080d3a611dd44b22819a53f69f))
* Retain training compensation on edit if apprenticeship still applies ([#3204](https://github.com/City-of-Helsinki/yjdh/issues/3204)) ([651a82c](https://github.com/City-of-Helsinki/yjdh/commit/651a82ca93096dba84cc0eb17a7014249efe2f95))
* State aid max percentage was selected even though prop was null (hl-1185) ([#3207](https://github.com/City-of-Helsinki/yjdh/issues/3207)) ([a46fb10](https://github.com/City-of-Helsinki/yjdh/commit/a46fb1034ea480b4cc7cf8bd46b8b15b2087b15e))
* Validation and fixes to manual calculation (hl-1107) ([#3202](https://github.com/City-of-Helsinki/yjdh/issues/3202)) ([13f1f5b](https://github.com/City-of-Helsinki/yjdh/commit/13f1f5bdf5e6c60f551293e974f64de5202a12c9))

## [4.2.0](https://github.com/City-of-Helsinki/yjdh/compare/benefit-handler-v4.1.0...benefit-handler-v4.2.0) (2024-06-24)


### Features

* Add filters to search & improve spreadsheet import (hl-1322) ([#3090](https://github.com/City-of-Helsinki/yjdh/issues/3090)) ([b587b4c](https://github.com/City-of-Helsinki/yjdh/commit/b587b4c1f2dadbcea006c4732005beb471b43f6e))


### Bug Fixes

* Applications would show up in decision list even though complete ([#3097](https://github.com/City-of-Helsinki/yjdh/issues/3097)) ([019d149](https://github.com/City-of-Helsinki/yjdh/commit/019d149103f5c95df5b7daf8eb7cbbd3d0a19810))
* Handle single-day alteration calculation on row terminus date correctly ([#3093](https://github.com/City-of-Helsinki/yjdh/issues/3093)) ([c75a323](https://github.com/City-of-Helsinki/yjdh/commit/c75a323a64ef965bfcd620a37a9f90baf7568062))

## [4.1.0](https://github.com/City-of-Helsinki/yjdh/compare/benefit-handler-v4.0.0...benefit-handler-v4.1.0) (2024-06-17)


### Features

* Add alteration handling page with base components ([#3040](https://github.com/City-of-Helsinki/yjdh/issues/3040)) ([ded3f47](https://github.com/City-of-Helsinki/yjdh/commit/ded3f474c27b8800dceccd5003fc11b581936fd2))
* Add application alteration creation for handler UI ([#3075](https://github.com/City-of-Helsinki/yjdh/issues/3075)) (HL-1253) ([1f1c84a](https://github.com/City-of-Helsinki/yjdh/commit/1f1c84a23f1dc8c2fdbebe0e2cf47725d0522fe9))
* Confirmation modal and additional state checks for alteration handler ([#3061](https://github.com/City-of-Helsinki/yjdh/issues/3061)) (HL-1251, HL-1252, HL-1328) ([87e36f8](https://github.com/City-of-Helsinki/yjdh/commit/87e36f8d6f2a825ecfdece6aaf8ec92df5355354))
* Extend access to handler sidebar notes ([#3084](https://github.com/City-of-Helsinki/yjdh/issues/3084)) (HL-1343) ([c3b0820](https://github.com/City-of-Helsinki/yjdh/commit/c3b082027ad31f29b86834b0391bda612a18a77d))
* **handler:** Add seen by applicant in the messaging bar ([#2989](https://github.com/City-of-Helsinki/yjdh/issues/2989)) ([c4eca38](https://github.com/City-of-Helsinki/yjdh/commit/c4eca38e2f0b7f609d61493392fefd7beb9d817a))
* Implement calculator elements for alteration handling ([#3052](https://github.com/City-of-Helsinki/yjdh/issues/3052)) (HL-1155) ([3b3fc93](https://github.com/City-of-Helsinki/yjdh/commit/3b3fc93d0d62b7d21b3ab9e7941e622a99a4591f))
* Implement search feature and GUI to handler's archive (hl-684) ([#3039](https://github.com/City-of-Helsinki/yjdh/issues/3039)) ([fe9112f](https://github.com/City-of-Helsinki/yjdh/commit/fe9112f0c5f612b8c65b990cc210ca2d95d2fbcc))
* Implement the app page components for alterations for handler (HL-1247) ([#2982](https://github.com/City-of-Helsinki/yjdh/issues/2982)) ([ffaee28](https://github.com/City-of-Helsinki/yjdh/commit/ffaee289177fb29e38b2e5bf7c107bbfa1d2826f))
* Import old applications from spreadsheet file (hl-1310) ([#3056](https://github.com/City-of-Helsinki/yjdh/issues/3056)) ([0302394](https://github.com/City-of-Helsinki/yjdh/commit/030239460de752ad03c7aed4d1f1c525449035fc))


### Bug Fixes

* Nonfunctional alteration submission and misc. oversights in date overlap detection ([#3068](https://github.com/City-of-Helsinki/yjdh/issues/3068)) ([9e7dfb9](https://github.com/City-of-Helsinki/yjdh/commit/9e7dfb907e6a69031a9a5bfa98e6f1b61ed7ed4e))
* Prevent app from crashing if application does not have a batch ([bdf394b](https://github.com/City-of-Helsinki/yjdh/commit/bdf394bf352e612cd5da9a745cf36a95b2579ea2))
* Show apps in tabs based on batch status ([e5ffa13](https://github.com/City-of-Helsinki/yjdh/commit/e5ffa13dbfcca5ce769e3d21822b09eaf17e0871))
* Typo in translation key ([bbfaf86](https://github.com/City-of-Helsinki/yjdh/commit/bbfaf86057599b146f3aa9560c62e32d07f7e20e))
* Use correct API endpoint for alteration creation for handler ([#3087](https://github.com/City-of-Helsinki/yjdh/issues/3087)) ([8a4c215](https://github.com/City-of-Helsinki/yjdh/commit/8a4c2150b36fbf950ae13cd70db824bc38ccd43c))

## [4.0.0](https://github.com/City-of-Helsinki/yjdh/compare/benefit-handler-v3.5.0...benefit-handler-v4.0.0) (2024-05-17)


### ⚠ BREAKING CHANGES

* **backend:** handler is assigned to applicant user if additional information is submitted

### Bug Fixes

* **backend:** Handler is assigned to applicant user if additional information is submitted ([bb7b280](https://github.com/City-of-Helsinki/yjdh/commit/bb7b280c6717bf7cda2e2f5d861c703a5fbeffa4))

## [3.5.0](https://github.com/City-of-Helsinki/yjdh/compare/benefit-handler-v3.4.0...benefit-handler-v3.5.0) (2024-05-15)


### Features

* Clear all calculation form fields from "clear" button ([#2943](https://github.com/City-of-Helsinki/yjdh/issues/2943)) ([a65bb5b](https://github.com/City-of-Helsinki/yjdh/commit/a65bb5b3b622c6beb7eabe29ccd62d7b39f4545f))
* **handler:** Add error validation logic and toast for de minimis aid form (HL-1202) ([#2933](https://github.com/City-of-Helsinki/yjdh/issues/2933)) ([752d9eb](https://github.com/City-of-Helsinki/yjdh/commit/752d9ebf75406b3616a6dfba791aa73f54cdf311))
* Implement received alterations page for handlers (HL-1246) ([#2947](https://github.com/City-of-Helsinki/yjdh/issues/2947)) ([850b364](https://github.com/City-of-Helsinki/yjdh/commit/850b364fdc756d773a2c57f32b716a9201080d43))
* Introduce handler lock to edits (hl-1149) ([#2945](https://github.com/City-of-Helsinki/yjdh/issues/2945)) ([f116b32](https://github.com/City-of-Helsinki/yjdh/commit/f116b32746a5f0a84f61d24efdcd83787a4d613b))
* Minor additions and fixes to decision drafting (HL-1274) ([#2942](https://github.com/City-of-Helsinki/yjdh/issues/2942)) ([f6cf6fb](https://github.com/City-of-Helsinki/yjdh/commit/f6cf6fbdfd539a0ab3f9e5bae69356c73731147e))
* Prepare handler application index for new ahjo integration (hl-1278) ([#2958](https://github.com/City-of-Helsinki/yjdh/issues/2958)) ([1ad52cf](https://github.com/City-of-Helsinki/yjdh/commit/1ad52cfb09f8145944e930fcac0e1bbdf1203256))


### Bug Fixes

* Do not show cents for benefit amount (hl-1294) ([#2971](https://github.com/City-of-Helsinki/yjdh/issues/2971)) ([2e7806b](https://github.com/City-of-Helsinki/yjdh/commit/2e7806b747d437c8c6130e83429d03b0afb72e95))
* Filter batches using auto_generated_by_ahjo value (hl-1304) ([#2979](https://github.com/City-of-Helsinki/yjdh/issues/2979)) ([f6a8c64](https://github.com/City-of-Helsinki/yjdh/commit/f6a8c64b759df6e5f2bcee9c22abc19a0c4eeefd))
* **frontend:** Don't use cross-env in scripts, didn't work in pipelines ([628d466](https://github.com/City-of-Helsinki/yjdh/commit/628d466c58fbbff7bf79e11f92a89ef9a2822439))
* **frontend:** Use cross-env in scripts to make them cross-platform ([7307e57](https://github.com/City-of-Helsinki/yjdh/commit/7307e5797d6b0a0bc24eded97d6724a5724a4547))
* P2p fields are now null by default ([c2a96ce](https://github.com/City-of-Helsinki/yjdh/commit/c2a96ce85520db714369f41f2f2ff5768e1269e0))
* Resolve issues with start date on handler's side (HL-1270) ([#2948](https://github.com/City-of-Helsinki/yjdh/issues/2948)) ([090fe5e](https://github.com/City-of-Helsinki/yjdh/commit/090fe5ef82e0a1fe5a905fdd55f5139fa416952c))
* Section of the law is now null by default ([fa48f1b](https://github.com/City-of-Helsinki/yjdh/commit/fa48f1bfd96a7d52ad6e531e6c4505bb93c1d333))
* **test:** More robust second test in case first one fails a few times ([acc8ef3](https://github.com/City-of-Helsinki/yjdh/commit/acc8ef3d4bff3dc4a4123f1ea5e5245198e00e42))
* Try fixing failing tests ([#2952](https://github.com/City-of-Helsinki/yjdh/issues/2952)) ([3353dc8](https://github.com/City-of-Helsinki/yjdh/commit/3353dc84ce83906c4fe0bb8e4300b9a56640e47d))

## [3.4.0](https://github.com/City-of-Helsinki/yjdh/compare/benefit-handler-v3.3.0...benefit-handler-v3.4.0) (2024-04-22)


### Features

* Add 'empty' text to unchanged app's change set ([#2924](https://github.com/City-of-Helsinki/yjdh/issues/2924)) ([ff0fbd0](https://github.com/City-of-Helsinki/yjdh/commit/ff0fbd074a032191f4bafb633d838673b9ccd8aa))
* ClamAV malware scanning for attachments ([#2894](https://github.com/City-of-Helsinki/yjdh/issues/2894)) ([56e640b](https://github.com/City-of-Helsinki/yjdh/commit/56e640bbd5a53dd2401e61b6f1d719a85b248b27))
* Implement new Ahjo process UI for handler (HL-1167) ([8f3d591](https://github.com/City-of-Helsinki/yjdh/commit/8f3d5914d4828b5f8985f88e7485a5be32a12e31))


### Bug Fixes

* **handler:** Add missing column "modifiedAt" for draft list (HL-914) ([#2928](https://github.com/City-of-Helsinki/yjdh/issues/2928)) ([d7ac20a](https://github.com/City-of-Helsinki/yjdh/commit/d7ac20a8a9002d77fa9f85f07eff43cb316bf16f))
* **handler:** Company name would overlap business id ([#2929](https://github.com/City-of-Helsinki/yjdh/issues/2929)) ([155bca7](https://github.com/City-of-Helsinki/yjdh/commit/155bca74c4999dfcf50ca39547b13ba3d46c3fd6))
* **handler:** De minimis validation as in applicant form ([#2932](https://github.com/City-of-Helsinki/yjdh/issues/2932)) ([53e3b5d](https://github.com/City-of-Helsinki/yjdh/commit/53e3b5df789302f09302af80278d86cfb2823d00))
* **handler:** Validation minimum for start date should be 4 months earlier, not today ([#2910](https://github.com/City-of-Helsinki/yjdh/issues/2910)) ([fe3bafb](https://github.com/City-of-Helsinki/yjdh/commit/fe3bafba37248b1adc3a9248c021f90052ddedc6))

## [3.3.0](https://github.com/City-of-Helsinki/yjdh/compare/benefit-handler-v3.2.0...benefit-handler-v3.3.0) (2024-03-15)


### Features

* Add application changes to handler's side bar (hl-1063) ([#2865](https://github.com/City-of-Helsinki/yjdh/issues/2865)) ([9d6e95a](https://github.com/City-of-Helsinki/yjdh/commit/9d6e95ad823e4291a4f9933acfe2e58712183655))
* Review application edit changes before submit (hl-1062) ([#2838](https://github.com/City-of-Helsinki/yjdh/issues/2838)) ([2d9c08e](https://github.com/City-of-Helsinki/yjdh/commit/2d9c08e6dc33bd03d390408131db0445e2c7e517))


### Bug Fixes

* Calculation and pay subsidies would not reset if changed on edit (hl-1110, hl-1127, hl-1130)  ([#2847](https://github.com/City-of-Helsinki/yjdh/issues/2847)) ([7f88cc5](https://github.com/City-of-Helsinki/yjdh/commit/7f88cc51e76733cee5855a20a997ed19bb69e41d))
* Import date-fns properly ([#2878](https://github.com/City-of-Helsinki/yjdh/issues/2878)) ([0f5f858](https://github.com/City-of-Helsinki/yjdh/commit/0f5f858adca19fc19579bb1db13c3bf1449485ca))
* Lint file ([480ec3f](https://github.com/City-of-Helsinki/yjdh/commit/480ec3f0f0e0a065773eff16b3d958ab817dfc2f))
* Localization keys added to change messages ([#2880](https://github.com/City-of-Helsinki/yjdh/issues/2880)) ([fe485ab](https://github.com/City-of-Helsinki/yjdh/commit/fe485ab097a55c668792c97a94caa435fc252403))
* Remove consent checkboxes from handler edit ([3ac9dcd](https://github.com/City-of-Helsinki/yjdh/commit/3ac9dcdbb689d4bb268f3ae4d36658996e3dcafa))
* Remove text about adding file, not yet supported ([#2873](https://github.com/City-of-Helsinki/yjdh/issues/2873)) ([f866d04](https://github.com/City-of-Helsinki/yjdh/commit/f866d04376b43a36c8007434045298a5a9c4ec0c))
* Remove training compensations data on changes ([#2866](https://github.com/City-of-Helsinki/yjdh/issues/2866)) ([d2bf279](https://github.com/City-of-Helsinki/yjdh/commit/d2bf27993641ca9a4e765854d056ac3fe0ae05cc))
* Remove unnecessary forward slash from url ([b9dce62](https://github.com/City-of-Helsinki/yjdh/commit/b9dce62cd9356e3a0ee738b67c3897e7cff1d3fb))
* Require confirm on attachment removal and on edit cancel (HL-1199 [#2875](https://github.com/City-of-Helsinki/yjdh/issues/2875)) ([b8de140](https://github.com/City-of-Helsinki/yjdh/commit/b8de140f787cc00ba3b0c2186e79f4dcc180c657))
* Reset form calculation if there's change in apprenticeship ([99b09bf](https://github.com/City-of-Helsinki/yjdh/commit/99b09bffcb6d91cfd1a8b3e5021636bdee557498))
* Various calculator fixes and tweaks ([#2872](https://github.com/City-of-Helsinki/yjdh/issues/2872)) ([ae0f48b](https://github.com/City-of-Helsinki/yjdh/commit/ae0f48b2b1ab0eda7d3cfbaab1f42b28c4bdf3ad))
* Wrong translation key is used ([23f4208](https://github.com/City-of-Helsinki/yjdh/commit/23f420851baecfacaf6e8b18c1f9d8dc02decb2c))

## [3.2.0](https://github.com/City-of-Helsinki/yjdh/compare/benefit-handler-v3.1.0...benefit-handler-v3.2.0) (2024-02-14)


### Features

* Edit application form with handler GUI (HL-990) ([#2764](https://github.com/City-of-Helsinki/yjdh/issues/2764)) ([40cb66f](https://github.com/City-of-Helsinki/yjdh/commit/40cb66fba2cca156dbbb60c128eb5f88a7ca1743))
* Query for rejected_by_talpa batches and show talpa_status icon for each app ([#2743](https://github.com/City-of-Helsinki/yjdh/issues/2743)) ([cef39d5](https://github.com/City-of-Helsinki/yjdh/commit/cef39d588e6816eb35e49e1a18962f02bc22fe75))


### Bug Fixes

* Handler review section bugs (HL-1119) ([#2769](https://github.com/City-of-Helsinki/yjdh/issues/2769)) ([f481829](https://github.com/City-of-Helsinki/yjdh/commit/f481829dc86ac72ae041696f5c5d5b63d1724023))

## [3.1.0](https://github.com/City-of-Helsinki/yjdh/compare/benefit-handler-v3.0.0...benefit-handler-v3.1.0) (2024-01-17)


### Features

* Show benefit amount in batch app listing ([#2706](https://github.com/City-of-Helsinki/yjdh/issues/2706)) ([63bc823](https://github.com/City-of-Helsinki/yjdh/commit/63bc82392072a14652b4f2efe80707c62052baaf))


### Bug Fixes

* An array of fixes for HL-1053 ([#2726](https://github.com/City-of-Helsinki/yjdh/issues/2726)) ([6800c39](https://github.com/City-of-Helsinki/yjdh/commit/6800c392848e5c0e0221abad55e6153ba4d85968))
* App crash on empty calculations (HL-1041) ([#2688](https://github.com/City-of-Helsinki/yjdh/issues/2688)) ([728af1f](https://github.com/City-of-Helsinki/yjdh/commit/728af1f79200b1b524569ca80716b6be6de316d7))
* Modify batches to better support TALPA and handler's work (HL-1053) ([#2615](https://github.com/City-of-Helsinki/yjdh/issues/2615)) ([8c58eb0](https://github.com/City-of-Helsinki/yjdh/commit/8c58eb0a74810f7895fc8ecf4dee31fe40ebc55e))
* Remove isFetching as it caused render flicker ([6a00d9a](https://github.com/City-of-Helsinki/yjdh/commit/6a00d9a02a26eb468b92ed1490538bdf950deb92))
* Upgrade all Finnish SSN related code to support new format ([490fd61](https://github.com/City-of-Helsinki/yjdh/commit/490fd610a11ac9eef0a181350b1a1af4c232a566))

## [3.0.0](https://github.com/City-of-Helsinki/yjdh/compare/benefit-handler-v2.2.1...benefit-handler-v3.0.0) (2023-12-21)


### ⚠ BREAKING CHANGES

* renew application forms to conform to new terms

### Features

* Display appropriate error message when adding apps to batch but it's already locked ([dad590c](https://github.com/City-of-Helsinki/yjdh/commit/dad590c89c2ba78048e741f240c1c81a4c5517b4))
* Full pdf summary of applications (HL-708, HL-903) ([#2524](https://github.com/City-of-Helsinki/yjdh/issues/2524)) ([644aaf1](https://github.com/City-of-Helsinki/yjdh/commit/644aaf1d13532acbcbc2f1252335a1ff7f88405d))
* Hide handler and applicant from search engines ([510a1cd](https://github.com/City-of-Helsinki/yjdh/commit/510a1cdd7678ed3be4ca14ead2ae182eabf2bf24))
* **ks-employer-frontend:** Autofill employee data ([f1258f6](https://github.com/City-of-Helsinki/yjdh/commit/f1258f6889ac6dd97fe5e3c621795dbfa2b3a0d8))
* New "received" view (HL-905) ([#2351](https://github.com/City-of-Helsinki/yjdh/issues/2351)) ([ea3738d](https://github.com/City-of-Helsinki/yjdh/commit/ea3738d830ebd467daeb4f0f49915004390794bd))
* New archived view (HL-908) ([#2427](https://github.com/City-of-Helsinki/yjdh/issues/2427)) ([beab384](https://github.com/City-of-Helsinki/yjdh/commit/beab384c85aa57a5c110b395a3a569de700e08a9))
* New calculator, handling and handled views (HL-907) ([#2422](https://github.com/City-of-Helsinki/yjdh/issues/2422)) ([af71c3f](https://github.com/City-of-Helsinki/yjdh/commit/af71c3fb03cc1812c1278dcf221507aec461dc28))
* New handling view (HL-906) ([#2385](https://github.com/City-of-Helsinki/yjdh/issues/2385)) ([055797a](https://github.com/City-of-Helsinki/yjdh/commit/055797a293c78a302fca689a57629040c9840887))
* New review view ([6481ea2](https://github.com/City-of-Helsinki/yjdh/commit/6481ea2115c73452905bb0c8db076ba315058e47))
* New style for back dialog ([c054187](https://github.com/City-of-Helsinki/yjdh/commit/c05418764e3b350f876537a6bcf72f36e8bde151))
* P2p/ahjo inspection inputs are shown based on radio selection ([d85001b](https://github.com/City-of-Helsinki/yjdh/commit/d85001bced1aac0232356c8b7e21c2dbea39da61))
* Refactor and add confirmation to all batch status changes ([d4a70bd](https://github.com/City-of-Helsinki/yjdh/commit/d4a70bd7b96449d65ecd7aa65e976e00c0de866f))
* Refetch batches after every 60 seconds ([200d2fe](https://github.com/City-of-Helsinki/yjdh/commit/200d2fec79315872e3b82a30a18524884f60794d))
* Renew application forms to conform to new terms ([de31e8a](https://github.com/City-of-Helsinki/yjdh/commit/de31e8a5b3d4ff0b4d24466e37f30b8067617831))
* Renew application overview step (HL-945) ([#2334](https://github.com/City-of-Helsinki/yjdh/issues/2334)) ([196af97](https://github.com/City-of-Helsinki/yjdh/commit/196af9722c47a18e20bee696f02d1ac06f847da3))
* Report of a possible error when locking or opening an app ([44cc717](https://github.com/City-of-Helsinki/yjdh/commit/44cc717e05db3d3e5fcf6e7e801154f90c3db52d))
* Rework batch handling so that accepted batches have an additional archival step ([d9ccd0c](https://github.com/City-of-Helsinki/yjdh/commit/d9ccd0c89337ddaf70cadb195e2742e8343011b1))
* Some small visual changes to archive page ([9cb38b1](https://github.com/City-of-Helsinki/yjdh/commit/9cb38b17ff37e25ddac7c5f64c18a64c78e4375b))
* Support for paper application date ([6774c2c](https://github.com/City-of-Helsinki/yjdh/commit/6774c2cdee1c8f99e01e9031d2c7c0ac64844164))
* Transition batch with close animation when status changes ([59aa19f](https://github.com/City-of-Helsinki/yjdh/commit/59aa19f5a1710e002ceb3eafce33aefe1d2a92a1))
* Trash batch, use tooltip and toggle button to remove batch from being locked ([89d320d](https://github.com/City-of-Helsinki/yjdh/commit/89d320d17325256d85971b149fb115c6c420e59c))
* Update finnish-ssn to 2.1.1 (HL-662) ([#2439](https://github.com/City-of-Helsinki/yjdh/issues/2439)) ([caad473](https://github.com/City-of-Helsinki/yjdh/commit/caad47333be57fd04c5fe57272f1b0832fad46e5))
* Use openDrawer param on application page to open sidebar ([ff747ae](https://github.com/City-of-Helsinki/yjdh/commit/ff747ae1cd6ace72ccd769907c2b3c78e8af88d7))
* Use P2P fields in batch form ([307120e](https://github.com/City-of-Helsinki/yjdh/commit/307120e9e18b61c0b047d889adbbf237f3e55c95))
* Use sms style layout for chats in applicant and handler ([c0ba913](https://github.com/City-of-Helsinki/yjdh/commit/c0ba913db40cea2d59235b819a8ce07a418ea5b9))
* Users without permissions will be logged out ([4a84f92](https://github.com/City-of-Helsinki/yjdh/commit/4a84f92ed1c20870094ebd288a1f6f59d0db1caa))


### Bug Fixes

* Add missing messenger translations ([59d253f](https://github.com/City-of-Helsinki/yjdh/commit/59d253fc0406b3d11d8f9a826ff6e20939b96502))
* Add more mime types as allowed uploads ([87a9c66](https://github.com/City-of-Helsinki/yjdh/commit/87a9c669fd2753680ccfe20a97e097a82c4eb59e))
* Allow two decimals for working hours ([15eee56](https://github.com/City-of-Helsinki/yjdh/commit/15eee56c11d7f310cbebeb5b035641a82d10cb5e))
* Ask apprentishipProgram also for GRANTED_AGED ([#2306](https://github.com/City-of-Helsinki/yjdh/issues/2306)) ([47da9f1](https://github.com/City-of-Helsinki/yjdh/commit/47da9f1a61576879b25ca260baedfb4bf559975c))
* Batch animation bug which also broke error toast ([#2283](https://github.com/City-of-Helsinki/yjdh/issues/2283)) ([0f248c2](https://github.com/City-of-Helsinki/yjdh/commit/0f248c26b2a178bfb485ed505448634827d80f32))
* Batch handler name's was missing; fix closing tag ([85b3a01](https://github.com/City-of-Helsinki/yjdh/commit/85b3a018252eef38991542fc6be004af9d50c9ec))
* Broken tests and audit ([#2374](https://github.com/City-of-Helsinki/yjdh/issues/2374)) ([62bbebc](https://github.com/City-of-Helsinki/yjdh/commit/62bbebc930dd95cc69dd5834d07a38871d238a6b))
* Calculation changed notification (HL-1057) ([#2552](https://github.com/City-of-Helsinki/yjdh/issues/2552)) ([ea65e7c](https://github.com/City-of-Helsinki/yjdh/commit/ea65e7c3b3cf2c68c30e026900f8bf1bab065a18))
* Change odd text when adding apps to batch ([e172139](https://github.com/City-of-Helsinki/yjdh/commit/e172139664152fa5737631ffe37a7508486a69b9))
* Conditional pay subsidy percentage for not_granted ([536dbe4](https://github.com/City-of-Helsinki/yjdh/commit/536dbe42235f96b359691fdb6fc2982c5644b84a))
* Confusing text when application is accepted or rejected ([6dd2599](https://github.com/City-of-Helsinki/yjdh/commit/6dd259941176ee47d8bc2ddb779c2f823218f778))
* Decided and rejected batch should be archived ([ccc0cfc](https://github.com/City-of-Helsinki/yjdh/commit/ccc0cfc4167304a54009ec32ede3a0814490bb3d))
* Disappearing de minimis aid rows and grantedAt datepicker ([7cb55e2](https://github.com/City-of-Helsinki/yjdh/commit/7cb55e2e6f83af3b3e5f7abaea32a4a1ba11df5b))
* Don't show 'per month' after total (HL-1046) ([40bb4ef](https://github.com/City-of-Helsinki/yjdh/commit/40bb4efcd85af2c448d11cb0f8e252f2c8831b1e))
* Handler application validations (HL-991) ([#2587](https://github.com/City-of-Helsinki/yjdh/issues/2587)) ([4369883](https://github.com/City-of-Helsinki/yjdh/commit/43698830dbcd11134398975221a8c61719a1058b))
* Hide certain actions when app is archived or in a batch ([5cfb28c](https://github.com/City-of-Helsinki/yjdh/commit/5cfb28c01cc32d690dd42d6b9eaccd919be9a9ff))
* HL-1005, HL-916,  ([#2379](https://github.com/City-of-Helsinki/yjdh/issues/2379)) ([779bed2](https://github.com/City-of-Helsinki/yjdh/commit/779bed2787ef7cc0c11f9e49d3b85a9bd891174c))
* Lint issues ([2131591](https://github.com/City-of-Helsinki/yjdh/commit/2131591324d492aef735a542a690284d21e34e78))
* No need for paysubsidy attachment when no subsidies (HL-1011) ([#2336](https://github.com/City-of-Helsinki/yjdh/issues/2336)) ([d28703c](https://github.com/City-of-Helsinki/yjdh/commit/d28703c9c5c75e37272d02e5ebf91f652c8c2c56))
* Non-date string crash in trainingCompensationEndDate ([#2262](https://github.com/City-of-Helsinki/yjdh/issues/2262)) ([592c533](https://github.com/City-of-Helsinki/yjdh/commit/592c533d1f2b8b762d70f0f84ddedb9f9f8cf80a))
* Paysubsidy attachment (HL-1009) ([e0536a8](https://github.com/City-of-Helsinki/yjdh/commit/e0536a8f8c4cef4418a78e432fe7075ace9e6b24))
* Per month amounts in handled view (HL-1046) ([#2518](https://github.com/City-of-Helsinki/yjdh/issues/2518)) ([7a7f4ef](https://github.com/City-of-Helsinki/yjdh/commit/7a7f4efdab3447e2cfca7553183db0102bace61d))
* Removing app from batch would result to whole batch close animation ([be1fff8](https://github.com/City-of-Helsinki/yjdh/commit/be1fff85d6b140b681f5f13fa2d16a5b8db2066d))
* Salarybenefit datepicker lang ([#2264](https://github.com/City-of-Helsinki/yjdh/issues/2264)) ([43caf3e](https://github.com/City-of-Helsinki/yjdh/commit/43caf3e13bc6b34df668f399d2f3c767d36040ae))
* Selector in handler browser tests (HL-997) ([#2317](https://github.com/City-of-Helsinki/yjdh/issues/2317)) ([4d0321a](https://github.com/City-of-Helsinki/yjdh/commit/4d0321ae28218bc4e440bc6e14617417c93ea4fe))
* Send default paySubsidyPercent value (HL-995) ([#2311](https://github.com/City-of-Helsinki/yjdh/issues/2311)) ([c6c1abc](https://github.com/City-of-Helsinki/yjdh/commit/c6c1abcdbb8fe1332da19decf53d84a56b615a30))
* Set CSRF header instantly when getting token ([#2261](https://github.com/City-of-Helsinki/yjdh/issues/2261)) ([9d8009d](https://github.com/City-of-Helsinki/yjdh/commit/9d8009df4bf549ec2c93d5cbb9b4e7cff54fcb3a))
* Some favicons had wrong asset path ([4eae5a3](https://github.com/City-of-Helsinki/yjdh/commit/4eae5a3dd0fa507d6e7c25404c15b2d9014f6882))
* Tables would sort dates based on alphabetical order ([f87056c](https://github.com/City-of-Helsinki/yjdh/commit/f87056c5336439e0434d1b02474f4e1e48d59904))
* Tests for new handler application (HL-812) ([#2307](https://github.com/City-of-Helsinki/yjdh/issues/2307)) ([921a08b](https://github.com/City-of-Helsinki/yjdh/commit/921a08b6ec666a9a681f582db24c1eb4c75f84b0))
* Wrong calculator amounts in handling views (HL-1038) ([#2463](https://github.com/City-of-Helsinki/yjdh/issues/2463)) ([92ac83e](https://github.com/City-of-Helsinki/yjdh/commit/92ac83eef6add14c7d98a55612f444fc054e2e3f))

## [2.2.1](https://github.com/City-of-Helsinki/yjdh/compare/benefit-handler-v2.2.0...benefit-handler-v2.2.1) (2023-12-21)


### Bug Fixes

* Handler application validations (HL-991) ([#2587](https://github.com/City-of-Helsinki/yjdh/issues/2587)) ([4369883](https://github.com/City-of-Helsinki/yjdh/commit/43698830dbcd11134398975221a8c61719a1058b))

## [2.2.0](https://github.com/City-of-Helsinki/yjdh/compare/benefit-handler-v2.1.0...benefit-handler-v2.2.0) (2023-12-07)


### Features

* Full pdf summary of applications (HL-708, HL-903) ([#2524](https://github.com/City-of-Helsinki/yjdh/issues/2524)) ([644aaf1](https://github.com/City-of-Helsinki/yjdh/commit/644aaf1d13532acbcbc2f1252335a1ff7f88405d))


### Bug Fixes

* Calculation changed notification (HL-1057) ([#2552](https://github.com/City-of-Helsinki/yjdh/issues/2552)) ([ea65e7c](https://github.com/City-of-Helsinki/yjdh/commit/ea65e7c3b3cf2c68c30e026900f8bf1bab065a18))
* Don't show 'per month' after total (HL-1046) ([40bb4ef](https://github.com/City-of-Helsinki/yjdh/commit/40bb4efcd85af2c448d11cb0f8e252f2c8831b1e))
* Per month amounts in handled view (HL-1046) ([#2518](https://github.com/City-of-Helsinki/yjdh/issues/2518)) ([7a7f4ef](https://github.com/City-of-Helsinki/yjdh/commit/7a7f4efdab3447e2cfca7553183db0102bace61d))
* Wrong calculator amounts in handling views (HL-1038) ([#2463](https://github.com/City-of-Helsinki/yjdh/issues/2463)) ([92ac83e](https://github.com/City-of-Helsinki/yjdh/commit/92ac83eef6add14c7d98a55612f444fc054e2e3f))

## [2.1.0](https://github.com/City-of-Helsinki/yjdh/compare/benefit-handler-v2.0.0...benefit-handler-v2.1.0) (2023-11-15)


### Features

* New archived view (HL-908) ([#2427](https://github.com/City-of-Helsinki/yjdh/issues/2427)) ([beab384](https://github.com/City-of-Helsinki/yjdh/commit/beab384c85aa57a5c110b395a3a569de700e08a9))
* New calculator, handling and handled views (HL-907) ([#2422](https://github.com/City-of-Helsinki/yjdh/issues/2422)) ([af71c3f](https://github.com/City-of-Helsinki/yjdh/commit/af71c3fb03cc1812c1278dcf221507aec461dc28))
* New handling view (HL-906) ([#2385](https://github.com/City-of-Helsinki/yjdh/issues/2385)) ([055797a](https://github.com/City-of-Helsinki/yjdh/commit/055797a293c78a302fca689a57629040c9840887))
* Update finnish-ssn to 2.1.1 (HL-662) ([#2439](https://github.com/City-of-Helsinki/yjdh/issues/2439)) ([caad473](https://github.com/City-of-Helsinki/yjdh/commit/caad47333be57fd04c5fe57272f1b0832fad46e5))


### Bug Fixes

* HL-1005, HL-916,  ([#2379](https://github.com/City-of-Helsinki/yjdh/issues/2379)) ([779bed2](https://github.com/City-of-Helsinki/yjdh/commit/779bed2787ef7cc0c11f9e49d3b85a9bd891174c))

## [2.0.0](https://github.com/City-of-Helsinki/yjdh/compare/benefit-handler-v1.1.0...benefit-handler-v2.0.0) (2023-10-23)


### ⚠ BREAKING CHANGES

* renew application forms to conform to new terms

### Features

* New "received" view (HL-905) ([#2351](https://github.com/City-of-Helsinki/yjdh/issues/2351)) ([ea3738d](https://github.com/City-of-Helsinki/yjdh/commit/ea3738d830ebd467daeb4f0f49915004390794bd))
* New review view ([6481ea2](https://github.com/City-of-Helsinki/yjdh/commit/6481ea2115c73452905bb0c8db076ba315058e47))
* New style for back dialog ([c054187](https://github.com/City-of-Helsinki/yjdh/commit/c05418764e3b350f876537a6bcf72f36e8bde151))
* Renew application forms to conform to new terms ([de31e8a](https://github.com/City-of-Helsinki/yjdh/commit/de31e8a5b3d4ff0b4d24466e37f30b8067617831))
* Renew application overview step (HL-945) ([#2334](https://github.com/City-of-Helsinki/yjdh/issues/2334)) ([196af97](https://github.com/City-of-Helsinki/yjdh/commit/196af9722c47a18e20bee696f02d1ac06f847da3))
* Support for paper application date ([6774c2c](https://github.com/City-of-Helsinki/yjdh/commit/6774c2cdee1c8f99e01e9031d2c7c0ac64844164))


### Bug Fixes

* Ask apprentishipProgram also for GRANTED_AGED ([#2306](https://github.com/City-of-Helsinki/yjdh/issues/2306)) ([47da9f1](https://github.com/City-of-Helsinki/yjdh/commit/47da9f1a61576879b25ca260baedfb4bf559975c))
* Batch animation bug which also broke error toast ([#2283](https://github.com/City-of-Helsinki/yjdh/issues/2283)) ([0f248c2](https://github.com/City-of-Helsinki/yjdh/commit/0f248c26b2a178bfb485ed505448634827d80f32))
* Broken tests and audit ([#2374](https://github.com/City-of-Helsinki/yjdh/issues/2374)) ([62bbebc](https://github.com/City-of-Helsinki/yjdh/commit/62bbebc930dd95cc69dd5834d07a38871d238a6b))
* Conditional pay subsidy percentage for not_granted ([536dbe4](https://github.com/City-of-Helsinki/yjdh/commit/536dbe42235f96b359691fdb6fc2982c5644b84a))
* Disappearing de minimis aid rows and grantedAt datepicker ([7cb55e2](https://github.com/City-of-Helsinki/yjdh/commit/7cb55e2e6f83af3b3e5f7abaea32a4a1ba11df5b))
* No need for paysubsidy attachment when no subsidies (HL-1011) ([#2336](https://github.com/City-of-Helsinki/yjdh/issues/2336)) ([d28703c](https://github.com/City-of-Helsinki/yjdh/commit/d28703c9c5c75e37272d02e5ebf91f652c8c2c56))
* Non-date string crash in trainingCompensationEndDate ([#2262](https://github.com/City-of-Helsinki/yjdh/issues/2262)) ([592c533](https://github.com/City-of-Helsinki/yjdh/commit/592c533d1f2b8b762d70f0f84ddedb9f9f8cf80a))
* Paysubsidy attachment (HL-1009) ([e0536a8](https://github.com/City-of-Helsinki/yjdh/commit/e0536a8f8c4cef4418a78e432fe7075ace9e6b24))
* Salarybenefit datepicker lang ([#2264](https://github.com/City-of-Helsinki/yjdh/issues/2264)) ([43caf3e](https://github.com/City-of-Helsinki/yjdh/commit/43caf3e13bc6b34df668f399d2f3c767d36040ae))
* Selector in handler browser tests (HL-997) ([#2317](https://github.com/City-of-Helsinki/yjdh/issues/2317)) ([4d0321a](https://github.com/City-of-Helsinki/yjdh/commit/4d0321ae28218bc4e440bc6e14617417c93ea4fe))
* Send default paySubsidyPercent value (HL-995) ([#2311](https://github.com/City-of-Helsinki/yjdh/issues/2311)) ([c6c1abc](https://github.com/City-of-Helsinki/yjdh/commit/c6c1abcdbb8fe1332da19decf53d84a56b615a30))
* Set CSRF header instantly when getting token ([#2261](https://github.com/City-of-Helsinki/yjdh/issues/2261)) ([9d8009d](https://github.com/City-of-Helsinki/yjdh/commit/9d8009df4bf549ec2c93d5cbb9b4e7cff54fcb3a))
* Tests for new handler application (HL-812) ([#2307](https://github.com/City-of-Helsinki/yjdh/issues/2307)) ([921a08b](https://github.com/City-of-Helsinki/yjdh/commit/921a08b6ec666a9a681f582db24c1eb4c75f84b0))

## [1.1.0](https://github.com/City-of-Helsinki/yjdh/compare/benefit-handler-v1.0.0...benefit-handler-v1.1.0) (2023-08-28)


### Features

* Display appropriate error message when adding apps to batch but it's already locked ([dad590c](https://github.com/City-of-Helsinki/yjdh/commit/dad590c89c2ba78048e741f240c1c81a4c5517b4))
* Hide handler and applicant from search engines ([510a1cd](https://github.com/City-of-Helsinki/yjdh/commit/510a1cdd7678ed3be4ca14ead2ae182eabf2bf24))
* **ks-employer-frontend:** Autofill employee data ([f1258f6](https://github.com/City-of-Helsinki/yjdh/commit/f1258f6889ac6dd97fe5e3c621795dbfa2b3a0d8))
* P2p/ahjo inspection inputs are shown based on radio selection ([d85001b](https://github.com/City-of-Helsinki/yjdh/commit/d85001bced1aac0232356c8b7e21c2dbea39da61))
* Refactor and add confirmation to all batch status changes ([d4a70bd](https://github.com/City-of-Helsinki/yjdh/commit/d4a70bd7b96449d65ecd7aa65e976e00c0de866f))
* Refetch batches after every 60 seconds ([200d2fe](https://github.com/City-of-Helsinki/yjdh/commit/200d2fec79315872e3b82a30a18524884f60794d))
* Rework batch handling so that accepted batches have an additional archival step ([d9ccd0c](https://github.com/City-of-Helsinki/yjdh/commit/d9ccd0c89337ddaf70cadb195e2742e8343011b1))
* Some small visual changes to archive page ([9cb38b1](https://github.com/City-of-Helsinki/yjdh/commit/9cb38b17ff37e25ddac7c5f64c18a64c78e4375b))
* Transition batch with close animation when status changes ([59aa19f](https://github.com/City-of-Helsinki/yjdh/commit/59aa19f5a1710e002ceb3eafce33aefe1d2a92a1))
* Trash batch, use tooltip and toggle button to remove batch from being locked ([89d320d](https://github.com/City-of-Helsinki/yjdh/commit/89d320d17325256d85971b149fb115c6c420e59c))
* Use openDrawer param on application page to open sidebar ([ff747ae](https://github.com/City-of-Helsinki/yjdh/commit/ff747ae1cd6ace72ccd769907c2b3c78e8af88d7))
* Use P2P fields in batch form ([307120e](https://github.com/City-of-Helsinki/yjdh/commit/307120e9e18b61c0b047d889adbbf237f3e55c95))
* Use sms style layout for chats in applicant and handler ([c0ba913](https://github.com/City-of-Helsinki/yjdh/commit/c0ba913db40cea2d59235b819a8ce07a418ea5b9))
* Users without permissions will be logged out ([4a84f92](https://github.com/City-of-Helsinki/yjdh/commit/4a84f92ed1c20870094ebd288a1f6f59d0db1caa))


### Bug Fixes

* Add missing messenger translations ([59d253f](https://github.com/City-of-Helsinki/yjdh/commit/59d253fc0406b3d11d8f9a826ff6e20939b96502))
* Add more mime types as allowed uploads ([87a9c66](https://github.com/City-of-Helsinki/yjdh/commit/87a9c669fd2753680ccfe20a97e097a82c4eb59e))
* Allow two decimals for working hours ([15eee56](https://github.com/City-of-Helsinki/yjdh/commit/15eee56c11d7f310cbebeb5b035641a82d10cb5e))
* Batch handler name's was missing; fix closing tag ([85b3a01](https://github.com/City-of-Helsinki/yjdh/commit/85b3a018252eef38991542fc6be004af9d50c9ec))
* Change odd text when adding apps to batch ([e172139](https://github.com/City-of-Helsinki/yjdh/commit/e172139664152fa5737631ffe37a7508486a69b9))
* Confusing text when application is accepted or rejected ([6dd2599](https://github.com/City-of-Helsinki/yjdh/commit/6dd259941176ee47d8bc2ddb779c2f823218f778))
* Decided and rejected batch should be archived ([ccc0cfc](https://github.com/City-of-Helsinki/yjdh/commit/ccc0cfc4167304a54009ec32ede3a0814490bb3d))
* Hide certain actions when app is archived or in a batch ([5cfb28c](https://github.com/City-of-Helsinki/yjdh/commit/5cfb28c01cc32d690dd42d6b9eaccd919be9a9ff))
* Lint issues ([2131591](https://github.com/City-of-Helsinki/yjdh/commit/2131591324d492aef735a542a690284d21e34e78))
* Removing app from batch would result to whole batch close animation ([be1fff8](https://github.com/City-of-Helsinki/yjdh/commit/be1fff85d6b140b681f5f13fa2d16a5b8db2066d))
* Some favicons had wrong asset path ([4eae5a3](https://github.com/City-of-Helsinki/yjdh/commit/4eae5a3dd0fa507d6e7c25404c15b2d9014f6882))
* Tables would sort dates based on alphabetical order ([f87056c](https://github.com/City-of-Helsinki/yjdh/commit/f87056c5336439e0434d1b02474f4e1e48d59904))
