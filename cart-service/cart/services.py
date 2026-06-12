from decimal import Decimal

from django.db import transaction
from rest_framework.exceptions import ValidationError

from .models import Cart, CartItem
from .product_client import get_product_detail


def get_or_create_cart(user_id):
    cart, _created = Cart.objects.get_or_create(user_id=user_id)
    return cart


def get_access_token_from_request(request):
    auth_header = request.headers.get("Authorization", "")
    if not auth_header:
        return None
    parts = auth_header.split()
    if len(parts) == 2 and parts[0].lower() == "bearer":
        return parts[1]
    return None


def build_cart_response(cart, access_token=None):
    items = []
    total = Decimal("0")
    total_items = 0

    for item in cart.items.all().order_by("created_at"):
        try:
            product = get_product_detail(item.product_id, access_token=access_token)
            price = Decimal(str(product.get("price", "0")))
            is_active = bool(product.get("is_active", False))
            product_name = product.get("name")
            primary_image = product.get("primary_image") or {}
            product_image = primary_image.get("image_url")
            stock = int(product.get("stock") or 0)

            subtotal = price * item.quantity
            if is_active:
                total += subtotal
                total_items += item.quantity

            items.append(
                {
                    "id": item.id,
                    "product_id": item.product_id,
                    "product_name": product_name,
                    "product_image": product_image,
                    "price": f"{price:.2f}",
                    "stock": stock,
                    "is_active": is_active,
                    "quantity": item.quantity,
                    "subtotal": f"{subtotal:.2f}",
                    "product_unavailable": False,
                }
            )
        except ValidationError:
            items.append(
                {
                    "id": item.id,
                    "product_id": item.product_id,
                    "product_name": None,
                    "product_image": None,
                    "price": None,
                    "stock": None,
                    "is_active": False,
                    "quantity": item.quantity,
                    "subtotal": None,
                    "product_unavailable": True,
                }
            )

    return {
        "id": cart.id,
        "user_id": cart.user_id,
        "total": f"{total:.2f}",
        "total_items": total_items,
        "items": items,
    }


def add_to_cart(cart, product_id, quantity=1, access_token=None):
    if quantity <= 0:
        raise ValidationError("Quantity must be greater than 0")

    product = get_product_detail(product_id, access_token=access_token)
    if not product.get("is_active", False):
        raise ValidationError("Product is inactive")

    stock = int(product.get("stock") or 0)
    if quantity > stock:
        raise ValidationError("Not enough stock")

    item, created = CartItem.objects.get_or_create(cart=cart, product_id=product_id)
    if created:
        item.quantity = quantity
    else:
        new_quantity = item.quantity + quantity
        if new_quantity > stock:
            raise ValidationError("Not enough stock")
        item.quantity = new_quantity
    item.save()
    return cart


def increase_quantity(cart, item_id, access_token=None):
    item = CartItem.objects.filter(cart=cart, id=item_id).first()
    if item is None:
        raise ValidationError("Cart item not found")

    product = get_product_detail(item.product_id, access_token=access_token)
    stock = int(product.get("stock") or 0)
    if item.quantity + 1 > stock:
        raise ValidationError("Not enough stock")

    item.quantity += 1
    item.save(update_fields=["quantity", "updated_at"])
    return cart


def decrease_quantity(cart, item_id):
    item = CartItem.objects.filter(cart=cart, id=item_id).first()
    if item is None:
        raise ValidationError("Cart item not found")

    if item.quantity > 1:
        item.quantity -= 1
        item.save(update_fields=["quantity", "updated_at"])
    else:
        item.delete()
    return cart


def remove_from_cart(cart, item_id):
    item = CartItem.objects.filter(cart=cart, id=item_id).first()
    if item is None:
        raise ValidationError("Cart item not found")
    item.delete()
    return cart


def clear_cart(cart):
    CartItem.objects.filter(cart=cart).delete()
    return cart
