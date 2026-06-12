from django.db import transaction
from django.db.models import Q
from django.conf import settings
from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Category, Product, ProductImage, ProductType
from .permissions import IsAdminOrStaff, IsAdminStaffOrReadOnly
from .serializers import (
    CategorySerializer,
    ProductCreateSerializer,
    ProductDetailSerializer,
    ProductListSerializer,
    ProductUpdateSerializer,
)
from .pagination import ProductPagination


def _is_admin_or_staff(user):
    role = getattr(user, "role", None)
    if role in {"ADMIN", "STAFF"}:
        return True
    return bool(getattr(user, "is_staff", False) or getattr(user, "is_superuser", False))


def _parse_bool(value):
    if value is None:
        return False
    return value.lower() in {"true", "1", "yes"}


class CategoryListCreateView(generics.ListCreateAPIView):
    serializer_class = CategorySerializer
    permission_classes = [IsAdminStaffOrReadOnly]

    def get_queryset(self):
        queryset = Category.objects.all()
        if _is_admin_or_staff(self.request.user):
            if _parse_bool(self.request.query_params.get("include_inactive")):
                return queryset
        return queryset.filter(is_active=True)


class ProductListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAdminStaffOrReadOnly]
    pagination_class = ProductPagination

    def get_queryset(self):
        queryset = Product.objects.all()
        include_inactive = _parse_bool(self.request.query_params.get("include_inactive"))
        if _is_admin_or_staff(self.request.user):
            if not include_inactive:
                queryset = queryset.filter(is_active=True)
        else:
            queryset = queryset.filter(is_active=True)

        category_id = self.request.query_params.get("category")
        if category_id:
            queryset = queryset.filter(category_id=category_id)

        product_type = self.request.query_params.get("type")
        if product_type in ProductType.values:
            queryset = queryset.filter(product_type=product_type)

        keyword = self.request.query_params.get("keyword")
        if keyword:
            queryset = queryset.filter(Q(name__icontains=keyword) | Q(description__icontains=keyword))

        return queryset

    def get_serializer_class(self):
        if self.request.method == "POST":
            return ProductCreateSerializer
        return ProductListSerializer


class ProductDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAdminStaffOrReadOnly]
    queryset = Product.objects.all()

    def get_queryset(self):
        queryset = super().get_queryset()
        if _is_admin_or_staff(self.request.user):
            return queryset
        return queryset.filter(is_active=True)

    def get_serializer_class(self):
        if self.request.method in {"PATCH", "PUT"}:
            return ProductUpdateSerializer
        return ProductDetailSerializer

    def perform_destroy(self, instance):
        instance.is_active = False
        instance.save(update_fields=["is_active"])

    def delete(self, request, *args, **kwargs):
        instance = self.get_object()
        self.perform_destroy(instance)
        return Response(status=status.HTTP_204_NO_CONTENT)


class SetPrimaryImageView(APIView):
    permission_classes = [IsAdminOrStaff]

    @transaction.atomic
    def post(self, request, pk):
        image = get_object_or_404(ProductImage, pk=pk)
        ProductImage.objects.filter(product=image.product, is_primary=True).exclude(id=image.id).update(
            is_primary=False
        )
        if not image.is_primary:
            image.is_primary = True
            image.save(update_fields=["is_primary"])
        return Response(
            {
                "id": image.id,
                "image_url": image.image_url,
                "alt_text": image.alt_text,
            },
            status=status.HTTP_200_OK,
        )


class InternalAIProductExportView(APIView):
    permission_classes = []

    def get(self, request):
        if request.headers.get("X-Internal-Api-Key") != settings.INTERNAL_API_KEY:
            return Response({"detail": "Forbidden."}, status=status.HTTP_403_FORBIDDEN)
        products = (
            Product.objects.filter(is_active=True)
            .select_related("category", "book_detail", "electronics_detail", "fashion_detail")
            .prefetch_related("images")
            .order_by("id")
        )
        return Response([self._serialize(product) for product in products], status=status.HTTP_200_OK)

    def _serialize(self, product):
        image = next((item for item in product.images.all() if item.is_primary), None)
        detail = {}
        brand = None
        if product.product_type == ProductType.BOOK and hasattr(product, "book_detail"):
            detail = {
                "author": product.book_detail.author,
                "publisher": product.book_detail.publisher,
                "isbn": product.book_detail.isbn,
            }
            brand = product.book_detail.publisher
        elif product.product_type == ProductType.ELECTRONICS and hasattr(product, "electronics_detail"):
            detail = {"brand": product.electronics_detail.brand, "warranty": product.electronics_detail.warranty}
            brand = product.electronics_detail.brand
        elif product.product_type == ProductType.FASHION and hasattr(product, "fashion_detail"):
            detail = {"size": product.fashion_detail.size, "color": product.fashion_detail.color}
            brand = self._infer_fashion_brand(product.name)
        return {
            "id": product.id,
            "name": product.name,
            "price": str(product.price),
            "stock": product.stock,
            "category": product.category.name,
            "product_type": product.product_type,
            "description": product.description,
            "brand": brand,
            "image_url": image.image_url if image else None,
            "detail": detail,
            "created_at": product.created_at.isoformat(),
        }

    def _infer_fashion_brand(self, name):
        normalized = name.lower().replace("'", "")
        for brand in ["Levi's", "Nike", "Adidas", "Uniqlo", "Zara", "H&M", "Coach", "Ray-Ban", "Muji", "Mango", "Converse"]:
            if brand.lower().replace("'", "") in normalized:
                return brand
        return "Fashion Brand"
