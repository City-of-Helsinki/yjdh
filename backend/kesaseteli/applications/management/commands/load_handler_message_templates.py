from django.core.management.base import BaseCommand

from handler_notes.services import HandlerMessageTemplateService


class Command(BaseCommand):
    help = (
        "Ensure that all default handler message templates exist by creating "
        "any missing ones from templates.json without overwriting existing rows."
    )

    def handle(self, *args, **options):
        self.stdout.write("Checking handler message templates...")
        count = HandlerMessageTemplateService.ensure_templates_exist()
        if count > 0:
            self.stdout.write(
                self.style.SUCCESS(f"Successfully created {count} missing templates.")
            )
        else:
            self.stdout.write("All templates already exist.")
