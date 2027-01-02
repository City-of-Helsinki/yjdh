# Changelog

## [1.25.0](https://github.com/City-of-Helsinki/yjdh/compare/kesaseteli-backend-v1.24.0...kesaseteli-backend-v1.25.0) (2027-01-02)


### Features

* **ks, backend:** Added readme file ([ae6b9f7](https://github.com/City-of-Helsinki/yjdh/commit/ae6b9f7e0a080dd9f3fe8218955ba76e752f896b))
* **ks, employer:** Additional corrections from ai ([aab04b3](https://github.com/City-of-Helsinki/yjdh/commit/aab04b3d9e7ef7ae683b38fa25dec3e4c683f1e0))
* **ks, employer:** Mark as additional info provided ([e21c646](https://github.com/City-of-Helsinki/yjdh/commit/e21c6460f27a8331ec5b6f211f0f8445a0b32c41))
* **ks, handler:** Added employer application date filter ([e21832e](https://github.com/City-of-Helsinki/yjdh/commit/e21832ebde7d4cc0059aa552a8b034155ee9fa69))
* **ks, handler:** Added employer application search ([b36496a](https://github.com/City-of-Helsinki/yjdh/commit/b36496aae2064605eb26a05d5fbd630de54d5b05))
* **ks, handler:** Added youth application date filter ([6d97ee0](https://github.com/City-of-Helsinki/yjdh/commit/6d97ee007a1ba27904b3af24d5bcb2d3a04c5665))
* **ks, handler:** Added youth application search ([46ec81e](https://github.com/City-of-Helsinki/yjdh/commit/46ec81eca8861e62f3b56790c3f91be70f90aac3))
* **ks, handler:** Changed frontend to use api templates ([aa9c46c](https://github.com/City-of-Helsinki/yjdh/commit/aa9c46c0734b44369f177c701225e81efd05f2c8))
* **ks, handler:** Corrections to messaging logic ([be1681e](https://github.com/City-of-Helsinki/yjdh/commit/be1681e6d35090cb823273a193390e4b2850bed5))
* **ks, handler:** Enhanced ui and tests ([e6b76a5](https://github.com/City-of-Helsinki/yjdh/commit/e6b76a56379811cb83dad8781a0c15ad974fa136))
* **ks, handler:** Enhancements on views.py and tests ([bb1ab8d](https://github.com/City-of-Helsinki/yjdh/commit/bb1ab8d79c6d720d8d41a217c6bcfc3bfe2227ba))
* **ks, handler:** Handling messages from employer to handler ([275f117](https://github.com/City-of-Helsinki/yjdh/commit/275f1171c240dd1c4e8b1408807f5310f8980930))
* **ks, handler:** Importing handler templates ([f0abc2f](https://github.com/City-of-Helsinki/yjdh/commit/f0abc2fca9a8cdb442d2f95779259a9da049249b))
* **ks, handler:** More search options ([2e64ac4](https://github.com/City-of-Helsinki/yjdh/commit/2e64ac44d41ef99d5f0b2e2b86b215a8881a5280))
* **ks, handler:** Moved templates to api ([644c720](https://github.com/City-of-Helsinki/yjdh/commit/644c720898a260827cbc9345620e41f9bb0f871c))
* **ks, handler:** No employer message deletion for handlers ([cb40a12](https://github.com/City-of-Helsinki/yjdh/commit/cb40a12086bbdfaab9aa5c8d2b34a5ebe5391186))
* **ks, handler:** Template loading enhancements ([3ea4607](https://github.com/City-of-Helsinki/yjdh/commit/3ea4607a4a7af337a751898aeb912266186075dd))
* **ks,backend:** Search serial numbers exactly, obsolete ones partially ([73483bd](https://github.com/City-of-Helsinki/yjdh/commit/73483bd83139c5ea605d7bf347a810b15ed220db))
* **ks,handler:** Add employer rejection dialog and error reject ([647fc1e](https://github.com/City-of-Helsinki/yjdh/commit/647fc1eea5650ec10fc55d760780a9ac1efb33ea))
* **ks,youth:** Youth pin code request ([a5e3da3](https://github.com/City-of-Helsinki/yjdh/commit/a5e3da3ae13db6ad04a8b8d31b021733573a1cae))
* **ks:** Add create_sample_applications management command ([7923a40](https://github.com/City-of-Helsinki/yjdh/commit/7923a406497211c0d5cc6de4e6d7b92e4ff14ea9))
* **ks:** Add django-logger-extra for request ID log correlation ([b69539d](https://github.com/City-of-Helsinki/yjdh/commit/b69539d490a9683793cd6d1dad2135603cf3db6a))
* **ks:** Add employer rejection reasons and ERROR_IN_PAYMENT reject ([b101d9b](https://github.com/City-of-Helsinki/yjdh/commit/b101d9b0175f4d63c78223afd709638cad24c0fc))
* **ks:** Add status-specific employer and PDF attachment factories ([0eac5b5](https://github.com/City-of-Helsinki/yjdh/commit/0eac5b5ee19e75a319c5fc3074cb6b31aebffcc6))
* **ks:** Add Swedish and English handler note templates ([3e86a3a](https://github.com/City-of-Helsinki/yjdh/commit/3e86a3a34c8957055aa40cc3761b715827d38a34))


### Bug Fixes

* **ks, backend:** Fixes on tests and logic ([6527783](https://github.com/City-of-Helsinki/yjdh/commit/652778399ff8579ecc482636e9797338b261a4b0))
* **ks, handler:** Tests and minor fixes from ai comments ([5e07faa](https://github.com/City-of-Helsinki/yjdh/commit/5e07faab571ce54e1783bb63b9c736a65b6af97f))
* **ks,backend:** Adapt verification token manager and add cleanup job ([11290de](https://github.com/City-of-Helsinki/yjdh/commit/11290de5a74e1db8c0f91c38ef90317be225dd27))
* **ks,backend:** Fixes on verification and validation ([e5368a0](https://github.com/City-of-Helsinki/yjdh/commit/e5368a06ed286a83a5dc5017755af6cb83bf107a))
* **ks,backend:** Harden verification session and email template ([ea56b01](https://github.com/City-of-Helsinki/yjdh/commit/ea56b0116e2498ff1e1705f22cebad165a474ef5))
* **ks,backend:** Remove unused update_or_create unpacking ([30893fb](https://github.com/City-of-Helsinki/yjdh/commit/30893fbbe910322afbbb48bbf5436190aa71c4cd))
* **ks,youth:** Fix migrations and linting issues ([a19a60d](https://github.com/City-of-Helsinki/yjdh/commit/a19a60d4d34d3e75071acb265dcbf84c1275124a))
* **ks,youth:** Keep code form open on failed resend and auth tests ([00e407d](https://github.com/City-of-Helsinki/yjdh/commit/00e407dd8a99356f1c5c9680d35aa08eb466520a))
* **ks:** Align message template seeding and admin ([7bc3cc4](https://github.com/City-of-Helsinki/yjdh/commit/7bc3cc4a07075e5477a99718d87c4c94ec5605c1))
* **ks:** Make templates API read-only and expose tag ([e95df09](https://github.com/City-of-Helsinki/yjdh/commit/e95df093366d98b75c6149fb4196d57f6f86810f))
* **ks:** Restrict employer write statuses for messages and files ([c06d069](https://github.com/City-of-Helsinki/yjdh/commit/c06d0693e954b226d8db2859cee359d0744606b1))
* **readme:** Update the used Azure SAS token keyvault secret name ([b4da039](https://github.com/City-of-Helsinki/yjdh/commit/b4da0393956d616466b0716815b3b78ca3b39259))


### Documentation

* **ks,backend:** Rewrite verification_tokens README ([43fa0ac](https://github.com/City-of-Helsinki/yjdh/commit/43fa0ac5a29b39a61e80d75adf0283ec3e2eb5ab))

## [1.24.0](https://github.com/City-of-Helsinki/yjdh/compare/kesaseteli-backend-v1.23.0...kesaseteli-backend-v1.24.0) (2026-12-14)


### Features

* **ks, employer:** Added field to exported excel ([2a2b663](https://github.com/City-of-Helsinki/yjdh/commit/2a2b6634a5f5bf13fd87e33b926327cf695bf50e))
* **ks:** Add office and cost_office fields to models ([b36f1b6](https://github.com/City-of-Helsinki/yjdh/commit/b36f1b6bf0ca02a35ae7c2798fe48852dd09df1f))
* **ks:** Comments and other issues fixed ([c0e0a8e](https://github.com/City-of-Helsinki/yjdh/commit/c0e0a8e4aaf172f957d16ac5a1696a50cb284ebd))
* **ks:** Correct excel fields selected ([27c795b](https://github.com/City-of-Helsinki/yjdh/commit/27c795b7a91d96f8a9b69c0df266c884ee62232f))
* **ks:** Corrected models.py ([87caf86](https://github.com/City-of-Helsinki/yjdh/commit/87caf86eef57d55afcae070ad6988280666809ff))
* **ks:** Ensure export selects only current company ([cb5462d](https://github.com/City-of-Helsinki/yjdh/commit/cb5462da790ba4f8abb5e60cfb5b81141747813b))
* **ks:** Excel export backend ([952e28c](https://github.com/City-of-Helsinki/yjdh/commit/952e28c37418288a359fa28d6a0f7ebd110e1927))
* **ks:** Excel export for employers ([98431b3](https://github.com/City-of-Helsinki/yjdh/commit/98431b3ced6dc969de08528b87dc859ac33b35d4))
* **ks:** Status column added to excel export ([f9dcd9a](https://github.com/City-of-Helsinki/yjdh/commit/f9dcd9a3470df1a645cd1c98669c1e6e70412508))


### Dependencies

* Bump django from 5.2.16 to 5.2.17 in /backend/kesaseteli ([8b39649](https://github.com/City-of-Helsinki/yjdh/commit/8b396499eed8866f4e665d03090b5e3876c96737))
* Bump django from 5.2.17 to 5.2.20 in /backend/kesaseteli ([987349b](https://github.com/City-of-Helsinki/yjdh/commit/987349b8d4ef8bb7b356202593c2616a24618101))
* Bump djangorestframework in /backend/kesaseteli ([a2c1bf2](https://github.com/City-of-Helsinki/yjdh/commit/a2c1bf253f8f004062a261eb3ed7ca32a6a519b7))
* Bump filelock from 3.29.4 to 4.3.0 in /backend/kesaseteli ([d440ed4](https://github.com/City-of-Helsinki/yjdh/commit/d440ed4b6e14dcb3be4ca0351f06cb91bc43284d))
* Bump pillow from 12.3.0 to 13.0.0 in /backend/kesaseteli ([95a42ae](https://github.com/City-of-Helsinki/yjdh/commit/95a42ae247e660317b7057e9d9be2a1c88cb9859))
* Bump urllib3 from 2.7.0 to 2.8.0 in /backend/kesaseteli ([5abb718](https://github.com/City-of-Helsinki/yjdh/commit/5abb7180fa77a304aac6fe06453850547a5a0609))
* Bump virtualenv from 21.7.13 to 21.14.13 in /backend/kesaseteli ([2585d7e](https://github.com/City-of-Helsinki/yjdh/commit/2585d7ef23de4aa744b3a29d7c9f4947741d01e0))

## [1.23.0](https://github.com/City-of-Helsinki/yjdh/compare/kesaseteli-backend-v1.22.0...kesaseteli-backend-v1.23.0) (2026-11-11)


### Features

* **ks, employer:** Backend API for getting unread message counts ([d8866c5](https://github.com/City-of-Helsinki/yjdh/commit/d8866c5cb4dcfc0319478bf801b158fb56b69870))
* **ks, employer:** Backend for new model fields ([bb7affd](https://github.com/City-of-Helsinki/yjdh/commit/bb7affd20bbbf2adabffa53fb017a7791ab745b1))
* **ks, employer:** Backend for unread messages ([f5a2a7a](https://github.com/City-of-Helsinki/yjdh/commit/f5a2a7abcd8338f0610ffbb260ca21b95f96cd01))
* **ks, employer:** Backend for unread messages ([281d3f6](https://github.com/City-of-Helsinki/yjdh/commit/281d3f6a55f56aa611d079292321e291e20cf02e))
* **ks, employer:** Changes to tests ([a46d55a](https://github.com/City-of-Helsinki/yjdh/commit/a46d55a91ad6696a7e48e83017517bc013cca8c8))
* **ks, employer:** Corrections from comments ([0213465](https://github.com/City-of-Helsinki/yjdh/commit/0213465c4d0fe5638ccc70eb3bdafe27bebe91d9))
* **ks, employer:** Linting and search field improvement ([33af646](https://github.com/City-of-Helsinki/yjdh/commit/33af6465cbd5b017623e772b5e68ba6feeac3e1d))
* **ks, employer:** Mark messages read ([6ba19bc](https://github.com/City-of-Helsinki/yjdh/commit/6ba19bc01301b1cce54558bf84b25490bc947d87))
* **ks, employer:** Office and cost center migration ([1441c94](https://github.com/City-of-Helsinki/yjdh/commit/1441c94bb52fae0f463a8df6c940d0abc9cdec07))
* **ks, employer:** Search functionality ([2fb0ae5](https://github.com/City-of-Helsinki/yjdh/commit/2fb0ae56ad41e1347c99a7b6b1a340b5536c23a5))
* **ks, employer:** Send email backend logic ([ed77aff](https://github.com/City-of-Helsinki/yjdh/commit/ed77aff5b6e88839c013387d4f9c8b4678921d26))
* **ks, employer:** Templates in the frontend ([7c9fa6e](https://github.com/City-of-Helsinki/yjdh/commit/7c9fa6e929100935593cf787a1e2583d0823c189))
* **ks, handler:** Additional info requested state ([1549ba5](https://github.com/City-of-Helsinki/yjdh/commit/1549ba5d5b5280ee537f6f3bdc35829ea56fa125))
* **ks, handler:** Additional information status ([47f3d4d](https://github.com/City-of-Helsinki/yjdh/commit/47f3d4db566bdb88a489b34eeff549476d0a7668))
* **ks, handler:** Allowed transitions and flag sending ([8c62bfa](https://github.com/City-of-Helsinki/yjdh/commit/8c62bfa7c18555e20691f8ced9706a6d0e136c5a))
* **ks, handler:** Handle email sending error ([c7226f7](https://github.com/City-of-Helsinki/yjdh/commit/c7226f772f930410619d12b790c4fca496344527))
* **ks:** Backend test fixes ([4bd1c6b](https://github.com/City-of-Helsinki/yjdh/commit/4bd1c6b0024c8a2df25881699312524fc4e0a6c5))
* **ks:** Fixes from ai and pr review ([02eb994](https://github.com/City-of-Helsinki/yjdh/commit/02eb9943718531c7ff68fa3559c609804fdac720))
* **ks:** Handle permissions correctly ([1704286](https://github.com/City-of-Helsinki/yjdh/commit/17042861857eade8808b8ba7c5a8c0a6ef97b884))
* **ks:** Linting and frontend test fixes ([37fd9ae](https://github.com/City-of-Helsinki/yjdh/commit/37fd9ae9f6000b976035a159ed9f2aba9bda332e))


### Dependencies

* Bump certifi and uv ([ab931ad](https://github.com/City-of-Helsinki/yjdh/commit/ab931ad968b10b5926c385f063fe780a9b2435a9))

## [1.22.0](https://github.com/City-of-Helsinki/yjdh/compare/kesaseteli-backend-v1.21.1...kesaseteli-backend-v1.22.0) (2026-10-20)


### Features

* **ks,backend:** Add endpoints for approver bulk actions ([3af1440](https://github.com/City-of-Helsinki/yjdh/commit/3af1440674a2ecd4283fa0f953379780590d0754))
* **ks,backend:** Add v1/users/me endpoint which includes is_approver ([cde66a6](https://github.com/City-of-Helsinki/yjdh/commit/cde66a6dddb810d2147ffa4da4cf1702a1ce50fc))
* **ks,handler:** Add year filter to handler application lists ([833b397](https://github.com/City-of-Helsinki/yjdh/commit/833b397bf880fe34c42d68f1d3cdc072300246c1))
* **ks:** Update Talpa export fields and OpenAPI schema ([eeb2986](https://github.com/City-of-Helsinki/yjdh/commit/eeb2986db9668ba9db5044419a96a959fae7ba61))


### Bug Fixes

* **ks,backend:** Fix writing is_exported to EmployerApplication & test ([1a01606](https://github.com/City-of-Helsinki/yjdh/commit/1a016067152fcdeb5a8e6bab825ce1ac310d6bc8))


### Dependencies

* Bump pyjwt from 2.14.0 to 2.15.0 in /backend/kesaseteli ([5071b76](https://github.com/City-of-Helsinki/yjdh/commit/5071b76a7a940ea2c7eca95f7fa93af37f9397bc))
* Bump virtualenv from 21.5.0 to 21.7.13 in /backend/kesaseteli ([2e77539](https://github.com/City-of-Helsinki/yjdh/commit/2e775397e76a2d4f8c38c0f0242fe15921ca6943))
* Bump werkzeug from 3.1.8 to 3.1.9 in /backend/kesaseteli ([ed7073f](https://github.com/City-of-Helsinki/yjdh/commit/ed7073ff782e670a9ed4442f4b4eea8c7e61b3b2))
* Upgrade resilient logger and normalize audit request IDs ([9a97d10](https://github.com/City-of-Helsinki/yjdh/commit/9a97d101f9e528c370a25fb86d91f59f7edb9ff7))

## [1.21.1](https://github.com/City-of-Helsinki/yjdh/compare/kesaseteli-backend-v1.21.0...kesaseteli-backend-v1.21.1) (2026-09-30)


### Dependencies

* Bump pyjwt from 2.13.0 to 2.14.0 in /backend/kesaseteli ([8fe43f2](https://github.com/City-of-Helsinki/yjdh/commit/8fe43f2548e60f2f2ff3dc61f248f608524eabd3))

## [1.21.0](https://github.com/City-of-Helsinki/yjdh/compare/kesaseteli-backend-v1.20.0...kesaseteli-backend-v1.21.0) (2026-09-30)


### Features

* **ks:** Add handler accept and reject logic for employer applications ([e1dda6f](https://github.com/City-of-Helsinki/yjdh/commit/e1dda6f9e2834fd7868f761f3702f66569ab9671))


### Bug Fixes

* **ks:** Include active handling states in unhandled excel export ([48064d0](https://github.com/City-of-Helsinki/yjdh/commit/48064d072587201b79f591f768c4061310dc667d))

## [1.20.0](https://github.com/City-of-Helsinki/yjdh/compare/kesaseteli-backend-v1.19.0...kesaseteli-backend-v1.20.0) (2026-09-28)


### Features

* **ks,handler:** Add assigned to me filter to handler UI ([723110f](https://github.com/City-of-Helsinki/yjdh/commit/723110fb2dfb1990223b97c5206c3052b93e2708))
* **ks:** Add application assignee functionality and endpoints ([a8abef0](https://github.com/City-of-Helsinki/yjdh/commit/a8abef013f1ce0e477e8156b8488e54eeecd2508))
* **ks:** Add ensure_talpa_export_test_applications command ([1f48715](https://github.com/City-of-Helsinki/yjdh/commit/1f4871550fcb7df2e4516ca26a386145c2b66510))
* **ks:** Add setting to disable anonymous youth attachments ([737cf6c](https://github.com/City-of-Helsinki/yjdh/commit/737cf6cbcd7bdd4dff8bfb727a8767ad175b32e9))
* **ks:** Add youth application attachments backend implementation ([889ed67](https://github.com/City-of-Helsinki/yjdh/commit/889ed67f7f5a592c6b5901cd8309321b56abcb56))
* **ks:** Require youth applications to be active for attachments ([1b7460d](https://github.com/City-of-Helsinki/yjdh/commit/1b7460d17c61d47945d13ed40e270d978feecb05))
* **ks:** Secure youth attachment delivery and handler uploads ([2bb8242](https://github.com/City-of-Helsinki/yjdh/commit/2bb8242a7f5641244cdce4e7e0a708ba073427f8))
* **ks:** Transition Talpa export to ACCEPTED_FOR_PAYMENT ([1b408d7](https://github.com/City-of-Helsinki/yjdh/commit/1b408d7ef83f87969018065984db44ef66fc48ee))


### Bug Fixes

* **backend:** Align project versions with release manifest ([d26269f](https://github.com/City-of-Helsinki/yjdh/commit/d26269f8f0cf07d1f03b572ac7bd83460f42adad))
* **backend:** Exclude local virtualenvs from translation compilation ([6091a0c](https://github.com/City-of-Helsinki/yjdh/commit/6091a0ce13e8aea015f8f79218a45c298ab63388))
* **ks, youth:** Uniform response to ssn and email in use ([bca0510](https://github.com/City-of-Helsinki/yjdh/commit/bca05107a8576ba4f17b4bcf757015302da63cd0))
* **ks:** Add post_delete cleanup for attachment files ([e76f359](https://github.com/City-of-Helsinki/yjdh/commit/e76f359d9a2aec8cffad89199f8681d0dffd09a8))
* **ks:** Load root dotenv fallback ([08b7f2c](https://github.com/City-of-Helsinki/yjdh/commit/08b7f2cd5bd2b1b99c0e50f48a3f0588b40117d0))
* **ks:** Lock youth application during attachment deletion ([eb6ea0e](https://github.com/City-of-Helsinki/yjdh/commit/eb6ea0e730fc66a0ab8ae097cdb90049682ac70f))
* **ks:** Remove unnecessary EmployerApplicationStatus.SENT_FOR_PAYMENT ([1260597](https://github.com/City-of-Helsinki/yjdh/commit/1260597b28f81eb3b84f4319031b587c7a8a925b))


### Documentation

* **ks:** Fix Talpa webhook payload in README diagram ([d4d80f5](https://github.com/City-of-Helsinki/yjdh/commit/d4d80f5c96c623c5e40592101478b6f3c30fa7ba))
* Remove readiness endpoint from frontend readme ([caf6f82](https://github.com/City-of-Helsinki/yjdh/commit/caf6f825503c555ea51725f98d14b3ecfa92e306))

## [1.19.0](https://github.com/City-of-Helsinki/yjdh/compare/kesaseteli-backend-v1.18.0...kesaseteli-backend-v1.19.0) (2026-09-14)


### Features

* **ks, handler:** Backend allows notes to be modified only in 24 hours ([b8bc95f](https://github.com/City-of-Helsinki/yjdh/commit/b8bc95f8a05608883b8f0a2c163b9a9062c1151f))
* **ks, handler:** Backend check for existence of voucher ([8c27020](https://github.com/City-of-Helsinki/yjdh/commit/8c270206ac9e65bddf95af0ea281a50c4f0d5735))
* **ks, handler:** Backend for resending youth voucher ([daadc00](https://github.com/City-of-Helsinki/yjdh/commit/daadc00f6090a50da9d440d38a62a77331a3289b))
* **ks, handler:** Rename permission class ([5ff0a2d](https://github.com/City-of-Helsinki/yjdh/commit/5ff0a2d2c563da67f6adeb7434102c6b16def0c1))
* **ks, handler:** Show youth summer voucher serial number ([8721018](https://github.com/City-of-Helsinki/yjdh/commit/8721018a01f2dadf2ffa816dbae5be21764fea8a))
* **ks,backend:** Add new employer application statuses & status changes ([35a4c8c](https://github.com/City-of-Helsinki/yjdh/commit/35a4c8c65ba8bd4f536270e42e996696c0f34b1f))
* **ks,backend:** Add RECEIVED_BY_PAYMENT_SYSTEM,ERROR_IN_PAYMENT status ([e660ed9](https://github.com/City-of-Helsinki/yjdh/commit/e660ed9dd10d2fde701ca0e4ff2d0d10ce984fc3))
* **ks,handler:** Add dashboard application statistics endpoint ([df74218](https://github.com/City-of-Helsinki/yjdh/commit/df742185fe6a8b1c8bd1dba4535ba0b1e0545ac2))
* **ks,shared,employer:** Add job type selection to employer app ([580bddf](https://github.com/City-of-Helsinki/yjdh/commit/580bddf400359ad3f484456e96665e98fd0c3c7f))
* **ks,shared:** Synchronize payment statuses ([60d10f1](https://github.com/City-of-Helsinki/yjdh/commit/60d10f14d175b8bd7b3f6abb600082a8eeac6cdd))
* **ks:** Add author tracking for attachments ([7e18300](https://github.com/City-of-Helsinki/yjdh/commit/7e18300a9c72035959fc9045bac5c8a3b24357ad))
* **ks:** Add fields for talpa integration on employer vouchers ([4be89c5](https://github.com/City-of-Helsinki/yjdh/commit/4be89c5e8ccdaaf32738bdc26598d931dee4aaf2))
* **ks:** Add handler attachment admin API and timeline support ([055f869](https://github.com/City-of-Helsinki/yjdh/commit/055f86900ff382def14148010d528e7ee1e318c5))
* **ks:** Implement talpa and reporting integration endpoints ([17c802d](https://github.com/City-of-Helsinki/yjdh/commit/17c802d2b5f786d0d6a6c1709fcf7bfec8cef408))


### Bug Fixes

* **ks,handler:** Show error toast on attachment upload failure ([740e049](https://github.com/City-of-Helsinki/yjdh/commit/740e049732a79c515bb7af1e3c3e43511ace8d36))
* **ks:** Aggregate voucher outcomes per application in webhook ([8858bb7](https://github.com/City-of-Helsinki/yjdh/commit/8858bb7c3425a5c2c5f32250ea9a7bb562b99420))
* **ks:** Hide attachment author name from employers ([1139633](https://github.com/City-of-Helsinki/yjdh/commit/1139633fc14f3d260cc6edd23f03c0191a470784))
* **ks:** Remove distinct from talpa voucher updates ([b1ed0ce](https://github.com/City-of-Helsinki/yjdh/commit/b1ed0ce5f41d5cacf9aa7484b93cb1c8871aac30))


### Performance Improvements

* **ks:** Resolve N+1 query in YouthApplicationExportView ([608db3c](https://github.com/City-of-Helsinki/yjdh/commit/608db3cec56fe051a9dfb50101eebd5bf64f1adb))


### Dependencies

* Bump djangorestframework in /backend/kesaseteli ([e6fa901](https://github.com/City-of-Helsinki/yjdh/commit/e6fa9016cbbc298cf183c1c46489e1ffe223cb7e))

## [1.18.0](https://github.com/City-of-Helsinki/yjdh/compare/kesaseteli-backend-v1.17.0...kesaseteli-backend-v1.18.0) (2026-08-18)


### Features

* **ks,backend:** Add permissions-policy to django html pages ([290ad2e](https://github.com/City-of-Helsinki/yjdh/commit/290ad2e9093d9ebccf9c61d111f72aae7ef9dd20))
* **ks,employer:** Add year filtering to employer dashboard ([2df3322](https://github.com/City-of-Helsinki/yjdh/commit/2df3322ea93ab7cb18defe07529e939c949b6dc3))
* **ks,handler:** Handler attachment mgmt for employer apps ([c1a43a3](https://github.com/City-of-Helsinki/yjdh/commit/c1a43a36cc66ff74e858b0349f8c0fbc4b62b8fc))
* **ks,handler:** Replace auditlog timeline with TimelineActivityLog ([bc1a592](https://github.com/City-of-Helsinki/yjdh/commit/bc1a5924e4e20938c2b487c187c176f14b433f02))
* **ks:** Add csp middleware ([e051f21](https://github.com/City-of-Helsinki/yjdh/commit/e051f213b6a01b4f319c8046d2b3ef14a6e25510))
* **ks:** Add EXCLUDE_2026_EXCEL_FIELDS feature flag ([2246f02](https://github.com/City-of-Helsinki/yjdh/commit/2246f024ea57dea6b3a733a9396aa350049a1a57))
* **ks:** Add search and filter features to company admin ([fe1eeed](https://github.com/City-of-Helsinki/yjdh/commit/fe1eeedf95896d2f55db8331170f6559feb6a941))
* **ks:** Add update_from_ytj action to company admin ([e429f50](https://github.com/City-of-Helsinki/yjdh/commit/e429f50620fd19926d5f30bed324e6b8ea9756a8))
* **ks:** Add YTJ data bulk-backfill scripts and README ([9fa91a4](https://github.com/City-of-Helsinki/yjdh/commit/9fa91a444039960dc61ef1030a849b01eaa9ae09))
* **ks:** Enable target group calculation status in Talpa Excel ([8fa9b7a](https://github.com/City-of-Helsinki/yjdh/commit/8fa9b7a40954582b38f59fd1c8e5a83e95a5f06d))
* **ks:** Implement handler notes system and application timeline ([bb4d00b](https://github.com/City-of-Helsinki/yjdh/commit/bb4d00b07941fba97cc347a736cbc5c2c7d2f028))
* **ks:** Implement timeline activity log for applications ([81a979d](https://github.com/City-of-Helsinki/yjdh/commit/81a979d31ed0e7cff22f0078f775bd85e15a655e))
* **ks:** Restore and move 2026 columns to end of Talpa Excel ([029b288](https://github.com/City-of-Helsinki/yjdh/commit/029b2881aa2efb83072e5cd2844af67fb90a6e91))
* **ks:** Secure youth applications listing and linked employer APIs ([79f198e](https://github.com/City-of-Helsinki/yjdh/commit/79f198e6bb8f24f1fcee9a80b7e30d624e23c192))
* **ks:** Update company data from YTJ on application submission ([119b498](https://github.com/City-of-Helsinki/yjdh/commit/119b49877e215ac96d145d49469d3299e8b1ea16))
* **ks:** Use youth's most official name in excel exports & employer UI ([db93b00](https://github.com/City-of-Helsinki/yjdh/commit/db93b007793fb5306a69b57d0477d2e9b0e3de63))


### Bug Fixes

* **ks,backend:** Allow bootstrap CDN on excel-download page only ([c609c26](https://github.com/City-of-Helsinki/yjdh/commit/c609c26f4652be92499bf4ff2f9632267135a10a))
* **ks,backend:** Allow cdn sources on openapi doc pages ([3b3bcea](https://github.com/City-of-Helsinki/yjdh/commit/3b3bcea08c66fef18aa92b17331547095b807ed9))
* **ks,backend:** Drop connect-src from excel-download csp ([1394822](https://github.com/City-of-Helsinki/yjdh/commit/1394822b527bba4a93283e5afe547e2e05da1bc4))
* **ks,backend:** Skip permissions-policy on csp-exempt probes ([cf0f48b](https://github.com/City-of-Helsinki/yjdh/commit/cf0f48b5f4aa7dfdb3285e0273c50f1f6332e742))
* **ks,backend:** Unblock django admin without widening global csp ([5b60c6b](https://github.com/City-of-Helsinki/yjdh/commit/5b60c6bad10f8d6bd75fb1bc1deaddd5b5b6aa66))
* **ks:** Ensure get_mock returns the session-based company ([cc9b09c](https://github.com/City-of-Helsinki/yjdh/commit/cc9b09cab8055a6704f7edeeda99b4f1df395143))
* **ks:** Fix AbstractTargetGroup abstract instantiation type errors ([d93a675](https://github.com/City-of-Helsinki/yjdh/commit/d93a6758b2f915a1438ab41ebd3575ad553211f9))
* **ks:** Fix employer application list initial sorting mismatch ([b4eb10d](https://github.com/City-of-Helsinki/yjdh/commit/b4eb10d4fc9295c00a4e0ecb069dcaa0d86b0cbe))
* **ks:** Ordering, serializer, locale, and query typing ([ff9566e](https://github.com/City-of-Helsinki/yjdh/commit/ff9566ee4591df037e9c8286bf1f67bf34002a5b))
* **ks:** Populate script uses full address ([62718a8](https://github.com/City-of-Helsinki/yjdh/commit/62718a872fabb2e091b090ce38bcc5b91680d3e2))
* **ks:** Skip redundant logout logs for already logged out users ([584797a](https://github.com/City-of-Helsinki/yjdh/commit/584797a79e073a471f35402146ee599306626be5))
* Resolve application sorting, serialization, and UI rendering bugs ([ff9566e](https://github.com/City-of-Helsinki/yjdh/commit/ff9566ee4591df037e9c8286bf1f67bf34002a5b))


### Dependencies

* Bump django from 5.2.15 to 5.2.16 in /backend/kesaseteli ([9281066](https://github.com/City-of-Helsinki/yjdh/commit/9281066bddb38823048bbc6e9e05b6cd208a74d8))
* Bump pillow from 12.2.0 to 12.3.0 in /backend/kesaseteli ([71be4c4](https://github.com/City-of-Helsinki/yjdh/commit/71be4c4343f5ede4abc1db48067440273164285f))
* Bump sqlparse from 0.5.5 to 0.6.0 in /backend/kesaseteli ([26d1bad](https://github.com/City-of-Helsinki/yjdh/commit/26d1bade80892e1213f404bdd348d1eae3f4c42a))


### Documentation

* **ks,handler:** Add application timeline architecture Mermaid diagrams ([d608a7b](https://github.com/City-of-Helsinki/yjdh/commit/d608a7b89f2103db043b3227870e94aa3f801929))
* **ks:** Fix openapi schema for timeline retrieve endpoints ([40290d9](https://github.com/City-of-Helsinki/yjdh/commit/40290d98db88c0e9d97d0d2b1ec35540ffabbb0b))

## [1.17.0](https://github.com/City-of-Helsinki/yjdh/compare/kesaseteli-backend-v1.16.0...kesaseteli-backend-v1.17.0) (2026-06-29)


### Features

* **ks,api:** Add OpenAPI and ReDoc for kesaseteli API ([7c83767](https://github.com/City-of-Helsinki/yjdh/commit/7c837671f73de9a80055cddc9318b45a30378278))
* **ks,backend:** Add Swagger UI documentation route ([75f4634](https://github.com/City-of-Helsinki/yjdh/commit/75f4634da6776bb64df92462e960f38774f90056))
* **ks:** Add summer voucher attachments to Django admin ([c5be55b](https://github.com/City-of-Helsinki/yjdh/commit/c5be55b809b931cfd4ce38a5464dd58d2f4a765b))
* **ks:** Add target group calculation and exclude 2026 columns ([a469e00](https://github.com/City-of-Helsinki/yjdh/commit/a469e0088c0480d34970fbf64f59cb457dd742b4))
* **ks:** Add youth summer voucher inline to youth application admin ([29f0f5a](https://github.com/City-of-Helsinki/yjdh/commit/29f0f5a15a7b0faaba3556b35744939d8913c81f))


### Bug Fixes

* **ks,api:** Redact employee data lookup warning ([9ceec96](https://github.com/City-of-Helsinki/yjdh/commit/9ceec96878f33b89d45f5c47674f6a33d94bbf37))
* **ks,api:** Return 500 when fetch employee data response is invalid ([d1b1a25](https://github.com/City-of-Helsinki/yjdh/commit/d1b1a25d5e1818186562c57495575255fce2c203))
* **ks,backend:** Allow null home city for turvakielto applicants ([a5ceabe](https://github.com/City-of-Helsinki/yjdh/commit/a5ceabed066cf74e1b6b88580a92521a28bc268a))
* **ks,backend:** Don't hardcode SearchField hash key into migrations ([4541277](https://github.com/City-of-Helsinki/yjdh/commit/454127792a0d3e34c1e34fc0e4bdd2e69083b7ee))
* **ks:** Restrict handler permissions to authenticated users ([62ca32e](https://github.com/City-of-Helsinki/yjdh/commit/62ca32e1afd5b9ac9b6bbc4bf07475465a28a09f))


### Dependencies

* **kesaseteli,benefit,shared:** Update to django-resilient-logger 2.3.0 ([15a1b5f](https://github.com/City-of-Helsinki/yjdh/commit/15a1b5f92a75b7931f4f7a318d6aff4d6245f4e3))
* **ks,backend:** Update dependencies to latest ([c202a2e](https://github.com/City-of-Helsinki/yjdh/commit/c202a2e173cf000545f5ed514e9c16baeec29c12))


### Documentation

* **ks,backend:** Document employer application crud endpoints ([25b798c](https://github.com/City-of-Helsinki/yjdh/commit/25b798c603270f962a5db329b2379c9f41aedd91))

## [1.16.0](https://github.com/City-of-Helsinki/yjdh/compare/kesaseteli-backend-v1.15.0...kesaseteli-backend-v1.16.0) (2026-06-11)


### Features

* **ks,employer:** Improve friendly errors for employee data fetch ([9b1014f](https://github.com/City-of-Helsinki/yjdh/commit/9b1014f67107c035419c778f8c4696cf035c665f))
* **ks,employer:** Single submit flow without intermediate saves ([a2d2132](https://github.com/City-of-Helsinki/yjdh/commit/a2d21329659ad69c6e35f6bc86a70fc02833b283))
* **ks:** Disable youth summer voucher creation and updates in admin ([2689f8e](https://github.com/City-of-Helsinki/yjdh/commit/2689f8ee4fc6963aaf5f726963b2aec9dc3d2478))
* **ks:** Display related summer vouchers inline in admin ([1b7fb4d](https://github.com/City-of-Helsinki/yjdh/commit/1b7fb4d946b0a1abea5037f8251c64bb407d489b))


### Dependencies

* **ks,backend:** Upgrade all dependencies but django-resilient-logger ([0ffd964](https://github.com/City-of-Helsinki/yjdh/commit/0ffd9647cd60b6d5f6d8460d10e9675c5b320d43))

## [1.15.0](https://github.com/City-of-Helsinki/yjdh/compare/kesaseteli-backend-v1.14.0...kesaseteli-backend-v1.15.0) (2026-05-29)


### Features

* **ks,shared:** Add compliance logging for VTJ queries ([1f6816c](https://github.com/City-of-Helsinki/yjdh/commit/1f6816c8267ee6d75ebc2aba7e264275b756522d))
* **ks,shared:** Add request ID to VTJ query client and logging ([28fc821](https://github.com/City-of-Helsinki/yjdh/commit/28fc8213efe21a59aa7392060f5a284d6253db99))
* **ks,shared:** Compliance logging for login, logout, mandates ([1ac3df1](https://github.com/City-of-Helsinki/yjdh/commit/1ac3df1300f0a069ddc816fab3491640d33ad311))
* **ks:** Add routed log targets for multi-index resilient logger ([51139ff](https://github.com/City-of-Helsinki/yjdh/commit/51139ff24ae2dd9f0a60f782115de238da58ea44))


### Bug Fixes

* **ks:** Create structured resilient log of auth events ([be3db97](https://github.com/City-of-Helsinki/yjdh/commit/be3db97bab051141e16b8fb3ad3d3c1e5388405e))
* **ks:** Fix type hints and pyrefly issues ([91b6830](https://github.com/City-of-Helsinki/yjdh/commit/91b68309ae19c6e8b6a33b43a3303553bd1054ce))
* **ks:** Improve DVV clients exception reporting ([3f49b25](https://github.com/City-of-Helsinki/yjdh/commit/3f49b252edc9128628127fae7b02ff6d03e146d1))


### Dependencies

* **ks:** Remove elasticsearch 7 from deps ([ea2c589](https://github.com/City-of-Helsinki/yjdh/commit/ea2c589e5818e8541180e47c540bfa3c51ae888d))
* **ks:** Remove shared.audit_log from installed apps ([b97a944](https://github.com/City-of-Helsinki/yjdh/commit/b97a9449bcf7a81e046231c8e98d4f5b888458ba))


### Documentation

* **ks:** Document django-auditlog and django-auditlog-extra usage ([8ca2141](https://github.com/City-of-Helsinki/yjdh/commit/8ca2141d6af0682a5c3fd71f15077e47c11c6983))

## [1.14.0](https://github.com/City-of-Helsinki/yjdh/compare/kesaseteli-backend-v1.13.0...kesaseteli-backend-v1.14.0) (2026-05-27)


### Features

* **ks:** Use SAS token safely with custom Azure blob storage class ([7a11aa2](https://github.com/City-of-Helsinki/yjdh/commit/7a11aa2b166c28a64e2d274195655aaa114e7849))


### Bug Fixes

* **ks:** Remove attachment_file (i.e. URL) from attachment API response ([aa03c3c](https://github.com/City-of-Helsinki/yjdh/commit/aa03c3c19b6c156e72f7479406a46a7898c1768e))


### Dependencies

* **kesaseteli:** Migrate database driver to psycopg v3 ([11c0991](https://github.com/City-of-Helsinki/yjdh/commit/11c0991e29138f45618f23b3c7cb10a7731b7895))

## [1.13.0](https://github.com/City-of-Helsinki/yjdh/compare/kesaseteli-backend-v1.12.0...kesaseteli-backend-v1.13.0) (2026-05-18)


### Features

* **ks,backend,admin:** Add user showable serial number search to admin ([09cdce9](https://github.com/City-of-Helsinki/yjdh/commit/09cdce99e84163883576531c836a10e9bc20cd82))
* **ks,backend:** Add use of randomly generated voucher serial numbers ([09fe360](https://github.com/City-of-Helsinki/yjdh/commit/09fe3604236d07d140fa63b7c1ba409b1b1a807a))
* **ks,shared:** Use persistent Suomi.fi usernames ([990e34e](https://github.com/City-of-Helsinki/yjdh/commit/990e34ea76217b3bc6d92d0e493153aaf957779c))
* **ks:** Add foreign IBAN payment fields ([613f0a4](https://github.com/City-of-Helsinki/yjdh/commit/613f0a4aeda83ce9d73280b6781185d2eabaf6fa))
* **ks:** Provide translations for target groups through API endpoint ([593807e](https://github.com/City-of-Helsinki/yjdh/commit/593807e9902ff39dd5ba60ac9b53687ac7d15b4f))


### Bug Fixes

* **ks,shared:** Logout redirection to relay state ([bcf850f](https://github.com/City-of-Helsinki/yjdh/commit/bcf850fd90eaec82c756097ca6fda651f334ba91))
* **ks,shared:** Suomi-fi logout relay state handling for next-url ([e66a1a3](https://github.com/City-of-Helsinki/yjdh/commit/e66a1a35c7c5b27be7dbcc7c4d1581e6c840ce32))


### Dependencies

* Bump django from 5.2.13 to 5.2.14 in /backend/kesaseteli ([63b14d6](https://github.com/City-of-Helsinki/yjdh/commit/63b14d6cd048a39717e622a676f1d20a35bc4495))

## [1.12.0](https://github.com/City-of-Helsinki/yjdh/compare/kesaseteli-backend-v1.11.0...kesaseteli-backend-v1.12.0) (2026-04-30)


### Features

* **kesaseteli,admin:** Add custom admin site for context management ([3721d49](https://github.com/City-of-Helsinki/yjdh/commit/3721d49fb38e6494d91b3518da0bde104a985091))
* **kesaseteli,admin:** Admin employer applications and vouchers ([ab9ed4b](https://github.com/City-of-Helsinki/yjdh/commit/ab9ed4bf66c38bca98c64fdec975243cb7fc6196))
* **kesaseteli,admin:** Admin youth applications and summer vouchers ([9a3a4bb](https://github.com/City-of-Helsinki/yjdh/commit/9a3a4bbb6386feed93ccc2de4c782f2594b59cf9))
* **kesaseteli,admin:** Import schools ([8849897](https://github.com/City-of-Helsinki/yjdh/commit/8849897b9dc645cb6a136bfa26864909adfad3b4))
* **kesaseteli,admin:** Login to admin site with ADFS ([9808a43](https://github.com/City-of-Helsinki/yjdh/commit/9808a43fd04435e9e9e5ab6a5cff0bc8bfdb3159))
* **kesaseteli,admin:** More features in school admin page ([2612cea](https://github.com/City-of-Helsinki/yjdh/commit/2612cea70ebc655bbd2345192252a3b67928ab4a))
* **kesaseteli,admin:** Register organisation to admin site ([cf3f359](https://github.com/City-of-Helsinki/yjdh/commit/cf3f3595d34191a688e7eb01b82299a7ff4195e6))
* **kesaseteli,admin:** Resend youth summer vouchers ([cb7d6ca](https://github.com/City-of-Helsinki/yjdh/commit/cb7d6ca2a79682bc45b96ed163e433aed261f518))
* **kesaseteli,admin:** Show "is up to date" info for email templates ([a48d91d](https://github.com/City-of-Helsinki/yjdh/commit/a48d91dde36778e70eeedfe1839631e37e257ddf))
* **kesaseteli,admin:** Show more new auditlog fields in django admin ([0a97113](https://github.com/City-of-Helsinki/yjdh/commit/0a97113b09d107a5444be29d93c7fde52a23909c))
* **kesaseteli,admin:** Tools for semi automated admin management ([a861f35](https://github.com/City-of-Helsinki/yjdh/commit/a861f35cae5423640903d75494e15c45537e9418))
* **kesaseteli,backend:** Don't auditlog VTJ JSON fields ([3e52897](https://github.com/City-of-Helsinki/yjdh/commit/3e528975bcc91cae47cf2172f3c29ef2b4a37709))
* **kesaseteli,backend:** Fuzzy match surname in fetch_employee_data ([f480123](https://github.com/City-of-Helsinki/yjdh/commit/f480123f03094a18e32ac07da1611a564972222f))
* **kesaseteli,backend:** Remove historical models as unnecessary ([1af1a84](https://github.com/City-of-Helsinki/yjdh/commit/1af1a84b7532a84c0904691b8997f787aaec811c))
* **kesaseteli:** Add API endpoint for summer voucher configuration ([f305951](https://github.com/City-of-Helsinki/yjdh/commit/f305951fa67f1b03e5801127eb3758fbdc5375aa))
* **kesaseteli:** Add API endpoint to list available target groups ([7a2f104](https://github.com/City-of-Helsinki/yjdh/commit/7a2f1048880c7bcdb2623c18fc44ce7bd2b6e451))
* **kesaseteli:** Add description property to target group ([b73084a](https://github.com/City-of-Helsinki/yjdh/commit/b73084ac3a74bc20552a6c2c11f1e4789d4cf462))
* **kesaseteli:** Change verbose name for employer appl. and voucher ([0235932](https://github.com/City-of-Helsinki/yjdh/commit/02359324d34471341a0145f279faa5db8e24c2b8))
* **kesaseteli:** Docker-entrypoint to create summer voucher config ([99cfad6](https://github.com/City-of-Helsinki/yjdh/commit/99cfad6d29171df751aa7203c0505e7bdca50077))
* **kesaseteli:** Migrate summer voucher serial numbers to foreign keys ([fa61eed](https://github.com/City-of-Helsinki/yjdh/commit/fa61eedf7bff950f069488c064a62f8ff050f77c))
* **kesaseteli:** Mngmt.cmd. to create summer voucher config instance ([3cdaa45](https://github.com/City-of-Helsinki/yjdh/commit/3cdaa45dd225444d1d164653e52f4f17775d478e))
* **kesaseteli:** Models and base files for email templates ([ca19e0c](https://github.com/City-of-Helsinki/yjdh/commit/ca19e0c040cecde96c8439e77622d69cd4e038e5))
* **kesaseteli:** Reject appl. if no summer voucher config for year ([584c4b9](https://github.com/City-of-Helsinki/yjdh/commit/584c4b90be2df94f9ddaa6e7f5d31e08eb95f950))
* **kesaseteli:** Summer voucher configuration ([d9cd7b0](https://github.com/City-of-Helsinki/yjdh/commit/d9cd7b06576a19747f6c4462f4cc76bc5fec8c6f))
* **kesaseteli:** Upgrade from PostgreSQL 13 → 17 ([91e03f1](https://github.com/City-of-Helsinki/yjdh/commit/91e03f11c1d35f0848d7d3c751845c1529bf5ebc))
* **kesaseteli:** Upgrade YTJ client to use v3 endpoint ([e688f74](https://github.com/City-of-Helsinki/yjdh/commit/e688f748d2f9e4a435a38f056ace7f23e5421c9f))
* **ks,admin:** Full permissions for superuser ([43dde8f](https://github.com/City-of-Helsinki/yjdh/commit/43dde8f7e9d3ebdadc6da4542093858c58694bfc))
* **ks,api:** Add adfs auth related configuration ([ac6a3f9](https://github.com/City-of-Helsinki/yjdh/commit/ac6a3f910afebc5050a2f6a807d9d1f0ac355e1c))
* **ks,api:** Employer can delete draft application ([3895481](https://github.com/City-of-Helsinki/yjdh/commit/38954810042c32955d2abbee804da3d5ee9cdac6))
* **ks,backend,frontend:** Use .env.kesaseteli-&lt;app&gt; files ([246be9b](https://github.com/City-of-Helsinki/yjdh/commit/246be9bbfeebc2119238adbaca0d6eff07c27bac))
* **ks,backend:** Add & populate Company.created_at & modified_at fields ([7b8a302](https://github.com/City-of-Helsinki/yjdh/commit/7b8a302b9173aa686d862391c9a50b3a569cd598))
* **ks,backend:** Add 15, 18 y.o. Helsinkian target groups, not defaults ([eec29b8](https://github.com/City-of-Helsinki/yjdh/commit/eec29b834f7e02fa5161570c9cd445829b42d561))
* **ks,backend:** Add django-filter package ([520577c](https://github.com/City-of-Helsinki/yjdh/commit/520577c3bb3d11885e3335e10d41d65a8a0b3369))
* **ks,backend:** Add EmployerApplicationViewSet limit+offset pagination ([4953152](https://github.com/City-of-Helsinki/yjdh/commit/495315209dce8af64ed412a07d27b9b101792b9a))
* **ks,backend:** Add OrganizationType enum & Company.organization_type ([861a801](https://github.com/City-of-Helsinki/yjdh/commit/861a8013594a0475faf08dff3c1b19f23844f356))
* **ks,backend:** Allow filtering & ordering EmployerApplicationViewSet ([bc70a4b](https://github.com/City-of-Helsinki/yjdh/commit/bc70a4b0879162940eba50e5fd3554cd181ad4ad))
* **ks,backend:** Configure & use auditlog + auditlog_extra ([240c435](https://github.com/City-of-Helsinki/yjdh/commit/240c435c0857f14e1e099ef7f8249185f3aaa4d6))
* **ks,backend:** Improve health and readiness endpoints ([11fa434](https://github.com/City-of-Helsinki/yjdh/commit/11fa434af281f83d1d8f60b9a828d2607cadbcf4))
* **ks,backend:** Index Company.name for search & ordering performance ([530697e](https://github.com/City-of-Helsinki/yjdh/commit/530697e6f0c5b6617635dd289dff301084fa377a))
* **ks,backend:** Index EmployerApplication timestamps & status field ([83b0455](https://github.com/City-of-Helsinki/yjdh/commit/83b0455ad796eb64f63912d6674f72da0dd52605))
* **ks,backend:** Make Company.business_id unique ([bdb8f27](https://github.com/City-of-Helsinki/yjdh/commit/bdb8f27ea2bd47d146abb6c6e78f2d73ff786b26))
* **ks,backend:** Upgrade Django 5.1→5.2 and all packages ([ac8059e](https://github.com/City-of-Helsinki/yjdh/commit/ac8059eb8e17579449dcc2fd58b3b30c9e123fa4))
* **ks,handler:** Notify about VTJ -data-restriction in Handlers UI ([f9f8304](https://github.com/City-of-Helsinki/yjdh/commit/f9f8304360bb348131c76fe646b479f0efdb3f3a))
* **ks,shared:** Encourage for full employer street address ([3b47a15](https://github.com/City-of-Helsinki/yjdh/commit/3b47a153bd27bee38ea4e87d92882aeb77442ae0))
* **ks:** Add field to indicate VTJ-non-disclosure restriction ([54c94e5](https://github.com/City-of-Helsinki/yjdh/commit/54c94e52c667304e59ee50df8f7014a11bd6fe63))
* **ks:** Add VTJ-non-disclosure field to excel exporter ([9822bb0](https://github.com/City-of-Helsinki/yjdh/commit/9822bb0f35723d6d693953c8d05839bcd98f1079))
* **ks:** Audit log access to change/history/delete django admin views ([1cc9754](https://github.com/City-of-Helsinki/yjdh/commit/1cc97549f137f5c687b226e6763090f3271ff512))
* **ks:** Auto select YouthApplication on YouthSummervoucher ([eda7a50](https://github.com/City-of-Helsinki/yjdh/commit/eda7a5084c88018777829046848378276522798a))
* **ks:** Data migration to handle vtj-restriction for history data ([f74345d](https://github.com/City-of-Helsinki/yjdh/commit/f74345de74e6ebe196c74a3301c27d4d5e795205))
* **ks:** Manamenent command to cleanup draft and expired application ([9677fc4](https://github.com/City-of-Helsinki/yjdh/commit/9677fc4efe0556e6cea4fd270c0680e85a1c6938))
* **ks:** Override User and Group admins ([6c83f13](https://github.com/City-of-Helsinki/yjdh/commit/6c83f137c8e0f8ac2eeeb44e4178bc0180a1a734))
* **ks:** Remove referencable employment fields ([b2744ce](https://github.com/City-of-Helsinki/yjdh/commit/b2744ce8a192acd124e8335dc936193b6aa56281))
* **ks:** Remove target_group field from employer summer voucher ([31909cc](https://github.com/City-of-Helsinki/yjdh/commit/31909cc074667f034a836fc52e07d6face2a3137))
* **ks:** Security fix and birthdate field into employer app handling ([56761e9](https://github.com/City-of-Helsinki/yjdh/commit/56761e9b679827f9e86e79d7119701f1d8884ddd))
* **ks:** Target group field in youth application ([8478765](https://github.com/City-of-Helsinki/yjdh/commit/8478765f423774cd55088434cecac7df21034051))
* **shared,admin:** Login form can be hidden if context disables it ([a9ec357](https://github.com/City-of-Helsinki/yjdh/commit/a9ec35726ee945d7819247699d1a3e0ecd5f6b72))
* Update remaining pyproject.toml files to use ruff with python 3.12 ([f2c02a8](https://github.com/City-of-Helsinki/yjdh/commit/f2c02a84ef619522f93a2afcf94bb1e57c75d73d))
* Upgrade to Python 3.12 in shared backend and in kesaseteli ([e622132](https://github.com/City-of-Helsinki/yjdh/commit/e622132b4db15738a39ecc678386c7f9711348ab))


### Bug Fixes

* **kesaseteli:** Add fixture to enable admin site on every unit test ([1c59891](https://github.com/City-of-Helsinki/yjdh/commit/1c598915583fac57d19520ca9e3d848a3894e7c7))
* **kesaseteli:** Add organization_type to organisation serializer ([6dbe5e0](https://github.com/City-of-Helsinki/yjdh/commit/6dbe5e0fe2806539752e8f357a5a2d0f65771190))
* **ks,api:** Employee name is removed from EmployerSumemrVoucher ([90d1417](https://github.com/City-of-Helsinki/yjdh/commit/90d1417635ca1f172985d4d6c8c5b7c345fc260c))
* **ks,backend:** Fix creating company with None address values ([1f7c58b](https://github.com/City-of-Helsinki/yjdh/commit/1f7c58bfd0e2e87279b255a869c04d6f4a15a2c8))
* **ks,backend:** Make excel-download page better UI-wise ([5f36438](https://github.com/City-of-Helsinki/yjdh/commit/5f36438d2bbe9902e67777d0f9dd1da9daae823e))
* **ks,backend:** Update migrations after merging of PR [#3871](https://github.com/City-of-Helsinki/yjdh/issues/3871) ([5e09a54](https://github.com/City-of-Helsinki/yjdh/commit/5e09a548fd1dc5edea4f2e86516e4c67fb2d4cd5))
* **ks,employer:** Allow employer UI as logout redirect host ([2f35af3](https://github.com/City-of-Helsinki/yjdh/commit/2f35af36972c134f9309f283e7ac74b9463531af))
* **ks,employer:** Draft application selection ([f9d3e8a](https://github.com/City-of-Helsinki/yjdh/commit/f9d3e8a01426a3ed9c6f3ddae28811d8174760dd))
* **ks:** Adfs claim mapping for email ([596723b](https://github.com/City-of-Helsinki/yjdh/commit/596723beb286439fcd62a14ba46a0c51de9b172e))
* **ks:** Adfs logout handling ([240d21f](https://github.com/City-of-Helsinki/yjdh/commit/240d21ff78ed3a206dfa27bde130c6c8bbb83d83))
* **ks:** Admin should override get_queryset instead of just `queryset` ([1035b65](https://github.com/City-of-Helsinki/yjdh/commit/1035b651d7f6077f4f3a3fac9bedab89ac4f9959))
* **ks:** Always return None when user company could not be found ([7c29b37](https://github.com/City-of-Helsinki/yjdh/commit/7c29b370e384ce758e37810dd4eba1602c3e6874))
* **ks:** Company creation when YTJ does not provide all data ([f870afb](https://github.com/City-of-Helsinki/yjdh/commit/f870afb8a51563df1759c9f5f66789379a8b4c4b))
* **ks:** Create organisation also when not found from YTJ ([a5469a8](https://github.com/City-of-Helsinki/yjdh/commit/a5469a82312d16770ef28003a00d9230a63e8ad5))
* **ks:** Employer app filter defaults showing companys apps ([13e36df](https://github.com/City-of-Helsinki/yjdh/commit/13e36dfa4be3ef92053e3a7048ecc5812be2b343))
* **ks:** Employer application should allow empty target group ([ddef4d4](https://github.com/City-of-Helsinki/yjdh/commit/ddef4d41c5f4db3e111e68aa97ddbe0199747737))
* **ks:** Handle AD authentication timeout gracefully ([2a2d93c](https://github.com/City-of-Helsinki/yjdh/commit/2a2d93c42c258dfe8ae4ed906034c4a84910ed7d))
* **ks:** Handle cancelled login and suomi-fi -logout next-path ([b598d62](https://github.com/City-of-Helsinki/yjdh/commit/b598d6253ab5bd294013e3b9ec82a26b32631327))
* **ks:** Handle missing birthdates gracefully in youth excel export ([6ab0f46](https://github.com/City-of-Helsinki/yjdh/commit/6ab0f46ff58a67d527aa8c625ad15b8cf65b0b9c))
* **ks:** Normal user should always represent some company ([afb994b](https://github.com/City-of-Helsinki/yjdh/commit/afb994bdb06e8b108da0cd3385bd1cce8d9d13cb))
* **ks:** Remove employee_ssn from fetch_employee_data & some others ([cb4e7b9](https://github.com/City-of-Helsinki/yjdh/commit/cb4e7b9fa6d5169e454279593859b3411649a479))
* **ks:** Silent loss of VTJ non-disclosure status if VTJ was disabled ([ce3ef17](https://github.com/City-of-Helsinki/yjdh/commit/ce3ef1791bd2878e84c9c760c030d1dfc7c159cf))
* Null pointer exception in excel exporter ([339403b](https://github.com/City-of-Helsinki/yjdh/commit/339403b00aa354d22665e6805e613d1b702142ee))


### Dependencies

* Bump django from 5.2.11 to 5.2.12 in /backend/kesaseteli ([51315e2](https://github.com/City-of-Helsinki/yjdh/commit/51315e27374063d30830d3f0209d89aa1bdf73a6))
* Bump django from 5.2.12 to 5.2.13 in /backend/kesaseteli ([4baa084](https://github.com/City-of-Helsinki/yjdh/commit/4baa084c9cb74cac3a04616478c18eeeb8560491))
* Bump pillow from 12.1.1 to 12.2.0 in /backend/kesaseteli ([51d67d2](https://github.com/City-of-Helsinki/yjdh/commit/51d67d2d47c9a4184323235eec79d8c0a90412eb))
* Bump pyjwt from 2.11.0 to 2.12.0 in /backend/kesaseteli ([87e11b7](https://github.com/City-of-Helsinki/yjdh/commit/87e11b7db742800b00dcfcb6812e3eeb589864fd))
* **deps:** Bump azure-core in /backend/kesaseteli ([a3ed2fd](https://github.com/City-of-Helsinki/yjdh/commit/a3ed2fd3e0478458dee323e1927c20fc9996fce9))
* **deps:** Bump pillow from 12.0.0 to 12.1.1 in /backend/kesaseteli ([46ec9b2](https://github.com/City-of-Helsinki/yjdh/commit/46ec9b23af81898139aa0c5cfb49c2faae8c96ab))
* **kesaseteli:** Replace old pytest-freezegun with newer pytest-freezer ([7b023be](https://github.com/City-of-Helsinki/yjdh/commit/7b023bed1f703764f1ce061b1229c0ace1d27db9))
* **kesaseteli:** Upgrade backend packages, use django 5.1 ([e16ca81](https://github.com/City-of-Helsinki/yjdh/commit/e16ca8173fdb9725502d8f97a8b89ff0b98f5c6f))
* **kesaseteli:** Upgrade pip-tools to 7.5.2 so it works with pip 25.3 ([0ae06bc](https://github.com/City-of-Helsinki/yjdh/commit/0ae06bc3301cce5fcf91731afe4c1d483070f829))


### Documentation

* Add note about about test data generation ([a8fe0b4](https://github.com/City-of-Helsinki/yjdh/commit/a8fe0b4acfb6074cea1459098c1c66cf119a3a1e))
* **env:** Add DATABASE_URL environment variable in env example ([b8041f1](https://github.com/City-of-Helsinki/yjdh/commit/b8041f19a9b65d97acd51fd1818b49f04a3e3f17))
* **kesaseteli:** Application endpoints and ADFS configuration ([e275325](https://github.com/City-of-Helsinki/yjdh/commit/e275325eb9fe886b8e9fd85ee2f02603294c03d6))
* **kesaseteli:** Document authentication methods by UI ([6226900](https://github.com/City-of-Helsinki/yjdh/commit/6226900f675bcc736291a0149aeb19d71e97e8d9))
* **kesaseteli:** Improve summer voucher config docs ([a3fc7f5](https://github.com/City-of-Helsinki/yjdh/commit/a3fc7f571d952c43e1aab84c646c9b9d0a68f50d))
* **kesaseteli:** Management command documentation ([e81f712](https://github.com/City-of-Helsinki/yjdh/commit/e81f712483c0c43ab6176023294a2f6c531d0d49))
* **kesaseteli:** Yearly configuration and email templates management ([cf7df28](https://github.com/City-of-Helsinki/yjdh/commit/cf7df28de337d1c3cefc95986f79e60592d20c07))
* **ks:** Clarify target-group helper docstrings ([700db09](https://github.com/City-of-Helsinki/yjdh/commit/700db09318ea348f774cc4f55b02055e818abb9e))

## [1.11.0](https://github.com/City-of-Helsinki/yjdh/compare/kesaseteli-backend-v1.10.5...kesaseteli-backend-v1.11.0) (2025-12-19)


### Features

* **kesaseteli:** Set school list for year 2026 ([90f200f](https://github.com/City-of-Helsinki/yjdh/commit/90f200fba5565329d137fb940885b5eb68e22b89))
* **kesaseteli:** Update target group ages from 16 → 16/17 for year 2026 ([a59ac5e](https://github.com/City-of-Helsinki/yjdh/commit/a59ac5ead84407896c45c8035df6c98bf16a3f45))

## [1.10.5](https://github.com/City-of-Helsinki/yjdh/compare/kesaseteli-backend-v1.10.4...kesaseteli-backend-v1.10.5) (2025-12-05)


### Dependencies

* **deps:** Bump django from 4.2.26 to 4.2.27 in /backend/kesaseteli ([c1f7214](https://github.com/City-of-Helsinki/yjdh/commit/c1f72149864650b49d0d2002b87bd433886d5c4c))

## [1.10.4](https://github.com/City-of-Helsinki/yjdh/compare/kesaseteli-backend-v1.10.3...kesaseteli-backend-v1.10.4) (2025-11-11)


### Bug Fixes

* Postgres database to use database url + password combination ([7e539d0](https://github.com/City-of-Helsinki/yjdh/commit/7e539d0a4872f194d414c24da4386475fcf1e7b3))
* **tests:** Fix Kesäseteli test case failing when run in parallel ([990a063](https://github.com/City-of-Helsinki/yjdh/commit/990a063e2e28cef3d4e2d8e9ff19c586a6e3173c))


### Dependencies

* **deps:** Bump django from 4.2.24 to 4.2.25 in /backend/kesaseteli ([3d71553](https://github.com/City-of-Helsinki/yjdh/commit/3d71553d4984451c0a6544bb6fcc52b5fa097989))
* **deps:** Bump django from 4.2.25 to 4.2.26 in /backend/kesaseteli ([3f67ff6](https://github.com/City-of-Helsinki/yjdh/commit/3f67ff63fbd5c651353adbd1975ee7ca8ec176cb))
* **kesaseteli:** Replace black, flake8 and isort with ruff ([aeb2e07](https://github.com/City-of-Helsinki/yjdh/commit/aeb2e07ee5c135be9bc742b9e1c5a99b6e523244))
* Replace black, flake8 and isort with ruff in pre-commit ([6f7c1f1](https://github.com/City-of-Helsinki/yjdh/commit/6f7c1f1fd955a2d1230abf6b98ee93d9f09bbaab))


### Documentation

* **kesaseteli:** Update documentation on code format ([06ac65a](https://github.com/City-of-Helsinki/yjdh/commit/06ac65a1a61d816be54c2feb17b404224fd1a930))
* **kesaseteli:** Update README ([9be0852](https://github.com/City-of-Helsinki/yjdh/commit/9be0852db143ee201b860062b22ff667c31f5f2a))

## [1.10.3](https://github.com/City-of-Helsinki/yjdh/compare/kesaseteli-backend-v1.10.2...kesaseteli-backend-v1.10.3) (2025-09-16)


### Bug Fixes

* **kesaseteli:** Disable Django Rest Framework Browsable API & fix tests ([d3b5afa](https://github.com/City-of-Helsinki/yjdh/commit/d3b5afa6867c9317df1080a13f341b2c691d30d2))

## [1.10.2](https://github.com/City-of-Helsinki/yjdh/compare/kesaseteli-backend-v1.10.1...kesaseteli-backend-v1.10.2) (2025-09-12)


### Dependencies

* **deps:** Bump django from 4.2.14 to 4.2.24 in /backend/kesaseteli ([00e8f97](https://github.com/City-of-Helsinki/yjdh/commit/00e8f9760e7067e93215c4e44a1cd28e86df4551))

## [1.10.1](https://github.com/City-of-Helsinki/yjdh/compare/kesaseteli-backend-v1.10.0...kesaseteli-backend-v1.10.1) (2024-09-26)


### Bug Fixes

* Update Suomi.fi IDP test/production metadata ([9ad2230](https://github.com/City-of-Helsinki/yjdh/commit/9ad22307b3f8fcc24c559e4544ad01ebdc75c643))

## [1.10.0](https://github.com/City-of-Helsinki/yjdh/compare/kesaseteli-backend-v1.9.0...kesaseteli-backend-v1.10.0) (2024-07-26)


### Features

* Upgrade Django to 4.2 & all dependencies except black/isort/flake8 ([2cc6daf](https://github.com/City-of-Helsinki/yjdh/commit/2cc6dafec36f7868d443e94c9927d83d0a20dcfc))
* Upgrade Kesäseteli's backend to Red Hat's ubi9 image of Python 3.9 ([fce22cb](https://github.com/City-of-Helsinki/yjdh/commit/fce22cbbe84c434e3d19d34f1a73d3d9539d552f))


### Bug Fixes

* **kesaseteli:** Downgrade to elasticsearch v7 to fix send_audit_log ([6d38c02](https://github.com/City-of-Helsinki/yjdh/commit/6d38c0242184b5271e46cd6797ceb6f38dc32bc3))

## [1.9.0](https://github.com/City-of-Helsinki/yjdh/compare/kesaseteli-backend-v1.8.0...kesaseteli-backend-v1.9.0) (2024-05-07)


### Features

* **ks-backend:** Add create_without_ssn endpoint & tests for it ([097b099](https://github.com/City-of-Helsinki/yjdh/commit/097b09944c83e03ff0dae0848ab07d33f3dc8900))
* **ks-handler:** Add UI for creating youth application without SSN ([e46958c](https://github.com/City-of-Helsinki/yjdh/commit/e46958cdee39abc3fd5c2fada5e2b2e894e8be95))

## [1.8.0](https://github.com/City-of-Helsinki/yjdh/compare/kesaseteli-backend-v1.7.0...kesaseteli-backend-v1.8.0) (2024-02-28)


### Features

* **kesaseteli:** Add fallback youth summer voucher logo without price ([4a01aec](https://github.com/City-of-Helsinki/yjdh/commit/4a01aec822f53e7e963ebc74000df8e1076f5e97))

## [1.7.0](https://github.com/City-of-Helsinki/yjdh/compare/kesaseteli-backend-v1.6.0...kesaseteli-backend-v1.7.0) (2024-02-14)


### Features

* Permit more names in YouthApplication (first|last)_name & school ([cc10fb1](https://github.com/City-of-Helsinki/yjdh/commit/cc10fb15ae0be349f3c5a751c113cefd4f75e912))

## [1.6.0](https://github.com/City-of-Helsinki/yjdh/compare/kesaseteli-backend-v1.5.0...kesaseteli-backend-v1.6.0) (2024-02-13)


### Features

* Parametrize youth summer voucher email templates & update for 2024 ([32a0e1c](https://github.com/City-of-Helsinki/yjdh/commit/32a0e1c4d05dad2809aa9e17c06d845a4d1ccffe))

## [1.5.0](https://github.com/City-of-Helsinki/yjdh/compare/kesaseteli-backend-v1.4.0...kesaseteli-backend-v1.5.0) (2024-02-01)


### Features

* **kesaseteli:** Add annual Excel download for previous year ([8eca4e7](https://github.com/City-of-Helsinki/yjdh/commit/8eca4e789b1cb22a1ed221887437a6d499cf2aff))

## [1.4.0](https://github.com/City-of-Helsinki/yjdh/compare/kesaseteli-backend-v1.3.1...kesaseteli-backend-v1.4.0) (2024-01-29)


### Features

* **kesaseteli:** Update salary to 500e & year to 2024 in voucher email ([9135157](https://github.com/City-of-Helsinki/yjdh/commit/9135157820c8b51cc151963a3bcedae09202a0b7))
* **kesaseteli:** Update summer voucher price for year 2024 to 350e ([22ae6aa](https://github.com/City-of-Helsinki/yjdh/commit/22ae6aa3f3789638aa32edc18b2af49558a948e0))
* **kesaseteli:** Update target groups for year 2024, update tests ([6a527ba](https://github.com/City-of-Helsinki/yjdh/commit/6a527badb87ee83302541cdd82a2391fac149821))
* Specify Excel exporter's salary & sum fields as €, cast sum as int ([401f815](https://github.com/City-of-Helsinki/yjdh/commit/401f8157f5b80bf67e1de19fd505e1bfdd754859))

## [1.3.1](https://github.com/City-of-Helsinki/yjdh/compare/kesaseteli-backend-v1.3.0...kesaseteli-backend-v1.3.1) (2024-01-16)


### Bug Fixes

* Upgrade all Finnish SSN related code to support new format ([490fd61](https://github.com/City-of-Helsinki/yjdh/commit/490fd610a11ac9eef0a181350b1a1af4c232a566))

## [1.3.0](https://github.com/City-of-Helsinki/yjdh/compare/kesaseteli-backend-v1.2.0...kesaseteli-backend-v1.3.0) (2023-12-14)


### Features

* **ks-backend:** Set default EMAIL_HOST to relay.hel.fi ([94ba1fb](https://github.com/City-of-Helsinki/yjdh/commit/94ba1fb96cb9d9026908dbaae59ef83010e3c909))
* Upgrade django to 3.2.23 (i.e. latest 3.2.x) in all backends ([410ac0e](https://github.com/City-of-Helsinki/yjdh/commit/410ac0e2f042774e0fdd12a862242ce481dff46b))

## [1.2.0](https://github.com/City-of-Helsinki/yjdh/compare/kesaseteli-backend-v1.1.0...kesaseteli-backend-v1.2.0) (2023-06-08)


### Features

* **ks-backend:** Add summer voucher ID to fetch_employee_data I/O ([031f8ec](https://github.com/City-of-Helsinki/yjdh/commit/031f8ec8db1427e2fcb4e13ec4c5ed8f122897d2))
* **ks-employer-frontend:** Autofill employee data ([f1258f6](https://github.com/City-of-Helsinki/yjdh/commit/f1258f6889ac6dd97fe5e3c621795dbfa2b3a0d8))

## [1.1.0](https://github.com/City-of-Helsinki/yjdh/compare/kesaseteli-backend-v1.0.0...kesaseteli-backend-v1.1.0) (2023-06-02)


### Features

* **ks-backend:** Add fetch_employee_data endpoint to fill employee form ([5a9cdd7](https://github.com/City-of-Helsinki/yjdh/commit/5a9cdd78b995a87a7cf87dd3ff128024ec409d4c))
