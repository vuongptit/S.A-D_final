from decimal import Decimal

from django.db import models


class ShippingStatus(models.TextChoices):
    PENDING = "PENDING", "Pending"
    PREPARING = "PREPARING", "Preparing"
    SHIPPING = "SHIPPING", "Shipping"
    DELIVERED = "DELIVERED", "Delivered"
    FAILED = "FAILED", "Failed"
    CANCELLED = "CANCELLED", "Cancelled"


class ShippingProvider(models.TextChoices):
    INTERNAL = "INTERNAL", "Internal"
    GHN = "GHN", "GHN"
    GHTK = "GHTK", "GHTK"
    VIETTEL_POST = "VIETTEL_POST", "Viettel Post"
    OTHER = "OTHER", "Other"


class Shipment(models.Model):
    user_id = models.IntegerField()
    order_id = models.IntegerField(unique=True)
    status = models.CharField(
        max_length=20,
        choices=ShippingStatus.choices,
        default=ShippingStatus.PENDING,
    )
    provider = models.CharField(
        max_length=20,
        choices=ShippingProvider.choices,
        default=ShippingProvider.INTERNAL,
    )
    tracking_code = models.CharField(max_length=100, blank=True, null=True)
    shipping_fee = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=Decimal("0.00"),
    )
    receiver_name = models.CharField(max_length=255)
    receiver_phone = models.CharField(max_length=20)
    house_number = models.CharField(max_length=255)
    ward = models.CharField(max_length=100)
    province = models.CharField(max_length=100)
    note = models.TextField(blank=True, null=True)
    estimated_delivery_date = models.DateField(blank=True, null=True)
    delivered_at = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["user_id"]),
            models.Index(fields=["order_id"]),
            models.Index(fields=["status"]),
            models.Index(fields=["created_at"]),
        ]

    def __str__(self):
        return f"Shipment {self.id} - Order {self.order_id} - {self.status}"

