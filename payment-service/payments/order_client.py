import logging

import requests
from django.conf import settings
from rest_framework.exceptions import ValidationError

logger = logging.getLogger(__name__)


def get_order(order_id, access_token):
    base_url = settings.ORDER_SERVICE_BASE_URL.rstrip("/")
    url = f"{base_url}/api/orders/{order_id}"

    try:
        response = requests.get(
            url,
            headers={"Authorization": f"Bearer {access_token}"},
            timeout=10,
        )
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


def confirm_order_payment(order_id):
    base_url = settings.ORDER_SERVICE_BASE_URL.rstrip("/")
    url = f"{base_url}/api/orders/{order_id}/payment-confirm"

    try:
        response = requests.post(
            url,
            headers={"X-Service-Secret": settings.PAYMENT_SERVICE_SECRET},
            timeout=10,
        )
    except requests.RequestException as exc:
        logger.exception("Cannot confirm payment with order-service")
        raise ValidationError("Cannot confirm order payment") from exc

    if response.status_code == 404:
        raise ValidationError("Order not found")

    if response.status_code >= 400:
        logger.warning(
            "order-service payment confirm returned %s for order %s: %s",
            response.status_code,
            order_id,
            response.text,
        )
        raise ValidationError("Cannot confirm order payment")

    try:
        return response.json()
    except ValueError as exc:
        raise ValidationError("Cannot confirm order payment") from exc
