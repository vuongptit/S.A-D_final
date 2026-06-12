Bạn là senior Django REST Framework developer. Hãy tạo `payment-service` cho hệ thống microservice Django ecommerce, tích hợp VNPay sandbox.

Bối cảnh hệ thống:

- user-service cấp JWT.
- product-service quản lý sản phẩm.
- cart-service quản lý giỏ hàng.
- order-service tạo order từ cart.
- payment-service xử lý thanh toán.
- shipping-service sẽ tách riêng sau.
- Toàn hệ thống dùng chung JWT do user-service cấp.
- payment-service không có bảng User riêng.
- payment-service lấy user_id, email, role từ JWT.
- payment-service không xử lý shipping.
- payment-service không tạo order.
- payment-service chỉ tạo payment transaction cho order đã có.
- Payment sẽ bắt đầu sau khi frontend đã checkout thành công và có order_id.

Luồng nghiệp vụ:

1. User checkout ở order-service.
2. order-service tạo Order với status=PENDING.
3. Frontend gọi payment-service để tạo thanh toán VNPay cho order đó.
4. payment-service gọi order-service lấy thông tin order.
5. payment-service tạo PaymentTransaction PENDING.
6. payment-service build payment_url VNPay.
7. Frontend redirect user sang payment_url.
8. VNPay redirect về ReturnUrl.
9. VNPay gọi IPN URL.
10. payment-service verify checksum và cập nhật PaymentTransaction.

VNPay sandbox config qua .env:

- VNPAY_TMN_CODE
- VNPAY_HASH_SECRET
- VNPAY_PAYMENT_URL=https://sandbox.vnpayment.vn/paymentv2/vpcpay.html
- VNPAY_RETURN_URL
- VNPAY_IPN_URL

Không hardcode secret trong code.

Thông tin sandbox local dev:

- VNPAY_TMN_CODE=W9KEZCCR
- VNPAY_HASH_SECRET=C7FPT56SV8TF7UUYJ5A0UOF2ZDMUV52I
- VNPAY_PAYMENT_URL=https://sandbox.vnpayment.vn/paymentv2/vpcpay.html

Lưu ý:

- Các giá trị secret phải đặt trong `.env`, không hardcode trong source.
- Nếu deploy thật, secret phải đổi lại và không commit `.env`.

Yêu cầu model:

1. PaymentProvider enum:

- VNPAY

2. PaymentStatus enum:

- PENDING
- SUCCESS
- FAILED
- CANCELLED

3. PaymentTransaction

Fields:

- user_id: IntegerField
- order_id: IntegerField
- amount: DecimalField max_digits=12 decimal_places=2
- provider: CharField choices PaymentProvider default VNPAY
- status: CharField choices PaymentStatus default PENDING
- vnp_txn_ref: CharField max_length=100 unique=True
- vnp_transaction_no: CharField max_length=100 blank=True null=True
- vnp_response_code: CharField max_length=10 blank=True null=True
- vnp_transaction_status: CharField max_length=10 blank=True null=True
- payment_url: TextField blank=True null=True
- raw_request: JSONField default=dict blank=True
- raw_return: JSONField default=dict blank=True
- raw_ipn: JSONField default=dict blank=True
- paid_at: DateTimeField blank=True null=True
- created_at: DateTimeField auto_now_add=True
- updated_at: DateTimeField auto_now=True

Yêu cầu model:

- Không lưu thông tin thẻ.
- Không lưu dữ liệu nhạy cảm ngoài mã giao dịch cần thiết.
- `vnp_txn_ref` là mã giao dịch merchant gửi sang VNPay.
- Nếu order đã có payment SUCCESS thì không cho tạo payment mới.
- Nếu order có payment PENDING thì trả lại payment_url cũ.
- Nếu order có payment FAILED/CANCELLED thì cho tạo transaction mới.

Authentication:

Tạo file:
payments/authentication.py

Implement JWTUserAuthentication:

- Kế thừa BaseAuthentication.
- Đọc Authorization: Bearer <token>.
- Nếu không có Authorization header thì return None.
- Nếu sai format thì raise AuthenticationFailed.
- Validate bằng SimpleJWT AccessToken.
- Dùng JWT_SIGNING_KEY từ env, giống user-service.
- Tạo lightweight user object:
  - id
  - email
  - role
  - full_name
  - is_authenticated = True
  - is_staff = role in ["ADMIN", "STAFF"]
  - is_superuser = role == "ADMIN"
