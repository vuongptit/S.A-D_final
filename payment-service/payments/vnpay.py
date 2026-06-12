import hashlib
import hmac
from urllib.parse import urlencode

from django.conf import settings
from django.utils import timezone


def get_client_ip(request):
    forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
    if forwarded_for:
        return forwarded_for.split(",")[0].strip()

    return request.META.get("REMOTE_ADDR") or "127.0.0.1"


def _normalize_params(params):
    normalized = {}
    for key, value in params.items():
        if value is None:
            continue
        if isinstance(value, list):
            value = value[0] if value else ""
        normalized[str(key)] = str(value)
    return normalized


def _build_hash_data(params):
    sorted_params = sorted(params.items())
    return urlencode(sorted_params)


def _secure_hash(params):
    hash_data = _build_hash_data(params)
    return hmac.new(
        settings.VNPAY_HASH_SECRET.encode("utf-8"),
        hash_data.encode("utf-8"),
        hashlib.sha512,
    ).hexdigest()


def build_payment_url(payment, request):
    params = {
        "vnp_Version": "2.1.0",
        "vnp_Command": "pay",
        "vnp_TmnCode": settings.VNPAY_TMN_CODE,
        "vnp_Amount": int(payment.amount * 100),
        "vnp_CurrCode": "VND",
        "vnp_TxnRef": payment.vnp_txn_ref,
        "vnp_OrderInfo": f"Thanh toan don hang {payment.order_id}",
        "vnp_OrderType": "other",
        "vnp_Locale": "vn",
        "vnp_ReturnUrl": settings.VNPAY_RETURN_URL,
        "vnp_IpAddr": get_client_ip(request),
        "vnp_CreateDate": timezone.localtime().strftime("%Y%m%d%H%M%S"),
    }
    params = _normalize_params(params)
    secure_hash = _secure_hash(params)
    query_string = _build_hash_data(params)
    return f"{settings.VNPAY_PAYMENT_URL}?{query_string}&vnp_SecureHash={secure_hash}"


def verify_vnpay_signature(params):
    normalized = _normalize_params(params)
    secure_hash = normalized.pop("vnp_SecureHash", "")
    normalized.pop("vnp_SecureHashType", None)

    if not secure_hash:
        return False

    expected_hash = _secure_hash(normalized)
    return hmac.compare_digest(expected_hash.lower(), secure_hash.lower())

