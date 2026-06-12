from django.contrib import admin

from .models import Cart, CartItem


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ["id", "user_id", "is_active", "created_at", "updated_at"]
    search_fields = ["user_id"]
    list_filter = ["is_active"]


@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ["id", "cart", "product_id", "quantity", "created_at"]
    search_fields = ["product_id", "cart__user_id"]
    list_filter = ["created_at"]
