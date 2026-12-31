import secrets
from datetime import timedelta

from django.conf import settings
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType
from django.db import models, transaction
from django.db.models import Q
from django.utils import timezone


class VerificationTokenManager(models.Manager):
    def deactivate_token(self, obj_or_class, key=None, verification_type=None):
        """
        Deactivate active tokens matching the given model instance or class.

        Includes already-expired rows that still have ``is_active=True`` so stale
        tokens are also marked inactive.

        :param obj_or_class: Target model instance or model class.
        :param key: Optional verification key to narrow the match (recommended when
            passing a model class).
        :param verification_type: Optional verification type filter.
        """
        qs = self.filter_active_tokens(
            obj_or_class,
            key=key,
            verification_type=verification_type,
            include_expired=True,
        )
        qs.update(is_active=False)

    def deactivate_and_create_token(
        self,
        obj,
        verification_type,
        email=None,
        expiry_minutes=settings.VERIFICATION_TOKEN_VALID_MINUTES,
    ):
        """
        Atomically deactivate existing tokens of the same type for ``obj`` and
        create a new verification token.

        :param obj: Saved target model instance.
        :param verification_type: Purpose identifier for the token.
        :param email: Optional recipient email address stored with the token.
        :param expiry_minutes: Lifetime in minutes, or ``None`` for no expiry.
        :return: The newly created :class:`VerificationToken` instance.
        """
        with transaction.atomic():
            self.deactivate_token(obj, verification_type=verification_type)
            return self.create_token(
                obj,
                verification_type,
                email=email,
                expiry_minutes=expiry_minutes,
            )

    def create_token(
        self,
        obj,
        verification_type,
        email=None,
        expiry_minutes=settings.VERIFICATION_TOKEN_VALID_MINUTES,
    ):
        """
        Create a new verification token for a saved model instance.

        :param obj: Saved target model instance (must have a non-``None`` primary key).
        :param verification_type: Purpose identifier for the token.
        :param email: Optional recipient email address stored with the token.
        :param expiry_minutes: Lifetime in minutes, or ``None`` for no expiry.
        :raises ValueError: If ``obj`` has not been saved (``obj.pk is None``).
        :return: The newly created :class:`VerificationToken` instance.
        """
        if obj.pk is None:
            raise ValueError(
                "Cannot create a verification token for an unsaved object."
            )

        key = self.model.generate_key()

        if expiry_minutes is not None:
            expiry_date = timezone.now() + timedelta(minutes=expiry_minutes)
        else:
            expiry_date = None

        return self.create(
            content_type=ContentType.objects.get_for_model(obj.__class__),
            object_id=str(obj.pk),
            verification_type=verification_type,
            email=email,
            key=key,
            expiry_date=expiry_date,
        )

    def filter_active_tokens(
        self,
        obj_or_class,
        key=None,
        verification_type=None,
        *,
        include_expired=False,
    ):
        """
        Filter active tokens for a model instance or model class.

        By default excludes expired tokens so callers only receive currently valid
        tokens. Pass ``include_expired=True`` when expired rows with
        ``is_active=True`` should also be matched (e.g. during deactivation).

        :param obj_or_class: Target model instance (scoped to ``object_id``) or
            model class (scoped to ``content_type``).
        :param key: Optional verification key to match.
        :param verification_type: Optional verification type filter.
        :param include_expired: Whether to include expired tokens that still have
            ``is_active=True``. Defaults to ``False``.
        :return: QuerySet of matching :class:`VerificationToken` rows.
        """
        qs = self.filter(
            is_active=True,
            content_type=ContentType.objects.get_for_model(obj_or_class),
        )

        if verification_type:
            qs = qs.filter(verification_type=verification_type)

        # If the given parameter is a model instance, use it in query
        if isinstance(obj_or_class, models.Model):
            qs = qs.filter(object_id=str(obj_or_class.pk))

        # If the given parameter is a class and not an instance of it,
        # use the key parameter in a query
        if key is not None:
            qs = qs.filter(key=key)

        if not include_expired:
            qs = qs.filter(
                Q(expiry_date__isnull=True) | Q(expiry_date__gte=timezone.now())
            )

        return qs

    def clean_invalid_tokens(self, clean_inactive=True, clean_expired=True):
        """
        Delete inactive and/or expired verification tokens from the database.

        Uses strict ``expiry_date < now`` to match :meth:`filter_active_tokens`
        (``expiry_date >= now``) and :meth:`VerificationToken.is_valid`.

        :param clean_inactive: Delete rows where ``is_active=False``.
        :param clean_expired: Delete rows where ``expiry_date < now``.
        :return: Number of deleted token rows.
        """
        now = timezone.now()
        if clean_inactive and clean_expired:
            deleted_count, _ = self.filter(
                Q(is_active=False) | Q(expiry_date__lt=now)
            ).delete()
            return deleted_count
        if clean_inactive:
            deleted_count, _ = self.filter(is_active=False).delete()
            return deleted_count
        if clean_expired:
            deleted_count, _ = self.filter(expiry_date__lt=now).delete()
            return deleted_count
        return 0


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

    @classmethod
    def generate_key(cls):
        """Generate a cryptographically random 6-digit numeric PIN."""
        return f"{secrets.randbelow(1_000_000):06d}"

    def is_valid(self):
        """Return whether the token is active, has a key, and has not expired."""
        return bool(
            self.is_active
            and self.key
            and (self.expiry_date is None or timezone.now() <= self.expiry_date)
        )

    def consume(self):
        """Mark the token as inactive so it cannot be reused."""
        self.is_active = False
        self.save(update_fields=["is_active"])
