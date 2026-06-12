from django.contrib import admin
from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ["product_id", "product_name", "product_image", "price", "quantity", "subtotal", "created_at"]
    
    def has_add_permission(self, request, obj=None):
        return False
    
    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ["id", "user_id", "status", "total_amount", "total_items", "created_at"]
    list_filter = ["status", "created_at"]
    search_fields = ["id", "user_id", "note"]
    readonly_fields = ["total_amount", "total_items", "created_at", "updated_at"]
    inlines = [OrderItemInline]
    
    fieldsets = (
        ("Order Info", {
            "fields": ("user_id", "status", "note")
        }),
        ("Totals", {
            "fields": ("total_amount", "total_items")
        }),
        ("Timestamps", {
            "fields": ("created_at", "updated_at")
        }),
    )


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ["id", "order", "product_id", "product_name", "quantity", "price", "subtotal"]
    list_filter = ["created_at"]
    search_fields = ["product_id", "product_name", "order__id"]
    readonly_fields = ["subtotal", "created_at"]
