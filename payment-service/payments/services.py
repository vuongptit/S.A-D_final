import time
import uuid
import logging
from decimal import Decimal, InvalidOperation

from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from .models import PaymentProvider, PaymentStatus, PaymentTransaction
from .order_client import confirm_order_payment, get_order
from .vnpay import build_payment_url, verify_vnpay_signature

logger = logging.getLogger(__name__)


def get_access_token_from_request(request):
    header = request.META.get("HTTP_AUTHORIZATION", "")
    if not header:
        raise ValidationError("Authorization header is required")

    parts = header.split()
    if len(parts) != 2 or parts[0].lower() != "bearer":
        raise ValidationError("Invalid authorization header format")

    return parts[1]


def generate_vnp_txn_ref(order_id):
    for _ in range(5):
        txn_ref = f"ORDER_{order_id}_{int(time.time() * 1000)}_{uuid.uuid4().hex[:8]}"
        if not PaymentTransaction.objects.filter(vnp_txn_ref=txn_ref).exists():
            return txn_ref

    raise ValidationError("Cannot generate unique payment reference")


def _extract_order_amount(order):
    try:
        amount = Decimal(str(order.get("total_amount")))
    except (InvalidOperation, TypeError):
        raise ValidationError("Invalid order amount")

    if amount <= 0:
        raise ValidationError("Order amount must be greater than zero")

    return amount


def create_vnpay_payment(user, order_id, access_token, request):
    order = get_order(order_id, access_token)

    order_user_id = order.get("user_id")
    if not user.is_staff and int(order_user_id) != int(user.id):
        raise ValidationError("You do not have permission to pay this order")

    if order.get("status") == "CANCELLED":
        raise ValidationError("Cannot pay a cancelled order")

    amount = _extract_order_amount(order)

    with transaction.atomic():
        if PaymentTransaction.objects.filter(
            order_id=order_id,
            status=PaymentStatus.SUCCESS,
        ).exists():
            raise ValidationError("Order already paid")

        pending_payment = (
            PaymentTransaction.objects.select_for_update()
            .filter(
                order_id=order_id,
                status=PaymentStatus.PENDING,
                payment_url__isnull=False,
            )
            .exclude(payment_url="")
            .order_by("-created_at")
            .first()
        )
        if pending_payment:
            return pending_payment

        payment = PaymentTransaction.objects.create(
            user_id=user.id,
            order_id=order_id,
            amount=amount,
            provider=PaymentProvider.VNPAY,
            status=PaymentStatus.PENDING,
            vnp_txn_ref=generate_vnp_txn_ref(order_id),
        )

        payment.payment_url = build_payment_url(payment, request)
        payment.raw_request = {
            "order": order,
            "provider": PaymentProvider.VNPAY,
        }
        payment.save(update_fields=["payment_url", "raw_request", "updated_at"])
        return payment


def _params_to_dict(params):
    data = {}
    for key, value in params.items():
        if isinstance(value, list):
            value = value[0] if value else ""
        data[str(key)] = str(value)
    return data


def _update_payment_from_vnpay(payment, data, raw_field):
    response_code = data.get("vnp_ResponseCode", "")
    transaction_status = data.get("vnp_TransactionStatus", "")

    setattr(payment, raw_field, data)
    payment.vnp_response_code = response_code
    payment.vnp_transaction_status = transaction_status
    payment.vnp_transaction_no = data.get("vnp_TransactionNo", "")

    if response_code == "00" and transaction_status == "00":
        payment.status = PaymentStatus.SUCCESS
        if not payment.paid_at:
            payment.paid_at = timezone.now()
    else:
        payment.status = PaymentStatus.FAILED

    payment.save(
        update_fields=[
            raw_field,
            "vnp_response_code",
            "vnp_transaction_status",
            "vnp_transaction_no",
            "status",
            "paid_at",
            "updated_at",
        ]
    )

    return payment


def handle_vnpay_return(params):
    data = _params_to_dict(params)
    if not verify_vnpay_signature(data):
        return {
            "success": False,
            "message": "Invalid checksum",
            "payment_status": None,
            "order_id": None,
        }

    payment = PaymentTransaction.objects.filter(
        vnp_txn_ref=data.get("vnp_TxnRef")
    ).first()
    if not payment:
        return {
            "success": False,
            "message": "Payment not found",
            "payment_status": None,
            "order_id": None,
        }

    payment = _update_payment_from_vnpay(payment, data, "raw_return")
    order_confirmed = False
    if payment.status == PaymentStatus.SUCCESS:
        try:
            confirm_order_payment(payment.order_id)
            order_confirmed = True
        except ValidationError:
            logger.exception("Payment succeeded but order confirm failed for order %s", payment.order_id)

    return {
        "success": payment.status == PaymentStatus.SUCCESS,
        "payment_status": payment.status,
        "order_id": payment.order_id,
        "order_confirmed": order_confirmed,
    }


def handle_vnpay_ipn(params):
    data = _params_to_dict(params)
    if not verify_vnpay_signature(data):
        return {"RspCode": "97", "Message": "Invalid Checksum"}

    payment = PaymentTransaction.objects.filter(
        vnp_txn_ref=data.get("vnp_TxnRef")
    ).first()
    if not payment:
        return {"RspCode": "01", "Message": "Order not found"}

    try:
        vnp_amount = Decimal(data.get("vnp_Amount", "0")) / Decimal("100")
    except InvalidOperation:
        return {"RspCode": "04", "Message": "Invalid Amount"}

    if vnp_amount != payment.amount:
        return {"RspCode": "04", "Message": "Invalid Amount"}

    if payment.status == PaymentStatus.SUCCESS:
        try:
            confirm_order_payment(payment.order_id)
        except ValidationError:
            logger.exception("Cannot confirm already-paid order %s", payment.order_id)
            return {"RspCode": "99", "Message": "Cannot confirm order"}
        return {"RspCode": "02", "Message": "Order already confirmed"}

    payment = _update_payment_from_vnpay(payment, data, "raw_ipn")
    if payment.status == PaymentStatus.SUCCESS:
        try:
            confirm_order_payment(payment.order_id)
        except ValidationError:
            logger.exception("Payment succeeded but order confirm failed for order %s", payment.order_id)
            return {"RspCode": "99", "Message": "Cannot confirm order"}

    return {"RspCode": "00", "Message": "Confirm Success"}
