from django.urls import path

from .views import (
    CartDetailView,
    CartItemsView,
    DecreaseCartItemView,
    IncreaseCartItemView,
    InternalCreateCartView,
    RemoveFromCartView,
)

urlpatterns = [
    path("cart", CartDetailView.as_view()),
    path("cart/items", CartItemsView.as_view()),
    path("cart/items/<int:pk>/increase", IncreaseCartItemView.as_view()),
    path("cart/items/<int:pk>/decrease", DecreaseCartItemView.as_view()),
    path("cart/items/<int:pk>", RemoveFromCartView.as_view()),
    path("cart/internal/create", InternalCreateCartView.as_view()),
]
