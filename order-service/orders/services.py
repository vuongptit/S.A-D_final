import logging
from decimal import Decimal
from django.db import transaction
from django.conf import settings
from rest_framework.exceptions import ValidationError
from .models import Order, OrderItem, OrderStatus
from .cart_client import get_cart, clear_cart
from .shipping_client import create_shipment_for_order, get_payment_method

logger = logging.getLogger(__name__)


def get_access_token_from_request(request):
    header = request.META.get("HTTP_AUTHORIZATION", "")
    if not header:
        raise ValidationError("Authorization header is required")
    
    parts = header.split()
    if len(parts) != 2 or parts[0].lower() != "bearer":
        raise ValidationError("Invalid authorization header format")
    
    return parts[1]


def checkout(user_id, checkout_data, access_token):
    with transaction.atomic():
        cart_response = get_cart(access_token)
        
        items = cart_response.get("items", [])
        if not items:
            raise ValidationError("Cart is empty")
        
        note = checkout_data.get("note", "")
        
        order = Order.objects.create(
            user_id=user_id,
            status=OrderStatus.PENDING,
            note=note,
        )
        
        for item in items:
            product_id = item.get("product_id")
            product_name = item.get("product_name", "")
            product_image = item.get("product_image")
            price = item.get("price")
            quantity = item.get("quantity", 0)
            
            if not product_id:
                raise ValidationError("Product ID is missing in cart item")
            
            if price is None:
                raise ValidationError(f"Price is missing for product {product_id}")
            
            try:
                price = Decimal(str(price))
                quantity = int(quantity)
            except (ValueError, TypeError):
                raise ValidationError(f"Invalid price or quantity for product {product_id}")
            
            product_unavailable = item.get("product_unavailable", False)
            is_active = item.get("is_active", True)
            stock = item.get("stock", 0)
            
            if product_unavailable:
                raise ValidationError(f"Product {product_name} is unavailable")
            
            if not is_active:
                raise ValidationError(f"Product {product_name} is not available for purchase")
            
            if quantity > stock:
                raise ValidationError(
                    f"Not enough stock for {product_name}. Available: {stock}, Requested: {quantity}"
                )
            
            OrderItem.objects.create(
                order=order,
                product_id=product_id,
                product_name=product_name,
                product_image=product_image,
                price=price,
                quantity=quantity,
            )
        
        order.recalculate()

        if get_payment_method(order) == "COD":
            order.status = OrderStatus.CONFIRMED
            order.save(update_fields=["status", "updated_at"])
            transaction.on_commit(lambda order_id=order.id: create_shipment_for_order(Order.objects.get(id=order_id)))
        
        clear_success = clear_cart(access_token)
        if not clear_success:
            logger.warning(f"Failed to clear cart for user {user_id} after order {order.id}")
        
        return order
