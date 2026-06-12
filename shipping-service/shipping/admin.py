from django.contrib import admin

from .models import Shipment


@admin.register(Shipment)
class ShipmentAdmin(admin.ModelAdmin):
    list_display = [
        "id",
        "order_id",
        "user_id",
        "status",
        "provider",
        "tracking_code",
        "shipping_fee",
        "receiver_name",
        "receiver_phone",
        "created_at",
        "delivered_at",
    ]
    search_fields = [
        "=order_id",
        "=user_id",
        "tracking_code",
        "receiver_name",
        "receiver_phone",
    ]
    list_filter = ["status", "provider", "created_at"]

