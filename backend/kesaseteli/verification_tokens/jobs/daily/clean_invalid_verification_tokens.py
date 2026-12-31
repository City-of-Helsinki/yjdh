import logging

from django_extensions.management.jobs import DailyJob

from verification_tokens.models import VerificationToken

LOGGER = logging.getLogger(__name__)


class Job(DailyJob):
    help = "Clean inactive and expired verification tokens"

    def execute(self):
        LOGGER.info("Cleaning invalid verification tokens...")
        deleted_count = VerificationToken.objects.clean_invalid_tokens()
        LOGGER.info(f"Cleaned {deleted_count} invalid verification tokens.")
