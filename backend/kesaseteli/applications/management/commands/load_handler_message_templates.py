from datetime import date
import os, sys
import json
from django.conf import settings
from django.core.management.base import BaseCommand

from handler_notes.models import Template

class Command(BaseCommand):
    help = "Load handler message templates."

    def handle(self, *args, **options):
        employer_json = os.path.join(
            "handler_notes", "templates", "templates.json"
        )
        with open(employer_json, "r", encoding="utf-8") as file:
            data = json.load(file)

        for template in data:
            obj, created = Template.objects.update_or_create(
                heading=template["heading"],
                language=template["language"],
                target_group=template["target_group"],
                tag=template["tag"],
                defaults={"text": template["text"]},
            )

        self.stdout.write(
            self.style.SUCCESS(
                "Successfully created/updated handler message templates."
            )
        )
