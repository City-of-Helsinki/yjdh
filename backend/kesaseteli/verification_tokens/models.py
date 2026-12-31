import secrets
from datetime import timedelta

from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType
from django.db import models
from django.db.models import Q
from django.utils import timezone


class VerificationTokenManager(models.Manager):
    def deactivate_tokens(self, obj, verification_type):
        qs = self.filter_active_tokens(obj, verification_type)
        qs.update(is_active=False)

    def create_token(
        self,
        obj,
        verification_type,
        *,
        email=None,
        expiry_minutes=30,
    ):
        self.deactivate_tokens(obj, verification_type)
        return self.create(
            content_type=ContentType.objects.get_for_model(obj),
            object_id=str(obj.pk),
            verification_type=verification_type,
            email=email,
            key=f"{secrets.randbelow(1_000_000):06d}",
            expiry_date=timezone.now() + timedelta(minutes=expiry_minutes),
        )

    def active_for(self, obj, verification_type, key=None):
        queryset = self.filter_active_tokens(obj, verification_type, key)
        return queryset.filter(
            Q(expiry_date__isnull=True) | Q(expiry_date__gte=timezone.now())
        )

    def filter_active_tokens(self, obj, verification_type=None, key=None):
        """
        Filter active tokens given for a class (of an instance).
        """
        qs = self.filter(
            is_active=True,
            content_type=ContentType.objects.get_for_model(obj),
        )

        if verification_type:
            qs = qs.filter(verification_type=verification_type)

        # If the given parameter is a class and not an instance of it,
        # use the key parameter in a query
        return qs.filter(key=key) if key else qs


class VerificationToken(models.Model):
    ADDITIONAL_INFO = "additional_info"

    created_at = models.DateTimeField(auto_now_add=True)
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    object_id = models.TextField(db_index=True)
    content_object = GenericForeignKey("content_type", "object_id")
    key = models.CharField(max_length=255)
    expiry_date = models.DateTimeField(null=True, blank=True)
    verification_type = models.CharField(max_length=64)
    email = models.EmailField(null=True, blank=True)
    is_active = models.BooleanField(default=True)

    objects = VerificationTokenManager()

    def is_valid(self):
        return bool(
            self.is_active
            and self.key
            and (self.expiry_date is None or timezone.now() <= self.expiry_date)
        )

    def consume(self):
        self.is_active = False
        self.save(update_fields=["is_active"])
