from django.urls import path
from . import views

urlpatterns = [
    path("orders/checkout", views.CheckoutView.as_view(), name="order-checkout"),
    path("orders", views.OrderListView.as_view(), name="order-list"),
    path("orders/<int:pk>", views.OrderDetailView.as_view(), name="order-detail"),
    path("orders/<int:pk>/status", views.UpdateOrderStatusView.as_view(), name="order-status"),
    path("orders/<int:pk>/cancel", views.CancelOrderView.as_view(), name="order-cancel"),
    path("orders/<int:pk>/payment-confirm", views.ConfirmPaymentView.as_view(), name="order-payment-confirm"),
    path("orders/internal/<int:pk>", views.InternalOrderDetailView.as_view(), name="order-internal-detail"),
]
