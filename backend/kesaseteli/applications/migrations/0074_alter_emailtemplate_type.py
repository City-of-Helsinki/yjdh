from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("applications", "0073_employerapplication_cost_center_and_more"),
    ]

    operations = [
        migrations.AlterField(
            model_name="emailtemplate",
            name="type",
            field=models.CharField(
                choices=[
                    ("activation", "Activation"),
                    ("additional_info_request", "Additional information request"),
                    (
                        "additional_info_verification",
                        "Additional information verification",
                    ),
                    ("processing", "Processing"),
                    ("youth_summer_voucher", "Youth summer voucher"),
                    ("youth_external_message", "Youth external message"),
                    ("employer_external_message", "Employer external message"),
                ],
                max_length=64,
                verbose_name="template type",
            ),
        ),
    ]
