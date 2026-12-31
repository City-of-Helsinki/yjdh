from datetime import timedelta

import pytest
from django.utils import timezone

from applications.models import YouthApplication
from common.tests.factories import YouthApplicationFactory
from verification_tokens.models import VerificationToken
from verification_tokens.tests.factories import YouthApplicationVerificationTokenFactory


@pytest.mark.django_db
def test_youth_application_verification_token_creation():
    verification_token = YouthApplicationVerificationTokenFactory()
    assert VerificationToken.objects.count() == 1
    assert verification_token.content_object.__class__ == YouthApplication
    assert verification_token.key is not None
    assert len(verification_token.key) == 6
    assert verification_token.key.isdigit()


@pytest.mark.django_db
def test_verification_token_is_valid():
    valid_token = YouthApplicationVerificationTokenFactory(
        expiry_date=timezone.now() + timedelta(minutes=10)
    )
    no_expiry_token = YouthApplicationVerificationTokenFactory(expiry_date=None)
    expired_token = YouthApplicationVerificationTokenFactory(
        expiry_date=timezone.now() - timedelta(minutes=10)
    )
    inactive_token = YouthApplicationVerificationTokenFactory(is_active=False)

    assert valid_token.is_valid() is True
    assert no_expiry_token.is_valid() is True
    assert expired_token.is_valid() is False
    assert inactive_token.is_valid() is False


@pytest.mark.django_db
def test_verification_token_consume():
    token = YouthApplicationVerificationTokenFactory(is_active=True)

    token.consume()
    token.refresh_from_db()

    assert token.is_active is False
    assert token.is_valid() is False


@pytest.mark.django_db
def test_verification_token_filter_active_tokens():
    inactive_token = YouthApplicationVerificationTokenFactory(is_active=False)
    active_token = YouthApplicationVerificationTokenFactory(is_active=True)
    keyed_token = YouthApplicationVerificationTokenFactory(is_active=True, key="123456")
    expired_token = YouthApplicationVerificationTokenFactory(
        is_active=True,
        expiry_date=timezone.now() - timedelta(minutes=10),
    )

    # Test active with a class
    class_tokens = list(
        VerificationToken.objects.filter_active_tokens(YouthApplication)
    )
    assert set(class_tokens) == {active_token, keyed_token}

    # Test active with an instance (scoped strictly to that instance)
    instance_tokens = list(
        VerificationToken.objects.filter_active_tokens(active_token.content_object)
    )
    assert instance_tokens == [active_token]

    # Test inactive with an instance
    assert (
        VerificationToken.objects.filter_active_tokens(
            inactive_token.content_object
        ).count()
        == 0
    )

    # Test expired with an instance (excluded by default, included when requested)
    assert (
        VerificationToken.objects.filter_active_tokens(
            expired_token.content_object
        ).count()
        == 0
    )
    assert list(
        VerificationToken.objects.filter_active_tokens(
            expired_token.content_object,
            include_expired=True,
        )
    ) == [expired_token]

    # Test active with a class and key
    assert list(
        VerificationToken.objects.filter_active_tokens(YouthApplication, key="123456")
    ) == [keyed_token]

    # Test instance with another instance's key returns empty
    assert (
        VerificationToken.objects.filter_active_tokens(
            active_token.content_object,
            key=keyed_token.key,
        ).count()
        == 0
    )

    # Test empty key does not bypass key filtering
    assert (
        VerificationToken.objects.filter_active_tokens(
            active_token.content_object,
            key="",
        ).count()
        == 0
    )


@pytest.mark.django_db
def test_verification_token_deactivation():
    # Test with instance (must not deactivate another instance's token)
    token1 = YouthApplicationVerificationTokenFactory(is_active=True)
    other_token = YouthApplicationVerificationTokenFactory(is_active=True)
    VerificationToken.objects.deactivate_token(token1.content_object)
    token1.refresh_from_db()
    other_token.refresh_from_db()
    assert token1.is_active is False
    assert other_token.is_active is True

    # Test with class and key
    token2 = YouthApplicationVerificationTokenFactory(is_active=True)
    VerificationToken.objects.deactivate_token(YouthApplication, key=token2.key)
    token2.refresh_from_db()
    assert token2.is_active is False

    # Test with verification_type (non-matching leaves active, matching deactivates)
    token3 = YouthApplicationVerificationTokenFactory(
        is_active=True,
        verification_type=VerificationToken.ADDITIONAL_INFO,
    )
    VerificationToken.objects.deactivate_token(
        token3.content_object,
        verification_type="other_type",
    )
    token3.refresh_from_db()
    assert token3.is_active is True

    VerificationToken.objects.deactivate_token(
        token3.content_object,
        verification_type=VerificationToken.ADDITIONAL_INFO,
    )
    token3.refresh_from_db()
    assert token3.is_active is False

    # Test already-expired row with is_active=True is also deactivated
    expired_active_token = YouthApplicationVerificationTokenFactory(
        is_active=True,
        expiry_date=timezone.now() - timedelta(minutes=10),
    )
    VerificationToken.objects.deactivate_token(expired_active_token.content_object)
    expired_active_token.refresh_from_db()
    assert expired_active_token.is_active is False


