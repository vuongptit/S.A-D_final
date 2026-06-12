Bạn là senior Django REST Framework developer. Hãy tạo `shipping-service` cho hệ thống microservice Django ecommerce.

Bối cảnh hệ thống:

- user-service cấp JWT.
- product-service quản lý sản phẩm.
- cart-service quản lý giỏ hàng.
- order-service tạo order từ cart.
- payment-service xử lý thanh toán VNPay hoặc COD.
- shipping-service xử lý vận chuyển.
- Toàn hệ thống dùng chung JWT do user-service cấp.
- shipping-service không có bảng User riêng.
- shipping-service lấy user_id, email, role từ JWT.
- shipping-service không tạo order.
- shipping-service không xử lý payment.
- shipping-service chỉ tạo shipment cho order đã có.

Luồng nghiệp vụ:

1. User checkout tạo order ở order-service.
2. Nếu payment_method = COD:
   - tạo shipping ngay sau khi order được tạo.
3. Nếu payment_method = VNPAY:
   - đợi payment-service xác nhận payment SUCCESS.
   - sau đó tạo shipping.
4. shipping-service lưu thông tin vận chuyển snapshot.
5. Admin/staff cập nhật trạng thái vận chuyển.

Lưu ý:

- Nếu order-service hiện tại chưa có shipping address, hãy cho shipping-service nhận shipping address từ frontend khi tạo shipment.
- Không thêm shipping fields vào order-service.
- Không thêm payment fields vào order-service.
- shipping-service lưu snapshot địa chỉ giao hàng tại thời điểm tạo shipment.

Yêu cầu model:

1. ShippingStatus enum:

- PENDING
- PREPARING
- SHIPPING
- DELIVERED
- FAILED
- CANCELLED

Ý nghĩa:

- PENDING: shipment vừa tạo.
- PREPARING: đang chuẩn bị hàng.
- SHIPPING: đang giao.
- DELIVERED: đã giao thành công.
- FAILED: giao thất bại.
- CANCELLED: hủy giao hàng.

2. ShippingProvider enum:

- INTERNAL
- GHN
- GHTK
- VIETTEL_POST
- OTHER

Bản đầu dùng INTERNAL làm mặc định.

3. Shipment

Fields:

- user_id: IntegerField
- order_id: IntegerField unique=True
- status: CharField choices ShippingStatus default PENDING
- provider: CharField choices ShippingProvider default INTERNAL
- tracking_code: CharField max_length=100 blank=True null=True
- shipping_fee: DecimalField max_digits=12 decimal_places=2 default=0

Shipping address snapshot:

- receiver_name: CharField max_length=255
- receiver_phone: CharField max_length=20
- house_number: CharField max_length=255
- ward: CharField max_length=100
- province: CharField max_length=100

Optional:

- note: TextField blank=True null=True
- estimated_delivery_date: DateField blank=True null=True
- delivered_at: DateTimeField blank=True null=True

Timestamps:

- created_at
- updated_at

Yêu cầu:

- Mỗi order chỉ có một Shipment.
- Không ForeignKey sang Order vì order nằm ở order-service.
- order_id unique.
- shipping address là snapshot, không tự động thay đổi nếu user sửa address sau đó.

Authentication:

Tạo file:
shipping/authentication.py

Implement JWTUserAuthentication:

- Kế thừa BaseAuthentication.
- Đọc Authorization: Bearer <token>.
- Nếu không có Authorization header thì return None.
- Nếu sai format thì raise AuthenticationFailed.
- Validate bằng SimpleJWT AccessToken.
- Dùng JWT_SIGNING_KEY từ env.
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
shipping/permissions.py

Có:

- IsAuthenticatedUser
- IsAdminOrStaff
- IsOwnerOrAdminStaff
- HasInternalApiKey

Logic:

- CUSTOMER chỉ xem shipment của mình.
- ADMIN/STAFF xem được tất cả shipment.
- Tạo shipment có thể cho authenticated user tạo cho order của mình.
- Internal API dùng X-Internal-Api-Key để payment-service hoặc order-service gọi.
- Update status chỉ ADMIN/STAFF hoặc internal API.

Order client:

Tạo file:
shipping/order_client.py

Functions:

1. get_order(order_id, access_token=None)

- Gọi:
  GET {ORDER_SERVICE_BASE_URL}/api/orders/{order_id}
- Nếu có access_token thì gửi Authorization Bearer token.
- Nếu order-service trả 404 thì raise ValidationError("Order not found").
- Nếu lỗi khác thì raise ValidationError("Cannot fetch order detail").
- Trả order dict.

Yêu cầu:

- order response có ít nhất:
  - id
  - user_id
  - status
  - total_amount
  - total_items

Payment client optional:

Tạo file:
shipping/payment_client.py nếu cần.

Bản đầu không bắt buộc gọi payment-service.
Với COD, frontend hoặc order-service gọi shipping-service tạo shipment ngay.
Với VNPAY, payment-service sau khi payment SUCCESS gọi internal API của shipping-service để tạo shipment.

Service layer:

