# Generated manually for shipping-service.

import decimal
from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="Shipment",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("user_id", models.IntegerField()),
                ("order_id", models.IntegerField(unique=True)),
                ("status", models.CharField(choices=[("PENDING", "Pending"), ("PREPARING", "Preparing"), ("SHIPPING", "Shipping"), ("DELIVERED", "Delivered"), ("FAILED", "Failed"), ("CANCELLED", "Cancelled")], default="PENDING", max_length=20)),
                ("provider", models.CharField(choices=[("INTERNAL", "Internal"), ("GHN", "GHN"), ("GHTK", "GHTK"), ("VIETTEL_POST", "Viettel Post"), ("OTHER", "Other")], default="INTERNAL", max_length=20)),
                ("tracking_code", models.CharField(blank=True, max_length=100, null=True)),
                ("shipping_fee", models.DecimalField(decimal_places=2, default=decimal.Decimal("0.00"), max_digits=12)),
                ("receiver_name", models.CharField(max_length=255)),
                ("receiver_phone", models.CharField(max_length=20)),
                ("house_number", models.CharField(max_length=255)),
                ("ward", models.CharField(max_length=100)),
                ("province", models.CharField(max_length=100)),
                ("note", models.TextField(blank=True, null=True)),
                ("estimated_delivery_date", models.DateField(blank=True, null=True)),
                ("delivered_at", models.DateTimeField(blank=True, null=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
            options={"ordering": ["-created_at"]},
        ),
        migrations.AddIndex(
            model_name="shipment",
            index=models.Index(fields=["user_id"], name="shipping_sh_user_id_1a0e61_idx"),
        ),
        migrations.AddIndex(
            model_name="shipment",
            index=models.Index(fields=["order_id"], name="shipping_sh_order_i_cb7c84_idx"),
        ),
        migrations.AddIndex(
            model_name="shipment",
            index=models.Index(fields=["status"], name="shipping_sh_status_0644c6_idx"),
        ),
        migrations.AddIndex(
            model_name="shipment",
            index=models.Index(fields=["created_at"], name="shipping_sh_created_93a1f0_idx"),
        ),
    ]