@pytest.mark.django_db
def test_verification_token_create_token_with_manager():
    youth_application = YouthApplicationFactory()
    email = "applicant@example.com"

    token1 = VerificationToken.objects.create_token(
        youth_application,
        VerificationToken.ADDITIONAL_INFO,
        email=email,
    )
    assert token1.key is not None
    assert len(token1.key) == 6
    assert token1.key.isdigit()
    assert token1.content_object == youth_application
    assert token1.verification_type == VerificationToken.ADDITIONAL_INFO
    assert token1.email == email
    assert token1.expiry_date is not None

    token_no_expiry = VerificationToken.objects.create_token(
        youth_application,
        VerificationToken.ADDITIONAL_INFO,
        expiry_minutes=None,
    )
    assert token_no_expiry.expiry_date is None

    token_zero_expiry = VerificationToken.objects.create_token(
        youth_application,
        VerificationToken.ADDITIONAL_INFO,
        expiry_minutes=0,
    )
    assert token_zero_expiry.expiry_date is not None

    unsaved_application = YouthApplication()
    unsaved_application.pk = None
    with pytest.raises(ValueError, match="unsaved object"):
        VerificationToken.objects.create_token(
            unsaved_application,
            VerificationToken.ADDITIONAL_INFO,
        )


@pytest.mark.django_db
def test_verification_token_deactivate_and_create_token():
    youth_application = YouthApplicationFactory()
    other_application = YouthApplicationFactory()

    other_token = VerificationToken.objects.create_token(
        other_application,
        VerificationToken.ADDITIONAL_INFO,
        email=other_application.email,
    )
    token1 = VerificationToken.objects.create_token(
        youth_application,
        VerificationToken.ADDITIONAL_INFO,
        email=youth_application.email,
    )
    assert VerificationToken.objects.get(pk=token1.pk).is_active is True

    token2 = VerificationToken.objects.deactivate_and_create_token(
        youth_application,
        VerificationToken.ADDITIONAL_INFO,
        email=youth_application.email,
    )
    assert VerificationToken.objects.get(pk=token1.pk).is_active is False
    assert VerificationToken.objects.get(pk=token2.pk).is_active is True
    assert VerificationToken.objects.get(pk=other_token.pk).is_active is True


@pytest.mark.django_db
def test_clean_invalid_tokens_defaults():
    YouthApplicationVerificationTokenFactory(is_active=True)
    YouthApplicationVerificationTokenFactory(is_active=False)
    YouthApplicationVerificationTokenFactory(
        expiry_date=timezone.now() - timedelta(minutes=10)
    )
    assert VerificationToken.objects.count() == 3

    deleted_count = VerificationToken.objects.clean_invalid_tokens()

    assert deleted_count == 2
    assert VerificationToken.objects.count() == 1


@pytest.mark.django_db
def test_clean_invalid_tokens_inactive():
    YouthApplicationVerificationTokenFactory(is_active=True)
    YouthApplicationVerificationTokenFactory(is_active=False)
    expired_token = YouthApplicationVerificationTokenFactory(
        expiry_date=timezone.now() - timedelta(minutes=10)
    )
    assert VerificationToken.objects.count() == 3

    deleted_count = VerificationToken.objects.clean_invalid_tokens(
        clean_inactive=True, clean_expired=False
    )

    assert deleted_count == 1
    assert VerificationToken.objects.count() == 2
    assert VerificationToken.objects.filter(pk=expired_token.pk).exists()


@pytest.mark.django_db
def test_clean_invalid_tokens_expired():
    YouthApplicationVerificationTokenFactory(is_active=True)
    inactive_token = YouthApplicationVerificationTokenFactory(is_active=False)
    YouthApplicationVerificationTokenFactory(
        expiry_date=timezone.now() - timedelta(minutes=10)
    )
    assert VerificationToken.objects.count() == 3

    deleted_count = VerificationToken.objects.clean_invalid_tokens(
        clean_inactive=False, clean_expired=True
    )

    assert deleted_count == 1
    assert VerificationToken.objects.count() == 2
    assert VerificationToken.objects.filter(pk=inactive_token.pk).exists()

    assert (
        VerificationToken.objects.clean_invalid_tokens(
            clean_inactive=False, clean_expired=False
        )
        == 0
    )
    assert VerificationToken.objects.count() == 2
