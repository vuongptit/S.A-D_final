# Huong dan test Order Service

## Yeu cau

Can chay cac service sau truoc khi test:
- user-service: http://localhost:8001
- product-service: http://localhost:8002
- cart-service: http://localhost:8003
- order-service: http://localhost:8004

## Cach 1: Chay tung service

Mo 4 terminal rieng biet:

```bash
# Terminal 1 - user-service
cd user-service
python manage.py migrate
python manage.py runserver 8001

# Terminal 2 - product-service
cd product-service
python manage.py migrate
python manage.py runserver 8002

# Terminal 3 - cart-service
cd cart-service
python manage.py migrate
python manage.py runserver 8003

# Terminal 4 - order-service
cd order-service
python manage.py migrate
python manage.py runserver 8004
```

## Cach 2: Chay tat ca services (Windows PowerShell)

```powershell
# Chay tu thu muc goc project
.\run_services.ps1
```

## Cach 3: Chay tat ca services (Linux/Mac)

```bash
chmod +x run_services.sh
./run_services.sh
```

## Chay test

```bash
cd order-service
python test_api.py
```

## Test flow

1. Health check - Kiem tra cac service dang chay
2. Register Customer - Dang ky customer moi
3. Login Customer - Lay JWT token
4. Login Admin - Lay admin token (can de tao product)
5. Create Category - Tao category cho product
6. Create Product - Tao san pham test
7. Add to Cart - Them san pham vao gio hang
8. Get Cart - Xem gio hang
9. Checkout - Tao don hang tu gio hang
10. Get Orders List - Xem danh sach don hang
11. Get Order Detail - Xem chi tiet don hang
12. Update Order Status - Cap nhat trang thai (Admin)
13. Cancel Order - Huy don hang

## API Endpoints Order Service

| Method | Endpoint | Mo ta |
|--------|----------|-------|
| POST | /api/orders/checkout | Tao don hang tu gio hang |
| GET | /api/orders | Danh sach don hang |
| GET | /api/orders/{id} | Chi tiet don hang |
| PATCH | /api/orders/{id}/status | Cap nhat trang thai (Admin/Staff) |
| POST | /api/orders/{id}/cancel | Huy don hang |

## Order Status Flow

```
PENDING -> CONFIRMED -> PROCESSING -> COMPLETED
   |          |              |
   v          v              v
CANCELLED  CANCELLED     CANCELLED
```

## Luu y

- CUSTOMER chi huy duoc don PENDING
- ADMIN/STAFF huy duoc don truoc COMPLETED
- OrderItem luu snapshot san pham tai thoi diem checkout
