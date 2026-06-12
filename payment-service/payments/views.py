import logging

from django.shortcuts import get_object_or_404
from rest_framework import status, views
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response

from .models import PaymentTransaction
from .permissions import IsAuthenticatedUser
from .serializers import CreateVNPayPaymentSerializer, PaymentTransactionSerializer
from .services import (
    create_vnpay_payment,
    get_access_token_from_request,
    handle_vnpay_ipn,
    handle_vnpay_return,
)

logger = logging.getLogger(__name__)


class CreateVNPayPaymentView(views.APIView):
    permission_classes = [IsAuthenticatedUser]

    def post(self, request):
        serializer = CreateVNPayPaymentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        order_id = serializer.validated_data["order_id"]
        access_token = get_access_token_from_request(request)

        try:
            payment = create_vnpay_payment(request.user, order_id, access_token, request)
        except ValidationError:
            raise
        except Exception as exc:
            logger.exception("Create VNPay payment failed for order %s", order_id)
            raise ValidationError(f"Create payment failed: {str(exc)}")

        return Response(
            PaymentTransactionSerializer(payment).data,
            status=status.HTTP_201_CREATED,
        )


class VNPayReturnView(views.APIView):
    authentication_classes = []
    permission_classes = []

    def get(self, request):
        result = handle_vnpay_return(request.query_params)
        return Response(result)


class VNPayIPNView(views.APIView):
    authentication_classes = []
    permission_classes = []

    def get(self, request):
        result = handle_vnpay_ipn(request.query_params)
        return Response(result)


class PaymentListView(views.APIView):
    permission_classes = [IsAuthenticatedUser]

    def get(self, request):
        if request.user.is_staff:
            queryset = PaymentTransaction.objects.all()
        else:
            queryset = PaymentTransaction.objects.filter(user_id=request.user.id)

        status_filter = request.query_params.get("status")
        if status_filter:
            queryset = queryset.filter(status=status_filter)

        order_id = request.query_params.get("order_id")
        if order_id:
            queryset = queryset.filter(order_id=order_id)

        serializer = PaymentTransactionSerializer(queryset, many=True)
        return Response(serializer.data)


class PaymentDetailView(views.APIView):
    permission_classes = [IsAuthenticatedUser]

    def get(self, request, pk):
        if request.user.is_staff:
            payment = get_object_or_404(PaymentTransaction, pk=pk)
        else:
            payment = get_object_or_404(
                PaymentTransaction.objects.filter(user_id=request.user.id),
                pk=pk,
            )

        serializer = PaymentTransactionSerializer(payment)
        return Response(serializer.data)

