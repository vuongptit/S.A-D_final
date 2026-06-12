import json
import logging

import requests
from django.conf import settings

logger = logging.getLogger(__name__)


def extract_checkout_metadata(order):
    if not order.note:
        return {}

    try:
        data = json.loads(order.note)
    except (TypeError, ValueError):
        return {}

    return data if isinstance(data, dict) else {}


def get_payment_method(order):
    metadata = extract_checkout_metadata(order)
    return metadata.get("payment_method")


def build_shipping_payload(order):
    metadata = extract_checkout_metadata(order)
    address = metadata.get("address") or {}

    if not address:
        return None

    receiver_name = address.get("receiver_name")
    receiver_phone = address.get("phone") or address.get("receiver_phone")
    house_number = address.get("house_number")
    ward = address.get("ward") or address.get("district")
    province = address.get("province")

    if not all([receiver_name, receiver_phone, house_number, ward, province]):
        return None

    return {
        "order_id": order.id,
        "receiver_name": receiver_name,
        "receiver_phone": receiver_phone,
        "house_number": house_number,
        "ward": ward,
        "province": province,
        "note": metadata.get("customer_note") or "",
    }


def create_shipment_for_order(order):
    payload = build_shipping_payload(order)
    if not payload:
        logger.warning("Order %s does not have enough shipping address data", order.id)
        return None

    base_url = settings.SHIPPING_SERVICE_BASE_URL.rstrip("/")
    url = f"{base_url}/api/shipping/internal/shipments"

    try:
        response = requests.post(
            url,
            json=payload,
            headers={"X-Internal-Api-Key": settings.INTERNAL_API_KEY},
            timeout=10,
        )
    except requests.RequestException:
        logger.exception("Cannot create shipment for order %s", order.id)
        return None

    if response.status_code >= 400:
        logger.warning(
            "shipping-service returned %s for order %s: %s",
            response.status_code,
            order.id,
            response.text,
        )
        return None

    try:
        return response.json()
    except ValueError:
        return None
