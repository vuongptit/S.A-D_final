import logging
from django.conf import settings
from rest_framework import status, views
from rest_framework.response import Response
from rest_framework.exceptions import ValidationError
from django.shortcuts import get_object_or_404
from .models import Order, OrderStatus
from .serializers import OrderSerializer, CheckoutSerializer, UpdateOrderStatusSerializer
from .permissions import IsAuthenticatedUser, IsAdminOrStaff, IsOwnerOrAdminStaff, CanCancelOrder
from .services import checkout, get_access_token_from_request
from .shipping_client import create_shipment_for_order

logger = logging.getLogger(__name__)


class CheckoutView(views.APIView):
    permission_classes = [IsAuthenticatedUser]

    def post(self, request):
        serializer = CheckoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        user_id = request.user.id
        access_token = get_access_token_from_request(request)
        checkout_data = serializer.validated_data
        
        try:
            order = checkout(user_id, checkout_data, access_token)
        except ValidationError as e:
            raise e
        except Exception as e:
            logger.exception(f"Checkout failed for user {user_id}")
            raise ValidationError(f"Checkout failed: {str(e)}")
        
        return Response(
            OrderSerializer(order).data,
            status=status.HTTP_201_CREATED,
        )


class OrderListView(views.APIView):
    permission_classes = [IsAuthenticatedUser]

    def get(self, request):
        if request.user.is_staff:
            queryset = Order.objects.all()
        else:
            queryset = Order.objects.filter(user_id=request.user.id)
        
        status_filter = request.query_params.get("status")
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        
        queryset = queryset.prefetch_related("items")
        
        serializer = OrderSerializer(queryset, many=True)
        return Response(serializer.data)


class OrderDetailView(views.APIView):
    permission_classes = [IsAuthenticatedUser]

    def get(self, request, pk):
        if request.user.is_staff:
            order = get_object_or_404(Order.objects.prefetch_related("items"), pk=pk)
        else:
            order = get_object_or_404(
                Order.objects.filter(user_id=request.user.id).prefetch_related("items"),
                pk=pk
            )
        
        serializer = OrderSerializer(order)
        return Response(serializer.data)


class UpdateOrderStatusView(views.APIView):
    permission_classes = [IsAdminOrStaff]

    def patch(self, request, pk):
        order = get_object_or_404(Order.objects.prefetch_related("items"), pk=pk)
        
        serializer = UpdateOrderStatusSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        new_status = serializer.validated_data["status"]
        
        if not order.can_transition_to(new_status):
            return Response(
                {
                    "detail": f"Cannot transition from {order.status} to {new_status}.",
                    "current_status": order.status,
                    "valid_transitions": self._get_valid_transitions(order.status),
                },
                status=status.HTTP_400_BAD_REQUEST,
            )
        
        order.status = new_status
        order.save(update_fields=["status", "updated_at"])
        
        return Response(OrderSerializer(order).data)
    
    def _get_valid_transitions(self, current_status):
        transitions = {
            OrderStatus.PENDING: [OrderStatus.CONFIRMED, OrderStatus.CANCELLED],
            OrderStatus.CONFIRMED: [OrderStatus.PROCESSING, OrderStatus.CANCELLED],
            OrderStatus.PROCESSING: [OrderStatus.COMPLETED, OrderStatus.CANCELLED],
            OrderStatus.COMPLETED: [],
            OrderStatus.CANCELLED: [],
        }
        return transitions.get(current_status, [])


class CancelOrderView(views.APIView):
    permission_classes = [IsAuthenticatedUser]

    def post(self, request, pk):
        if request.user.is_staff:
            order = get_object_or_404(Order.objects.prefetch_related("items"), pk=pk)
        else:
            order = get_object_or_404(
                Order.objects.filter(user_id=request.user.id).prefetch_related("items"),
                pk=pk
            )
        
        if request.user.is_staff:
            if not order.can_be_cancelled_by_admin_staff():
                return Response(
                    {"detail": f"Cannot cancel order with status {order.status}."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
        else:
            if not order.can_be_cancelled_by_customer():
                return Response(
                    {"detail": "You can only cancel orders with PENDING status."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
        
        order.status = OrderStatus.CANCELLED
        order.save(update_fields=["status", "updated_at"])
        
        return Response(OrderSerializer(order).data)


class ConfirmPaymentView(views.APIView):
    authentication_classes = []
    permission_classes = []

    def post(self, request, pk):
        configured_secret = settings.PAYMENT_SERVICE_SECRET
        provided_secret = request.headers.get("X-Service-Secret", "")

        if not configured_secret or provided_secret != configured_secret:
            return Response(
                {"detail": "Invalid service secret."},
                status=status.HTTP_403_FORBIDDEN,
            )

        order = get_object_or_404(Order.objects.prefetch_related("items"), pk=pk)

        if order.status == OrderStatus.CANCELLED:
            return Response(
                {"detail": "Cannot confirm a cancelled order."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if order.status == OrderStatus.PENDING:
            order.status = OrderStatus.CONFIRMED
            order.save(update_fields=["status", "updated_at"])

        create_shipment_for_order(order)

        return Response(OrderSerializer(order).data)


class InternalOrderDetailView(views.APIView):
    authentication_classes = []
    permission_classes = []

    def get(self, request, pk):
        configured_key = settings.INTERNAL_API_KEY
        provided_key = request.headers.get("X-Internal-Api-Key", "")

        if not configured_key or provided_key != configured_key:
            return Response(
                {"detail": "Invalid internal API key."},
                status=status.HTTP_403_FORBIDDEN,
            )

        order = get_object_or_404(Order.objects.prefetch_related("items"), pk=pk)
        return Response(OrderSerializer(order).data)