Tạo file:
shipping/services.py

Functions:

1. get_access_token_from_request(request)

- Lấy raw access token từ Authorization Bearer header.

2. create_shipment_for_order(user, order_id, shipping_data, access_token=None, allow_internal=False)

- Nếu order đã có shipment thì trả shipment hiện tại hoặc raise ValidationError("Shipment already exists"). Chọn cách trả shipment hiện tại.
- Gọi order-service lấy order detail.
- Nếu không phải internal:
  - kiểm tra order.user_id == user.id, trừ ADMIN/STAFF.
- Validate order chưa CANCELLED.
- Tạo Shipment:
  - user_id từ order.user_id
  - order_id
  - status=PENDING
  - provider mặc định INTERNAL
  - shipping_fee từ shipping_data nếu có, default 0
  - tracking_code nếu có, optional
  - receiver_name
  - receiver_phone
  - house_number
  - ward
  - province
  - note
- Trả shipment.

3. update_shipment_status(shipment, status)

- Validate status hợp lệ.
- Validate transition đơn giản:
  - PENDING -> PREPARING hoặc CANCELLED
  - PREPARING -> SHIPPING hoặc CANCELLED
  - SHIPPING -> DELIVERED hoặc FAILED
  - FAILED -> SHIPPING hoặc CANCELLED
  - DELIVERED không đổi nữa
  - CANCELLED không đổi nữa
- Nếu status=DELIVERED thì set delivered_at=timezone.now().
- Lưu và trả shipment.

Serializers:

Tạo file:
shipping/serializers.py

1. ShipmentSerializer
   Fields:

- id
- user_id
- order_id
- status
- provider
- tracking_code
- shipping_fee
- receiver_name
- receiver_phone
- house_number
- ward
- province
- note
- estimated_delivery_date
- delivered_at
- created_at
- updated_at

2. CreateShipmentSerializer
   Fields:

- order_id
- receiver_name
- receiver_phone
- house_number
- ward
- province
- shipping_fee optional
- provider optional
- tracking_code optional
- note optional
- estimated_delivery_date optional

Validate:

- order_id > 0.
- receiver fields required.
- shipping_fee >= 0.

3. InternalCreateShipmentSerializer
   Fields giống CreateShipmentSerializer.
   Dùng cho internal API.

4. UpdateShipmentStatusSerializer
   Fields:

- status

Validate:

- status thuộc ShippingStatus.

Views:

Tạo file:
shipping/views.py

1. CreateShipmentView

Endpoint:
POST /api/shipping/shipments

Yêu cầu:

- Cần authentication.
- Dùng khi frontend muốn tạo shipment sau COD hoặc user action.
- Body:
  {
  "order_id": 1,
  "receiver_name": "Nguyen Van A",
  "receiver_phone": "0987654321",
  "house_number": "12 Nguyen Trai",
  "ward": "Loc Tho",
  "province": "Khanh Hoa",
  "note": "Giao giờ hành chính"
  }
- Gọi create_shipment_for_order.
- Trả ShipmentSerializer.

2. InternalCreateShipmentView

Endpoint:
POST /api/shipping/internal/shipments

Yêu cầu:

- Dùng HasInternalApiKey.
- Dùng cho payment-service gọi sau VNPAY SUCCESS hoặc order-service gọi sau COD.
- Body giống CreateShipmentSerializer, thêm user_id optional nếu cần.
- Vẫn nên gọi order-service để lấy user_id theo order_id, không tin user_id từ request body.
- Nếu shipment đã tồn tại thì trả shipment hiện tại.
- Trả ShipmentSerializer.

3. ShipmentListView

Endpoint:
GET /api/shipping/shipments

Yêu cầu:

- Cần authentication.
- CUSTOMER chỉ xem shipment của mình.
- ADMIN/STAFF xem tất cả.
- Filter:
  - ?status=PENDING
  - ?order_id=1

4. ShipmentDetailView

Endpoint:
GET /api/shipping/shipments/<id>

Yêu cầu:

- Cần authentication.
- CUSTOMER chỉ xem shipment của mình.
- ADMIN/STAFF xem tất cả.
- Nếu không có quyền thì trả 404.

5. UpdateShipmentStatusView

Endpoint:
PATCH /api/shipping/shipments/<id>/status

Yêu cầu:

- Chỉ ADMIN/STAFF.
- Body:
  {
  "status": "SHIPPING"
  }
- Gọi update_shipment_status.
- Trả ShipmentSerializer.

6. CancelShipmentView

Endpoint:
POST /api/shipping/shipments/<id>/cancel

Yêu cầu:

- CUSTOMER được cancel shipment của mình nếu status=PENDING.
- ADMIN/STAFF được cancel nếu chưa DELIVERED/CANCELLED.
- Set status=CANCELLED.
- Trả ShipmentSerializer.

URLs không trailing slash:

Tạo shipping/urls.py:

urlpatterns:

