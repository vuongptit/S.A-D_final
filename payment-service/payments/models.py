from django.db import models


class PaymentProvider(models.TextChoices):
    VNPAY = "VNPAY", "VNPay"


class PaymentStatus(models.TextChoices):
    PENDING = "PENDING", "Pending"
    SUCCESS = "SUCCESS", "Success"
    FAILED = "FAILED", "Failed"
    CANCELLED = "CANCELLED", "Cancelled"


class PaymentTransaction(models.Model):
    user_id = models.IntegerField()
    order_id = models.IntegerField()
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    provider = models.CharField(
        max_length=20,
        choices=PaymentProvider.choices,
        default=PaymentProvider.VNPAY,
    )
    status = models.CharField(
        max_length=20,
        choices=PaymentStatus.choices,
        default=PaymentStatus.PENDING,
    )
    vnp_txn_ref = models.CharField(max_length=100, unique=True)
    vnp_transaction_no = models.CharField(max_length=100, blank=True, null=True)
    vnp_response_code = models.CharField(max_length=10, blank=True, null=True)
    vnp_transaction_status = models.CharField(max_length=10, blank=True, null=True)
    payment_url = models.TextField(blank=True, null=True)
    raw_request = models.JSONField(default=dict, blank=True)
    raw_return = models.JSONField(default=dict, blank=True)
    raw_ipn = models.JSONField(default=dict, blank=True)
    paid_at = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["user_id"]),
            models.Index(fields=["order_id"]),
            models.Index(fields=["status"]),
            models.Index(fields=["vnp_txn_ref"]),
            models.Index(fields=["created_at"]),
        ]

    def __str__(self):
        return f"Payment {self.id} - Order {self.order_id} - {self.status}"

