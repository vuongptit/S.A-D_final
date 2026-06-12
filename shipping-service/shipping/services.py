from decimal import Decimal, InvalidOperation

from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from .models import Shipment, ShippingProvider, ShippingStatus
from .order_client import get_order


def get_access_token_from_request(request):
    header = request.META.get("HTTP_AUTHORIZATION", "")
    if not header:
        raise ValidationError("Authorization header is required")

    parts = header.split()
    if len(parts) != 2 or parts[0].lower() != "bearer":
        raise ValidationError("Invalid authorization header format")

    return parts[1]


def _decimal_or_zero(value):
    if value in (None, ""):
        return Decimal("0.00")
    try:
        fee = Decimal(str(value))
    except (InvalidOperation, TypeError):
        raise ValidationError("Invalid shipping fee")
    if fee < 0:
        raise ValidationError("shipping_fee must be greater than or equal to zero")
    return fee


def create_shipment_for_order(user, order_id, shipping_data, access_token=None, allow_internal=False):
    with transaction.atomic():
        existing = Shipment.objects.select_for_update().filter(order_id=order_id).first()
        if existing:
            return existing

        order = get_order(order_id, access_token=access_token)

        if not allow_internal:
            if not user or (not user.is_staff and int(order.get("user_id")) != int(user.id)):
                raise ValidationError("You do not have permission to create this shipment")

        if order.get("status") == "CANCELLED":
            raise ValidationError("Cannot create shipment for a cancelled order")

        required_fields = [
            "receiver_name",
            "receiver_phone",
            "house_number",
            "ward",
            "province",
        ]
        missing = [field for field in required_fields if not shipping_data.get(field)]
        if missing:
            raise ValidationError(f"Missing shipment fields: {', '.join(missing)}")

        return Shipment.objects.create(
            user_id=order.get("user_id"),
            order_id=order_id,
            status=ShippingStatus.PENDING,
            provider=shipping_data.get("provider") or ShippingProvider.INTERNAL,
            tracking_code=shipping_data.get("tracking_code") or None,
            shipping_fee=_decimal_or_zero(shipping_data.get("shipping_fee")),
            receiver_name=shipping_data["receiver_name"],
            receiver_phone=shipping_data["receiver_phone"],
            house_number=shipping_data["house_number"],
            ward=shipping_data["ward"],
            province=shipping_data["province"],
            note=shipping_data.get("note") or None,
            estimated_delivery_date=shipping_data.get("estimated_delivery_date") or None,
        )


def update_shipment_status(shipment, status):
    if status not in ShippingStatus.values:
        raise ValidationError("Invalid shipment status")

    valid_transitions = {
        ShippingStatus.PENDING: [ShippingStatus.PREPARING, ShippingStatus.CANCELLED],
        ShippingStatus.PREPARING: [ShippingStatus.SHIPPING, ShippingStatus.CANCELLED],
        ShippingStatus.SHIPPING: [ShippingStatus.DELIVERED, ShippingStatus.FAILED],
        ShippingStatus.FAILED: [ShippingStatus.SHIPPING, ShippingStatus.CANCELLED],
        ShippingStatus.DELIVERED: [],
        ShippingStatus.CANCELLED: [],
    }

    if status not in valid_transitions.get(shipment.status, []):
        raise ValidationError(f"Cannot transition from {shipment.status} to {status}")

    shipment.status = status
    update_fields = ["status", "updated_at"]

    if status == ShippingStatus.DELIVERED:
        shipment.delivered_at = timezone.now()
        update_fields.append("delivered_at")

    shipment.save(update_fields=update_fields)
    return shipment

