<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->
**Table of Contents**  *generated with [DocToc](https://github.com/thlorenz/doctoc)*

- [Verification Tokens](#verification-tokens)
  - [Overview](#overview)
  - [Generic Relation Schema](#generic-relation-schema)
  - [End-to-End Youth Additional Info Verification Flow](#end-to-end-youth-additional-info-verification-flow)
  - [Token Lifecycle & Cleanup](#token-lifecycle--cleanup)
  - [Security Properties & Limitations](#security-properties--limitations)
    - [What It Protects](#what-it-protects)
    - [Limitations & Non-Goals](#limitations--non-goals)
  - [Manager Usage Examples](#manager-usage-examples)

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

# Verification Tokens

The `verification_tokens` app provides short-lived, single-use verification PIN tokens attached to models via Django's `ContentType` framework. Its manager API is aligned with City of Helsinki's `kukkuu` and `palvelutarjotin` implementations.

---

## Overview

Verification tokens are currently used to verify anonymous youth applicants (users without an authenticated handler session) before they submit additional information for a `YouthApplication` in the `ADDITIONAL_INFORMATION_REQUESTED` status (`can_set_additional_info`).

---

## Generic Relation Schema

`VerificationToken` links to any target model instance using:

* **`content_type`**: Foreign key to Django's `ContentType` model (e.g., `youthapplication`).
* **`object_id`**: Indexed `TextField` storing `str(obj.pk)` so UUID and integer primary keys are supported uniformly.
* **`content_object`**: `GenericForeignKey` combining `content_type` and `object_id`.
* **`key`**: 6-digit numeric PIN generated via `secrets.randbelow(1_000_000)`.
* **`verification_type`**: Purpose identifier (e.g., `VerificationToken.ADDITIONAL_INFO`).
* **`email`**: Optional recipient email address copied when the token is issued.
* **`expiry_date`**: Optional expiration timestamp (defaults to `settings.VERIFICATION_TOKEN_VALID_MINUTES = 30` minutes after creation).
* **`is_active`**: Boolean flag tracking whether the token can still be used.

---

## End-to-End Youth Additional Info Verification Flow

1. A handler requests additional information, transitioning the `YouthApplication` to `ADDITIONAL_INFORMATION_REQUESTED`. No PIN code is sent automatically.
2. The applicant opens the confirmation page and explicitly requests a verification code via `POST /v1/youthapplications/{id}/request-verification/`.
3. If the application is in `ADDITIONAL_INFORMATION_REQUESTED`, the backend calls `VerificationToken.objects.deactivate_and_create_token(...)` to invalidate any prior active tokens for that application and emails a new 6-digit PIN to `youth_application.email`.
4. The applicant submits the PIN via `POST /v1/youthapplications/{id}/verify/`. The backend locks the matching active, unexpired token with `select_for_update()`, calls `token.consume()`, and sets `verified_youth_application_<id> = True` in the Django session.
5. The applicant submits additional information via `POST /v1/youthapplications/{id}/additional_info/`, which requires either an authenticated handler (`HandlerPermission`) or the verified session flag.

---

## Token Lifecycle & Cleanup

* **Single active token per `(object, verification_type)`**: Requesting a new PIN via `deactivate_and_create_token()` atomically marks previous active tokens for that application (including already-expired rows still marked `is_active=True`) as inactive.
* **Single-use**: Calling `consume()` marks the token `is_active=False` immediately upon verification.
* **Expiration**: Tokens expire after `settings.VERIFICATION_TOKEN_VALID_MINUTES` (30 minutes) by default. `filter_active_tokens()` excludes expired rows unless `include_expired=True` is passed.
* **Application cascade deletion**: `YouthApplication` defines `verification_tokens = GenericRelation("verification_tokens.VerificationToken")`, so deleting an application—including via the `clean_rejected_youth_applications` and `clean_old_youth_applications` daily jobs—also deletes its token rows and copied email addresses.
* **Scheduled token cleanup**: The daily job `verification_tokens.jobs.daily.clean_invalid_verification_tokens` (executed by `manage.py runjobs daily`) calls `VerificationToken.objects.clean_invalid_tokens()` to remove inactive and expired token rows.

---

## Security Properties & Limitations

### What It Protects
* Prevents submitting additional information with only an application URL or UUID; access to the applicant's email address is required to retrieve the PIN.
* Avoids sending unsolicited verification codes before the applicant initiates the verification flow.
* Uses Python's cryptographically secure `secrets.randbelow` for PIN generation and strictly scopes lookups by `object_id` when given a model instance.
* Marks tokens inactive atomically on verification (`select_for_update()` + `consume()`) and on resend.

### Limitations & Non-Goals
* Verification tokens are not a substitute for strong user authentication.
* This app does not implement per-application brute-force attempt counters or rate limiting (exposure is bounded by the 30-minute expiry window and single-use invalidation).
* Session verification gating is enforced on `additional_info` and is not applied to unrelated endpoints.

---

## Manager Usage Examples

```python
from django.db import transaction

from verification_tokens.models import VerificationToken

# Atomically deactivate prior tokens of the same type and create a new 6-digit PIN
token = VerificationToken.objects.deactivate_and_create_token(
    youth_application,
    VerificationToken.ADDITIONAL_INFO,
    email=youth_application.email,
)

# Find and consume an active, unexpired token atomically so it cannot be reused
with transaction.atomic():
    matched_token = (
        VerificationToken.objects.filter_active_tokens(
            youth_application,
            key=submitted_code,
            verification_type=VerificationToken.ADDITIONAL_INFO,
        )
        .select_for_update()
        .first()
    )
    if matched_token:
        matched_token.consume()

# Delete inactive and expired tokens (returns number of deleted rows)
deleted_count = VerificationToken.objects.clean_invalid_tokens()
```
