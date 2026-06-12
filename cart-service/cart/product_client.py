import requests
from django.conf import settings
from rest_framework.exceptions import ValidationError


def get_product_detail(product_id, access_token=None):
    url = f"{settings.PRODUCT_SERVICE_BASE_URL}/api/products/{product_id}"
    headers = {}
    if access_token:
        headers["Authorization"] = f"Bearer {access_token}"

    try:
        response = requests.get(url, headers=headers, timeout=5)
    except requests.RequestException as exc:
        print(f"RequestException when fetching product: {exc}")
        raise ValidationError(f"Cannot fetch product detail: {exc}") from exc

    if response.status_code == 404:
        raise ValidationError("Product not found")
    if response.status_code >= 400:
        print(f"Failed to fetch product: {response.status_code} - {response.text}")
        raise ValidationError(f"Cannot fetch product detail. Status: {response.status_code}")

    return response.json()