- Trả về tuple (user, token).

Permissions:

Tạo file:
payments/permissions.py

Có:

- IsAuthenticatedUser
- IsAdminOrStaff
- IsOwnerOrAdminStaff

Logic:

- CUSTOMER chỉ xem payment của mình.
- ADMIN/STAFF xem được tất cả payment.

Order client:

Tạo file:
payments/order_client.py

Functions:

1. get_order(order_id, access_token)

- Gọi:
  GET {ORDER_SERVICE_BASE_URL}/api/orders/{order_id}
- Gửi header:
  Authorization: Bearer <access_token>
- Trả order dict.
- Nếu order-service trả 404 thì raise ValidationError("Order not found").
- Nếu lỗi khác thì raise ValidationError("Cannot fetch order detail").

Không cần update order status trong bản đầu.
Payment-service chỉ cập nhật PaymentTransaction.
Order status vẫn do order-service/admin xử lý.

VNPay utility:

Tạo file:
payments/vnpay.py

Functions:

1. get_client_ip(request)

- Nếu có X-Forwarded-For thì lấy IP đầu tiên.
- Nếu không thì lấy REMOTE_ADDR.
- Nếu không có thì default "127.0.0.1".

2. build_payment_url(payment, request)

- Build URL thanh toán VNPay.
- Params cần có:
  - vnp_Version = "2.1.0"
  - vnp_Command = "pay"
  - vnp_TmnCode = settings.VNPAY_TMN_CODE
  - vnp_Amount = int(payment.amount \* 100)
  - vnp_CurrCode = "VND"
  - vnp_TxnRef = payment.vnp_txn_ref
  - vnp_OrderInfo = "Thanh toan don hang {order_id}"
  - vnp_OrderType = "other"
  - vnp_Locale = "vn"
  - vnp_ReturnUrl = settings.VNPAY_RETURN_URL
  - vnp_IpAddr = client IP
  - vnp_CreateDate = yyyyMMddHHmmss
- Sort params theo key.
- Build query string đúng chuẩn.
- Tạo secure hash HMAC SHA512 bằng VNPAY_HASH_SECRET.
- Append `vnp_SecureHash`.
- Return full payment URL:
  {VNPAY_PAYMENT_URL}?{query}&vnp_SecureHash={secure_hash}

3. verify_vnpay_signature(params)

- Nhận query params từ request.GET.
- Convert sang dict string.
- Lấy `vnp_SecureHash`.
- Remove:
  - vnp_SecureHash
  - vnp_SecureHashType nếu có
- Sort params theo key.
- Build query string đúng chuẩn.
- Hash HMAC SHA512 với VNPAY_HASH_SECRET.
- So sánh case-insensitive với vnp_SecureHash.
- Return True/False.

Lưu ý VNPay:

- Amount gửi sang VNPay phải nhân 100.
- Success khi:
  - vnp_ResponseCode == "00"
  - vnp_TransactionStatus == "00"
- Phải verify checksum ở ReturnUrl và IPN.
- IPN đáng tin hơn ReturnUrl để cập nhật trạng thái backend.
- Nhưng bản đầu có thể cập nhật ở cả ReturnUrl và IPN, miễn verify checksum.

Service layer:

Tạo file:
payments/services.py

Functions:

1. get_access_token_from_request(request)

- Lấy raw access token từ Authorization Bearer header.

2. generate_vnp_txn_ref(order_id)

- Sinh mã unique, ví dụ:
  ORDER*{order_id}*{timestamp}
- Đảm bảo không trùng PaymentTransaction.vnp_txn_ref.

3. create_vnpay_payment(user, order_id, access_token, request)

