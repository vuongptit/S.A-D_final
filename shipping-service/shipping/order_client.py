import logging

import requests
from django.conf import settings
from rest_framework.exceptions import ValidationError

logger = logging.getLogger(__name__)


def get_order(order_id, access_token=None):
    base_url = settings.ORDER_SERVICE_BASE_URL.rstrip("/")
    if access_token:
        url = f"{base_url}/api/orders/{order_id}"
        headers = {"Authorization": f"Bearer {access_token}"}
    else:
        url = f"{base_url}/api/orders/internal/{order_id}"
        headers = {"X-Internal-Api-Key": settings.INTERNAL_API_KEY}

    try:
        response = requests.get(url, headers=headers, timeout=10)
    except requests.RequestException as exc:
        logger.exception("Cannot fetch order detail from order-service")
        raise ValidationError("Cannot fetch order detail") from exc

    if response.status_code == 404:
        raise ValidationError("Order not found")

    if response.status_code >= 400:
        logger.warning(
            "order-service returned %s for order %s: %s",
            response.status_code,
            order_id,
            response.text,
        )
        raise ValidationError("Cannot fetch order detail")

    try:
        return response.json()
    except ValueError as exc:
        raise ValidationError("Cannot fetch order detail") from exc

