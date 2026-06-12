import requests
import logging
from django.conf import settings
from rest_framework.exceptions import ValidationError

logger = logging.getLogger(__name__)


def get_cart(access_token):
    url = f"{settings.CART_SERVICE_BASE_URL}/api/cart"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.Timeout:
        raise ValidationError("Cart service timeout. Please try again.")
    except requests.exceptions.ConnectionError:
        raise ValidationError("Cannot connect to cart service. Please try again later.")
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 401:
            raise ValidationError("Authentication failed with cart service.")
        elif e.response.status_code == 404:
            raise ValidationError("Cart not found.")
        else:
            raise ValidationError(f"Cart service error: {e.response.status_code}")
    except Exception as e:
        raise ValidationError(f"Unexpected error fetching cart: {str(e)}")


def clear_cart(access_token):
    url = f"{settings.CART_SERVICE_BASE_URL}/api/cart/items"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
    }
    
    try:
        response = requests.delete(url, headers=headers, timeout=10)
        response.raise_for_status()
        return True
    except requests.exceptions.Timeout:
        logger.warning("Cart service timeout while clearing cart")
        return False
    except requests.exceptions.ConnectionError:
        logger.warning("Cannot connect to cart service while clearing cart")
        return False
    except requests.exceptions.HTTPError as e:
        logger.warning(f"Cart service error while clearing cart: {e.response.status_code}")
        return False
    except Exception as e:
        logger.warning(f"Unexpected error clearing cart: {str(e)}")
        return False
