import secrets
from datetime import timedelta

from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType
from django.db import models
from django.db.models import Q
from django.utils import timezone


class VerificationTokenManager(models.Manager):
    def deactivate_tokens(self, obj, verification_type):
        content_type = ContentType.objects.get_for_model(obj)
        self.filter(
            content_type=content_type,
            object_id=str(obj.pk),
            verification_type=verification_type,
            is_active=True,
        ).update(is_active=False)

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
        queryset = self.filter(
            content_type=ContentType.objects.get_for_model(obj),
            object_id=str(obj.pk),
            verification_type=verification_type,
            is_active=True,
        )
        if key is not None:
            queryset = queryset.filter(key=key)
        return queryset.select_for_update().filter(
            Q(expiry_date__isnull=True) | Q(expiry_date__gte=timezone.now())
        )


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
