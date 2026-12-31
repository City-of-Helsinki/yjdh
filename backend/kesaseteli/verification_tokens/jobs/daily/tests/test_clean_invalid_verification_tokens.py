from datetime import timedelta

import pytest
from django.utils import timezone

from verification_tokens.jobs.daily import clean_invalid_verification_tokens
from verification_tokens.models import VerificationToken
from verification_tokens.tests.factories import YouthApplicationVerificationTokenFactory


@pytest.mark.django_db
def test_clean_invalid_verification_tokens_job():
    valid_token = YouthApplicationVerificationTokenFactory(is_active=True)
    inactive_token = YouthApplicationVerificationTokenFactory(is_active=False)
    expired_token = YouthApplicationVerificationTokenFactory(
        expiry_date=timezone.now() - timedelta(minutes=10)
    )

    clean_invalid_verification_tokens.Job().execute()

    assert VerificationToken.objects.filter(pk=valid_token.pk).exists()
    assert not VerificationToken.objects.filter(pk=inactive_token.pk).exists()
    assert not VerificationToken.objects.filter(pk=expired_token.pk).exists()