- Gọi order-service lấy order detail.
- Kiểm tra order.user_id == user.id, trừ ADMIN/STAFF.
- Kiểm tra order status không CANCELLED.
- Lấy amount từ order.total_amount.
- Nếu amount <= 0 thì raise ValidationError.
- Nếu order đã có PaymentTransaction SUCCESS thì raise ValidationError("Order already paid").
- Nếu order có PaymentTransaction PENDING và có payment_url thì trả transaction đó.
- Nếu không thì tạo PaymentTransaction PENDING:
  - user_id=user.id
  - order_id=order_id
  - amount=order.total_amount
  - provider=VNPAY
  - status=PENDING
  - vnp_txn_ref=generate_vnp_txn_ref(order_id)
- Build payment_url bằng VNPay utility.
- Lưu payment_url và raw_request.
- Trả payment.

4. handle_vnpay_return(params)

- Verify signature.
- Nếu invalid thì trả dict lỗi.
- Tìm payment theo vnp_TxnRef.
- Lưu raw_return.
- Cập nhật:
  - vnp_response_code
  - vnp_transaction_status
  - vnp_transaction_no
- Nếu response_code == "00" và transaction_status == "00":
  - status=SUCCESS
  - paid_at=timezone.now() nếu chưa có.
- Ngược lại:
  - status=FAILED
- Trả dict:
  {
  "success": true/false,
  "payment_status": "...",
  "order_id": ...
  }

5. handle_vnpay_ipn(params)

- Verify signature.
- Nếu invalid:
  return {"RspCode": "97", "Message": "Invalid Checksum"}
- Tìm payment theo vnp_TxnRef.
- Nếu không thấy:
  return {"RspCode": "01", "Message": "Order not found"}
- Check amount:
  VNPay amount / 100 phải bằng payment.amount.
- Nếu mismatch:
  return {"RspCode": "04", "Message": "Invalid Amount"}
- Nếu payment đã SUCCESS:
  return {"RspCode": "02", "Message": "Order already confirmed"}
- Lưu raw_ipn.
- Cập nhật response_code, transaction_status, transaction_no.
- Nếu response_code == "00" và transaction_status == "00":
  - status=SUCCESS
  - paid_at=timezone.now()
  - return {"RspCode": "00", "Message": "Confirm Success"}
- Nếu fail:
  - status=FAILED
  - return {"RspCode": "00", "Message": "Confirm Success"}

Serializers:

Tạo file:
payments/serializers.py

1. CreateVNPayPaymentSerializer
   Fields:

- order_id

Validate:

- order_id > 0.

2. PaymentTransactionSerializer
   Fields:

- id
- user_id
- order_id
- amount
- provider
- status
- vnp_txn_ref
- vnp_transaction_no
- vnp_response_code
- vnp_transaction_status
- payment_url
- paid_at
- created_at
- updated_at

Read-only:

- tất cả trừ order_id ở create serializer.

Views:

Tạo file:
payments/views.py

1. CreateVNPayPaymentView

Endpoint:
POST /api/payments/vnpay/create

Yêu cầu:

- Cần authentication.
- Body:
  {
  "order_id": 1
  }
- Lấy access token từ request.
- Gọi create_vnpay_payment.
- Trả PaymentTransactionSerializer.

Response:
{
"id": 1,
"user_id": 1,
"order_id": 1,
"amount": "39980000.00",
"provider": "VNPAY",
"status": "PENDING",
"payment_url": "https://sandbox.vnpayment.vn/paymentv2/vpcpay.html?..."
}

2. VNPayReturnView

Endpoint:
GET /api/payments/vnpay/return

Yêu cầu:

- Public.
- Nhận query params từ VNPay.
- Gọi handle_vnpay_return.
- Trả JSON kết quả.
- Bản đầu không cần redirect frontend.

3. VNPayIPNView

Endpoint:
GET /api/payments/vnpay/ipn

Yêu cầu:

- Public.
- Nhận query params từ VNPay.
- Gọi handle_vnpay_ipn.
- Trả JSON đúng format:
  {
  "RspCode": "00",
  "Message": "Confirm Success"
  }

4. PaymentListView

Endpoint:
GET /api/payments

Yêu cầu:

- Cần authentication.
- CUSTOMER chỉ xem payment của mình.
- ADMIN/STAFF xem tất cả.
- Hỗ trợ filter:
  - ?status=PENDING
  - ?order_id=1

5. PaymentDetailView

Endpoint:
GET /api/payments/<id>

Yêu cầu:

