from django.urls import path

from .views import CategoryListCreateView, InternalAIProductExportView, ProductDetailView, ProductListCreateView, SetPrimaryImageView

urlpatterns = [
    path("products", ProductListCreateView.as_view()),
    path("products/internal/ai-products", InternalAIProductExportView.as_view()),
    path("products/<int:pk>", ProductDetailView.as_view()),
    path("products/categories", CategoryListCreateView.as_view()),
    path("products/images/<int:pk>/set-primary", SetPrimaryImageView.as_view()),
]
