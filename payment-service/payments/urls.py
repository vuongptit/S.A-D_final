from django.urls import path

from . import views

urlpatterns = [
    path("payments/vnpay/create", views.CreateVNPayPaymentView.as_view(), name="vnpay-create"),
    path("payments/vnpay/return", views.VNPayReturnView.as_view(), name="vnpay-return"),
    path("payments/vnpay/ipn", views.VNPayIPNView.as_view(), name="vnpay-ipn"),
    path("payments", views.PaymentListView.as_view(), name="payment-list"),
    path("payments/<int:pk>", views.PaymentDetailView.as_view(), name="payment-detail"),
]

