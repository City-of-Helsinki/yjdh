"""
Import handler templates from a JSON file handler_notes/templates/templates.json
Each template is a dictionary with keys 'heading', 'language',
'target_group', and 'text'.

Heading is the short name of the template that is shown on the UI dropdown.
Language is one of 'fi', 'sv', or 'en'.
Target_group is one of 'employer' and 'youth'.
Text contains template text, at most 4096 characters.

[
  {
    "heading": "Lisätietoja tarvitaan",
    "language": "fi",
    "target_group": "employer",
    "text": "Hei, tarvitsemme lisätietoja ..."
  },
  ...
]
"""

import json
import os
import sys

import django


# Add the parent directory of 'scripts' to the Python path so Django imports work
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR = os.path.dirname(SCRIPT_DIR)
sys.path.append(BACKEND_DIR)

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "kesaseteli.settings")
django.setup()

from handler_notes.models import Template

employer_json = os.path.join(
    BACKEND_DIR, "handler_notes", "templates", "templates.json"
)
with open(employer_json, "r", encoding="utf-8") as file:
    data = json.load(file)

for template in data:
    obj, created = Template.objects.update_or_create(
        heading=template["heading"],
        language=template["language"],
        target_group=template["target_group"],
        defaults={"text": template["text"]},
    )
