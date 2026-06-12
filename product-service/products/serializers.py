from django.db import transaction
from rest_framework import serializers

from .models import Book, Category, Electronics, Fashion, Product, ProductImage, ProductType


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name", "is_active", "created_at", "updated_at"]


class CategoryBriefSerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name"]


class ProductImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductImage
        fields = ["id", "image_url", "alt_text", "is_primary", "sort_order", "created_at"]
        read_only_fields = ["id", "created_at"]


class BookSerializer(serializers.ModelSerializer):
    class Meta:
        model = Book
        fields = ["author", "publisher", "isbn"]


class ElectronicsSerializer(serializers.ModelSerializer):
    class Meta:
        model = Electronics
        fields = ["brand", "warranty"]


class FashionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Fashion
        fields = ["size", "color"]


def _normalize_primary_images(images):
    if not images:
        return images
    primary_indices = [index for index, item in enumerate(images) if item.get("is_primary")]
    if len(primary_indices) > 1:
        raise serializers.ValidationError("Only one image can be primary.")
    if len(primary_indices) == 0:
        images[0]["is_primary"] = True
    return images


def _get_primary_image(images):
    return next((image for image in images if image.is_primary), None)


class ProductListSerializer(serializers.ModelSerializer):
    category = CategoryBriefSerializer()
    primary_image = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = [
            "id",
            "name",
            "price",
            "stock",
            "product_type",
            "category",
            "primary_image",
            "is_active",
        ]

    def get_primary_image(self, obj):
        image = _get_primary_image(obj.images.all())
        if image is None:
            return None
        return {"id": image.id, "image_url": image.image_url, "alt_text": image.alt_text}


class ProductDetailSerializer(serializers.ModelSerializer):
    category = CategoryBriefSerializer()
    images = ProductImageSerializer(many=True)
    primary_image = serializers.SerializerMethodField()
    detail = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = [
            "id",
            "name",
            "price",
            "stock",
            "product_type",
            "description",
            "category",
            "images",
            "primary_image",
            "detail",
            "is_active",
        ]

    def get_primary_image(self, obj):
        image = _get_primary_image(obj.images.all())
        if image is None:
            return None
        return {"id": image.id, "image_url": image.image_url, "alt_text": image.alt_text}

    def get_detail(self, obj):
        if obj.product_type == ProductType.BOOK and hasattr(obj, "book_detail"):
            return BookSerializer(obj.book_detail).data
        if obj.product_type == ProductType.ELECTRONICS and hasattr(obj, "electronics_detail"):
            return ElectronicsSerializer(obj.electronics_detail).data
        if obj.product_type == ProductType.FASHION and hasattr(obj, "fashion_detail"):
            return FashionSerializer(obj.fashion_detail).data
        return None


class ProductCreateSerializer(serializers.ModelSerializer):
    images = ProductImageSerializer(many=True, required=False, write_only=True)
    detail = serializers.DictField(write_only=True)

    class Meta:
        model = Product
        fields = [
            "id",
            "name",
            "price",
            "stock",
            "category",
            "product_type",
            "description",
            "is_active",
            "images",
            "detail",
        ]
        read_only_fields = ["id"]

    def validate_images(self, value):
        return _normalize_primary_images(value)

    def validate(self, attrs):
        product_type = attrs.get("product_type")
        detail = attrs.get("detail")
        self._validate_detail(product_type, detail, partial=False)
        return attrs

    @transaction.atomic
    def create(self, validated_data):
        images = validated_data.pop("images", [])
        detail = validated_data.pop("detail", {})
        product = Product.objects.create(**validated_data)
        self._save_detail(product, detail, partial=False)
        self._save_images(product, images)
        return product

    def _validate_detail(self, product_type, detail, partial):
        serializer = self._detail_serializer(product_type, detail, partial)
        serializer.is_valid(raise_exception=True)
        return serializer.validated_data

    def _save_detail(self, product, detail, partial):
        serializer = self._detail_serializer(product.product_type, detail, partial)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        if product.product_type == ProductType.BOOK:
            Book.objects.create(product=product, **data)
        elif product.product_type == ProductType.ELECTRONICS:
            Electronics.objects.create(product=product, **data)
        elif product.product_type == ProductType.FASHION:
            Fashion.objects.create(product=product, **data)

    def _save_images(self, product, images):
        if not images:
            return
        for image_data in images:
            ProductImage.objects.create(product=product, **image_data)

    def _detail_serializer(self, product_type, detail, partial):
        if product_type == ProductType.BOOK:
            return BookSerializer(data=detail, partial=partial)
        if product_type == ProductType.ELECTRONICS:
            return ElectronicsSerializer(data=detail, partial=partial)
        if product_type == ProductType.FASHION:
            return FashionSerializer(data=detail, partial=partial)
        raise serializers.ValidationError({"product_type": "Invalid product type."})


class ProductUpdateSerializer(serializers.ModelSerializer):
    detail = serializers.DictField(required=False, write_only=True)
    images = ProductImageSerializer(many=True, required=False, write_only=True)

    class Meta:
        model = Product
        fields = [
            "name",
            "price",
            "stock",
            "category",
            "description",
            "is_active",
            "detail",
            "images",
            "product_type",
        ]
        read_only_fields = ["product_type"]

    def validate_images(self, value):
        return _normalize_primary_images(value)

    def validate(self, attrs):
        if "product_type" in attrs:
            raise serializers.ValidationError({"product_type": "Product type cannot be changed."})
        detail = attrs.get("detail")
        if detail is not None:
            self._validate_detail(self.instance.product_type, detail, partial=True)
        return attrs

    def update(self, instance, validated_data):
        detail = validated_data.pop("detail", None)
        images = validated_data.pop("images", None)
        product = super().update(instance, validated_data)
        if detail is not None:
            self._save_detail(product, detail, partial=True)
        if images is not None:
            self._replace_images(product, images)
        return product

    def _validate_detail(self, product_type, detail, partial):
        serializer = self._detail_serializer(product_type, detail, partial)
        serializer.is_valid(raise_exception=True)
        return serializer.validated_data

    def _save_detail(self, product, detail, partial):
        serializer = self._detail_serializer(product.product_type, detail, partial)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        if product.product_type == ProductType.BOOK:
            obj, _created = Book.objects.get_or_create(product=product)
        elif product.product_type == ProductType.ELECTRONICS:
            obj, _created = Electronics.objects.get_or_create(product=product)
        else:
            obj, _created = Fashion.objects.get_or_create(product=product)
        for key, value in data.items():
            setattr(obj, key, value)
        obj.save()

    def _replace_images(self, product, images):
        product.images.all().delete()
        for image_data in images:
            ProductImage.objects.create(product=product, **image_data)

    def _detail_serializer(self, product_type, detail, partial):
        if product_type == ProductType.BOOK:
            return BookSerializer(data=detail, partial=partial)
        if product_type == ProductType.ELECTRONICS:
            return ElectronicsSerializer(data=detail, partial=partial)
        if product_type == ProductType.FASHION:
            return FashionSerializer(data=detail, partial=partial)
        raise serializers.ValidationError({"product_type": "Invalid product type."})
