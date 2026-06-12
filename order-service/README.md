# Order Service

Microservice quản lý đơn hàng cho hệ thống e-commerce Django.

## Cổng

- order-service chạy ở http://localhost:8004

## API Endpoints

| Method | Endpoint | Mô tả |
|--------|----------|-------|
| POST | /api/orders/checkout | Tạo đơn hàng từ giỏ hàng |
| GET | /api/orders | Danh sách đơn hàng |
| GET | /api/orders/{id} | Chi tiết đơn hàng |
| PATCH | /api/orders/{id}/status | Cập nhật trạng thái (Admin/Staff) |
| POST | /api/orders/{id}/cancel | Hủy đơn hàng |

## Order Status Flow

```
PENDING -> CONFIRMED -> PROCESSING -> COMPLETED
   |          |              |
   v          v              v
CANCELLED  CANCELLED     CANCELLED
```

## Cài đặt

```bash
# Tạo virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
.\venv\Scripts\activate   # Windows

# Cài đặt dependencies
pip install -r requirements.txt

# Chạy migrations
python manage.py migrate

# Chạy server
python manage.py runserver 8004
```

## Docker

```bash
docker-compose up -d
```

## Lưu ý

- Order-service KHÔNG xử lý payment
- Order-service KHÔNG xử lý shipping
- OrderItem lưu snapshot sản phẩm tại thời điểm checkout
