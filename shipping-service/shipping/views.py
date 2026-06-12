from django.shortcuts import get_object_or_404
from rest_framework import status, views
from rest_framework.response import Response

from .models import Shipment, ShippingStatus
from .permissions import HasInternalApiKey, IsAdminOrStaff, IsAuthenticatedUser
from .serializers import (
    CreateShipmentSerializer,
    InternalCreateShipmentSerializer,
    ShipmentSerializer,
    UpdateShipmentStatusSerializer,
)
from .services import (
    create_shipment_for_order,
    get_access_token_from_request,
    update_shipment_status,
)


class ShipmentListCreateView(views.APIView):
    permission_classes = [IsAuthenticatedUser]

    def get(self, request):
        if request.user.is_staff:
            queryset = Shipment.objects.all()
        else:
            queryset = Shipment.objects.filter(user_id=request.user.id)

        status_filter = request.query_params.get("status")
        if status_filter:
            queryset = queryset.filter(status=status_filter)

        order_id = request.query_params.get("order_id")
        if order_id:
            queryset = queryset.filter(order_id=order_id)

        return Response(ShipmentSerializer(queryset, many=True).data)

    def post(self, request):
        serializer = CreateShipmentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        shipment = create_shipment_for_order(
            request.user,
            serializer.validated_data["order_id"],
            serializer.validated_data,
            access_token=get_access_token_from_request(request),
        )
        return Response(ShipmentSerializer(shipment).data, status=status.HTTP_201_CREATED)


class InternalCreateShipmentView(views.APIView):
    authentication_classes = []
    permission_classes = [HasInternalApiKey]

    def post(self, request):
        serializer = InternalCreateShipmentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        shipment = create_shipment_for_order(
            None,
            serializer.validated_data["order_id"],
            serializer.validated_data,
            allow_internal=True,
        )
        return Response(ShipmentSerializer(shipment).data, status=status.HTTP_201_CREATED)


class ShipmentDetailView(views.APIView):
    permission_classes = [IsAuthenticatedUser]

    def get(self, request, pk):
        if request.user.is_staff:
            shipment = get_object_or_404(Shipment, pk=pk)
        else:
            shipment = get_object_or_404(Shipment.objects.filter(user_id=request.user.id), pk=pk)
        return Response(ShipmentSerializer(shipment).data)


class UpdateShipmentStatusView(views.APIView):
    permission_classes = [IsAdminOrStaff]

    def patch(self, request, pk):
        shipment = get_object_or_404(Shipment, pk=pk)
        serializer = UpdateShipmentStatusSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        shipment = update_shipment_status(shipment, serializer.validated_data["status"])
        return Response(ShipmentSerializer(shipment).data)


class CancelShipmentView(views.APIView):
    permission_classes = [IsAuthenticatedUser]

    def post(self, request, pk):
        if request.user.is_staff:
            shipment = get_object_or_404(Shipment, pk=pk)
            if shipment.status in [ShippingStatus.DELIVERED, ShippingStatus.CANCELLED]:
                return Response(
                    {"detail": f"Cannot cancel shipment with status {shipment.status}."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
        else:
            shipment = get_object_or_404(Shipment.objects.filter(user_id=request.user.id), pk=pk)
            if shipment.status != ShippingStatus.PENDING:
                return Response(
                    {"detail": "You can only cancel shipments with PENDING status."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

        shipment.status = ShippingStatus.CANCELLED
        shipment.save(update_fields=["status", "updated_at"])
        return Response(ShipmentSerializer(shipment).data)

