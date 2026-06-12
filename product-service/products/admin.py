from django.contrib import admin

from .models import Book, Category, Electronics, Fashion, Product, ProductImage


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ["name", "is_active", "created_at"]
    search_fields = ["name"]
    list_filter = ["is_active"]


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ["name", "product_type", "price", "stock", "is_active"]
    search_fields = ["name"]
    list_filter = ["product_type", "is_active"]


@admin.register(ProductImage)
class ProductImageAdmin(admin.ModelAdmin):
    list_display = ["product", "image_url", "is_primary", "sort_order", "created_at"]
    list_filter = ["is_primary"]
    search_fields = ["product__name", "alt_text"]


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ["product", "author", "publisher", "isbn"]
    search_fields = ["product__name", "author", "isbn"]


@admin.register(Electronics)
class ElectronicsAdmin(admin.ModelAdmin):
    list_display = ["product", "brand", "warranty"]
    search_fields = ["product__name", "brand"]


@admin.register(Fashion)
class FashionAdmin(admin.ModelAdmin):
    list_display = ["product", "size", "color"]
    search_fields = ["product__name", "color", "size"]
