import datetime

from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("loans", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="loan",
            name="customer",
            field=models.CharField(
                default="",
                help_text="The customer who took the loan",
                max_length=255,
                verbose_name="Customer",
            ),
            preserve_default=False,
        ),
        migrations.AlterField(
            model_name="loan",
            name="request_date",
            field=models.DateField(
                db_index=True,
                default=datetime.date.today,
                help_text="The date the loan was requested",
                verbose_name="Request Date",
            ),
        ),
    ]
