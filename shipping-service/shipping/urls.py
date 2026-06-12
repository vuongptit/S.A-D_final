from django.urls import path

from . import views

urlpatterns = [
    path("shipping/shipments", views.ShipmentListCreateView.as_view(), name="shipment-list-create"),
    path("shipping/shipments/<int:pk>", views.ShipmentDetailView.as_view(), name="shipment-detail"),
    path("shipping/shipments/<int:pk>/status", views.UpdateShipmentStatusView.as_view(), name="shipment-status"),
    path("shipping/shipments/<int:pk>/cancel", views.CancelShipmentView.as_view(), name="shipment-cancel"),
    path("shipping/internal/shipments", views.InternalCreateShipmentView.as_view(), name="shipment-internal-create"),
]

