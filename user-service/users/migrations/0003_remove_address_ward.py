from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ("users", "0002_address_district"),
    ]

    operations = [
        migrations.RemoveField(
            model_name="address",
            name="ward",
        ),
    ]
