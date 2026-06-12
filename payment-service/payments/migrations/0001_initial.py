# Generated manually for payment-service.

from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="PaymentTransaction",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("user_id", models.IntegerField()),
                ("order_id", models.IntegerField()),
                ("amount", models.DecimalField(decimal_places=2, max_digits=12)),
                ("provider", models.CharField(choices=[("VNPAY", "VNPay")], default="VNPAY", max_length=20)),
                ("status", models.CharField(choices=[("PENDING", "Pending"), ("SUCCESS", "Success"), ("FAILED", "Failed"), ("CANCELLED", "Cancelled")], default="PENDING", max_length=20)),
                ("vnp_txn_ref", models.CharField(max_length=100, unique=True)),
                ("vnp_transaction_no", models.CharField(blank=True, max_length=100, null=True)),
                ("vnp_response_code", models.CharField(blank=True, max_length=10, null=True)),
                ("vnp_transaction_status", models.CharField(blank=True, max_length=10, null=True)),
                ("payment_url", models.TextField(blank=True, null=True)),
                ("raw_request", models.JSONField(blank=True, default=dict)),
                ("raw_return", models.JSONField(blank=True, default=dict)),
                ("raw_ipn", models.JSONField(blank=True, default=dict)),
                ("paid_at", models.DateTimeField(blank=True, null=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
            options={
                "ordering": ["-created_at"],
            },
        ),
        migrations.AddIndex(
            model_name="paymenttransaction",
            index=models.Index(fields=["user_id"], name="payments_pa_user_id_3e3078_idx"),
        ),
        migrations.AddIndex(
            model_name="paymenttransaction",
            index=models.Index(fields=["order_id"], name="payments_pa_order_i_d65105_idx"),
        ),
        migrations.AddIndex(
            model_name="paymenttransaction",
            index=models.Index(fields=["status"], name="payments_pa_status_b6726a_idx"),
        ),
        migrations.AddIndex(
            model_name="paymenttransaction",
            index=models.Index(fields=["vnp_txn_ref"], name="payments_pa_vnp_txn_05b640_idx"),
        ),
        migrations.AddIndex(
            model_name="paymenttransaction",
            index=models.Index(fields=["created_at"], name="payments_pa_created_a246c6_idx"),
        ),
    ]
