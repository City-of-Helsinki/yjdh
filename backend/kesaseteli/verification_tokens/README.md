# yjdh-youth-pin

## When is the PIN code needed?

It is required when an anonymous youth applicant (not an authenticated
handler) needs to submit additional information for a YouthApplication that
is in the ADDITIONAL_INFORMATION_REQUESTED status 
(can_set_additional_info).

(Note: Currently only additional_info enforces the verified session flag;
post_attachment does not check it.)

## When is the PIN code received?

The code is not sent automatically upon activation or in the handler's 
message email. It is sent on demand when the youth explicitly requests it:

1. On the confirmation page 
2. The frontend calls POST /v1/youthapplications/{id}/request-verification/
3. If the application is in ADDITIONAL_INFORMATION_REQUESTED

## When is the PIN code consumed?

The code is consumed as soon as the youth verifies it on the /confirm page
— before the additional info form itself is submitted.

### Other ways a PIN becomes unusable:

* Resending: Calling request-verification again deactivates all prior 
active tokens for that application 
(backend/kesaseteli/verification_tokens/models.py:12-19).
* Expiration: Tokens expire 30 minutes after creation.
* Application cleanup: Tokens are linked via a GenericRelation on 
YouthApplication (backend/kesaseteli/applications/models.py:282), so
deleting old/rejected applications removes their tokens as well.

## When there can be more than one PIN code active?

When the user requests a new PIN code, the previous one becomes unusable.

## What does it not do in security manners?

PIN code is not sent automatically upon activation or in the handler's 
message email. It is sent on demand when the youth explicitly requests it.