- Cần authentication.
- CUSTOMER chỉ xem payment của mình.
- ADMIN/STAFF xem tất cả.
- Nếu không có quyền thì trả 404.

URLs:

Tạo payments/urls.py không trailing slash:

urlpatterns:

- path("payments/vnpay/create", CreateVNPayPaymentView.as_view())
- path("payments/vnpay/return", VNPayReturnView.as_view())
- path("payments/vnpay/ipn", VNPayIPNView.as_view())
- path("payments", PaymentListView.as_view())
- path("payments/<int:pk>", PaymentDetailView.as_view())

Trong config/urls.py:
path("api/", include("payments.urls"))

Settings:

Cập nhật config/settings.py:

- Thêm "payments" vào INSTALLED_APPS.
- REST_FRAMEWORK dùng payments.authentication.JWTUserAuthentication.
- SIMPLE_JWT SIGNING_KEY đọc từ JWT_SIGNING_KEY.
- ORDER_SERVICE_BASE_URL đọc từ env.
- VNPAY_TMN_CODE đọc từ env.
- VNPAY_HASH_SECRET đọc từ env.
- VNPAY_PAYMENT_URL đọc từ env.
- VNPAY_RETURN_URL đọc từ env.
- VNPAY_IPN_URL đọc từ env.

.env local:
JWT_SIGNING_KEY=dev-jwt-secret-key
ORDER_SERVICE_BASE_URL=http://localhost:8004
VNPAY_TMN_CODE=W9KEZCCR
VNPAY_HASH_SECRET=C7FPT56SV8TF7UUYJ5A0UOF2ZDMUV52I
VNPAY_PAYMENT_URL=https://sandbox.vnpayment.vn/paymentv2/vpcpay.html
VNPAY_RETURN_URL=http://localhost:8005/api/payments/vnpay/return
VNPAY_IPN_URL=http://localhost:8005/api/payments/vnpay/ipn

.env Docker:
JWT_SIGNING_KEY=dev-jwt-secret-key
ORDER_SERVICE_BASE_URL=http://order-service:8000
VNPAY_TMN_CODE=W9KEZCCR
VNPAY_HASH_SECRET=C7FPT56SV8TF7UUYJ5A0UOF2ZDMUV52I
VNPAY_PAYMENT_URL=https://sandbox.vnpayment.vn/paymentv2/vpcpay.html
VNPAY_RETURN_URL=http://localhost/api/payments/vnpay/return
VNPAY_IPN_URL=http://localhost/api/payments/vnpay/ipn

Admin:

Tạo payments/admin.py:

- Register PaymentTransaction.
- list_display:
  - id
  - order_id
  - user_id
  - amount
  - provider
  - status
  - vnp_txn_ref
  - vnp_transaction_no
  - created_at
  - paid_at
- search_fields:
  - vnp_txn_ref
  - vnp_transaction_no
  - order_id
  - user_id
- list_filter:
  - provider
  - status
  - created_at

Files cần sinh:

- payments/models.py
- payments/serializers.py
- payments/views.py
- payments/urls.py
- payments/authentication.py
- payments/permissions.py
- payments/order_client.py
- payments/vnpay.py
- payments/services.py
- payments/admin.py
- config/settings.py phần cần thêm
- config/urls.py phần cần thêm
- requirements.txt nếu cần

Test flow:

1. Login user-service lấy accessToken.
2. Add product vào cart.
3. Checkout tạo order.
4. Gọi:
   POST http://localhost:8005/api/payments/vnpay/create

Header:
Authorization: Bearer <accessToken>

Body:
{
"order_id": 1
}

5. Copy payment_url từ response, mở trên browser.
6. Thanh toán bằng VNPay sandbox.
7. VNPay redirect về:
   GET /api/payments/vnpay/return
8. Kiểm tra:
   GET /api/payments
   Header:
   Authorization: Bearer <accessToken>

Yêu cầu:

- Code chạy được, không pseudo-code.
- Không hardcode VNPay secret trong source.
- Không xử lý shipping.
- Không tạo order trong payment-service.
- Không lưu thông tin thẻ.
- Không thêm payment fields vào order-service.
- PaymentTransaction là nguồn lưu trạng thái thanh toán.