- path("shipping/shipments", CreateShipmentView.as_view())
- path("shipping/shipments/list", ShipmentListView.as_view())
- path("shipping/shipments/<int:pk>", ShipmentDetailView.as_view())
- path("shipping/shipments/<int:pk>/status", UpdateShipmentStatusView.as_view())
- path("shipping/shipments/<int:pk>/cancel", CancelShipmentView.as_view())
- path("shipping/internal/shipments", InternalCreateShipmentView.as_view())

Lưu ý:

- Nếu muốn ít API hơn và tránh /list hơi xấu, có thể dùng cùng path:
  - GET /api/shipping/shipments -> list
  - POST /api/shipping/shipments -> create
    bằng một APIView có get/post.
- Ưu tiên cách ít API:
  path("shipping/shipments", ShipmentListCreateView.as_view())

Vậy endpoint chính nên là:

- GET /api/shipping/shipments
- POST /api/shipping/shipments
- GET /api/shipping/shipments/<id>
- PATCH /api/shipping/shipments/<id>/status
- POST /api/shipping/shipments/<id>/cancel
- POST /api/shipping/internal/shipments

Settings:

Cập nhật config/settings.py:

- Thêm "shipping" vào INSTALLED_APPS.
- REST_FRAMEWORK dùng shipping.authentication.JWTUserAuthentication.
- SIMPLE_JWT SIGNING_KEY đọc từ JWT_SIGNING_KEY.
- ORDER_SERVICE_BASE_URL đọc từ env.
- INTERNAL_API_KEY đọc từ env.

.env local:
JWT_SIGNING_KEY=dev-jwt-secret-key
ORDER_SERVICE_BASE_URL=http://localhost:8004
INTERNAL_API_KEY=dev-internal-key

.env Docker:
JWT_SIGNING_KEY=dev-jwt-secret-key
ORDER_SERVICE_BASE_URL=http://order-service:8000
INTERNAL_API_KEY=dev-internal-key

Admin:

Tạo shipping/admin.py:

- Register Shipment.
- list_display:
  - id
  - order_id
  - user_id
  - status
  - provider
  - tracking_code
  - shipping_fee
  - receiver_name
  - receiver_phone
  - created_at
  - delivered_at
- search_fields:
  - order_id
  - user_id
  - tracking_code
  - receiver_name
  - receiver_phone
- list_filter:
  - status
  - provider
  - created_at

Tích hợp COD:

Yêu cầu thêm hướng dẫn tích hợp với order-service/payment flow:

1. Nếu payment method là COD:

- Sau khi order-service checkout tạo order thành công, gọi shipping-service internal API:
  POST {SHIPPING_SERVICE_BASE_URL}/api/shipping/internal/shipments
  Header:
  X-Internal-Api-Key: dev-internal-key
  Body:
  {
  "order_id": order.id,
  "receiver_name": "...",
  "receiver_phone": "...",
  "house_number": "...",
  "ward": "...",
  "province": "...",
  "note": "..."
  }
- Nếu shipping-service lỗi, không rollback order trong bản đầu; log warning hoặc trả warning.

2. Nếu payment method là VNPAY:

- Không tạo shipment ngay khi checkout.
- Sau khi payment-service nhận VNPay IPN SUCCESS, payment-service gọi shipping-service internal API để tạo shipment.
- Vì payment-service cần shipping address để tạo shipment, có 2 lựa chọn:
  a. Frontend gửi shipping_data khi tạo payment và payment-service lưu tạm metadata.
  b. order-service lưu shipping address snapshot.
- Nhưng hiện order-service không lưu shipping.
- Để đơn giản cho bản đầu, nếu VNPAY thì frontend gọi shipping-service sau khi payment success return.
- Hoặc payment-service có thể gọi shipping-service nếu có đủ shipping_data trong request tạo payment.
- Hãy trình bày rõ hai cách, nhưng code shipping-service chỉ cần expose internal API để service khác gọi.

Yêu cầu prompt/code:

- Code chạy được, không pseudo-code.
- Không xử lý payment trong shipping-service.
- Không xử lý order creation trong shipping-service.
- Không ForeignKey đến Order/User.
- Shipment lưu snapshot địa chỉ giao hàng.
- COD thì tạo shipping ngay sau khi order tạo thành công.
- VNPAY thì tạo shipping sau khi payment success.
- Giữ API ít và rõ.

Files cần sinh:

- shipping/models.py
- shipping/serializers.py
- shipping/views.py
- shipping/urls.py
- shipping/authentication.py
- shipping/permissions.py
- shipping/order_client.py
- shipping/services.py
- shipping/admin.py
- config/settings.py phần cần thêm
- config/urls.py phần cần thêm
- requirements.txt nếu cần

Test flow COD:

1. Login user-service lấy accessToken.
2. Add product vào cart.
3. Checkout tạo order.
4. Gọi POST /api/shipping/shipments hoặc internal API để tạo shipment.
5. GET /api/shipping/shipments.
6. PATCH /api/shipping/shipments/<id>/status.

Test flow VNPAY:

1. Checkout tạo order.
2. Tạo payment VNPay.
3. Payment success.
4. Tạo shipment sau payment success.
