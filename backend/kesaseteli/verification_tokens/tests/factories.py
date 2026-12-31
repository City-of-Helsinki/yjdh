from datetime import timedelta

import factory
from django.conf import settings
from django.contrib.contenttypes.models import ContentType
from django.utils import timezone
from factory.django import DjangoModelFactory

from common.tests.factories import YouthApplicationFactory
from verification_tokens.models import VerificationToken


class YouthApplicationVerificationTokenFactory(DjangoModelFactory):
    content_object = factory.SubFactory(YouthApplicationFactory)
    object_id = factory.LazyAttribute(lambda o: str(o.content_object.pk))
    content_type = factory.LazyAttribute(
        lambda o: ContentType.objects.get_for_model(o.content_object)
    )
    key = factory.LazyFunction(VerificationToken.generate_key)
    verification_type = VerificationToken.ADDITIONAL_INFO
    email = factory.LazyAttribute(lambda o: o.content_object.email)
    expiry_date = factory.LazyFunction(
        lambda: (
            timezone.now()
            + timedelta(minutes=settings.VERIFICATION_TOKEN_VALID_MINUTES)
        )
    )
    is_active = True

    class Meta:
        model = VerificationToken
        exclude = ["content_object"]
