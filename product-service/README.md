# Django Microservice Template

Template tối giản để bootstrap nhanh một Django microservice.

Template này phù hợp cho các service nhỏ, độc lập, expose REST API, có thể chạy local hoặc bằng Docker.

## Tech stack

- Python 3.12
- Django
- Django REST Framework
- django-environ
- Gunicorn
- Docker
- Docker Compose

## Cấu trúc project

```txt
.
├── app/
│   ├── migrations/
│   ├── urls.py
│   └── views.py
├── config/
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── .env.example
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── init-service.sh
├── init-service.ps1
├── manage.py
├── README.md
└── requirements.txt
```

## Tạo service mới từ template

Clone template:

```bash
git clone https://github.com/your-name/django-ms-template.git order-service
cd order-service
```

Khởi tạo service mới:

```bash
./init-service.sh order-service 8001
```

Trong đó:

```txt
order-service: tên service mới
8001: port expose ra ngoài máy host
```

Sau khi chạy script, project sẽ tự động:

```txt
- tạo file .env từ .env.example
- đổi tên service trong docker-compose.yml
- đổi container_name
- đổi port expose
- đổi tên service trong API health check
- xóa lịch sử git cũ
- khởi tạo git repo mới
```

Health check sau khi chạy sẽ là:

```txt
http://localhost:8001/api/health
```

## Dùng trên Windows PowerShell

Nếu dùng Windows PowerShell:

```powershell
.\init-service.ps1 order-service 8001
```

Nếu bị chặn quyền chạy script, chạy lệnh sau:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Sau đó chạy lại:

```powershell
.\init-service.ps1 order-service 8001
```

## Chạy local không dùng Docker

Tạo virtual environment:

```bash
python -m venv venv
```

Kích hoạt virtual environment.

Windows:

```bash
venv\Scripts\activate
```

Linux/Mac:

```bash
source venv/bin/activate
```

Cài dependencies:

```bash
pip install -r requirements.txt
```

Tạo file `.env`:

```bash
cp .env.example .env
```

Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Chạy migrate:

```bash
python manage.py migrate
```

Chạy server:

```bash
python manage.py runserver
```

Mặc định service chạy tại:

```txt
http://localhost:8000
```

Health check:

```txt
http://localhost:8000/api/health
```

## Chạy bằng Docker

Tạo file `.env` nếu chưa có:

```bash
cp .env.example .env
```

Build và chạy container:

```bash
docker compose up --build
```

Chạy dưới nền:

```bash
docker compose up -d --build
```

Dừng service:

```bash
docker compose down
```

Xem log:

```bash
docker compose logs -f
```

## API mặc định

### Health check

```http
GET /api/health
```

Response:

```json
{
  "status": "ok",
  "service": "django-microservice"
}
```

Sau khi chạy `init-service.sh`, trường `service` sẽ được đổi theo tên service mới.

Ví dụ:

```json
{
  "status": "ok",
  "service": "order-service"
}
```

## Biến môi trường

File `.env.example`:

```env
SECRET_KEY=change-me
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1,0.0.0.0

DATABASE_URL=postgres://user:userpassword@product-db:5432/product_db
INTERNAL_API_KEY=dev-internal-key
```

Ý nghĩa:

| Biến            | Ý nghĩa                           |
| --------------- | --------------------------------- |
| `SECRET_KEY`    | Secret key của Django             |
| `DEBUG`         | Bật/tắt debug mode                |
| `ALLOWED_HOSTS` | Danh sách host được phép truy cập |
| `DATABASE_URL`  | Cấu hình database                 |

## Dùng PostgreSQL

Cài thêm driver:

```bash
pip install psycopg2-binary
pip freeze > requirements.txt
```

Cập nhật `.env`:

```env
DATABASE_URL=postgres://user:userpassword@product-db:5432/product_db
```

Nếu dùng PostgreSQL trong Docker Compose, có thể thêm service `db`:

```yaml
services:
  order-service:
    build: .
    container_name: order-service
    ports:
      - "8001:8000"
    env_file:
      - .env
    depends_on:
      - db
    restart: unless-stopped

  db:
    image: postgres:16
    container_name: order-service-db
    environment:
      POSTGRES_DB: order_service
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: postgres
    ports:
      - "5432:5432"
    volumes:
      - order_service_pg_data:/var/lib/postgresql/data

volumes:
  order_service_pg_data:
```

Khi đó `.env` dùng:

```env
DATABASE_URL=postgres://user:userpassword@product-db:5432/product_db
```

## Thêm API mới

Tạo view trong `app/views.py`:

```python
from rest_framework.decorators import api_view
from rest_framework.response import Response


@api_view(["GET"])
def hello(request):
    return Response({
        "message": "Hello from Django microservice"
    })
```

Thêm route trong `app/urls.py`:

```python
from django.urls import path
from .views import health_check, hello

urlpatterns = [
    path("health", health_check),
    path("hello", hello),
]
```

Gọi API:

```txt
GET /api/hello
```

## Tạo app mới

Nếu service lớn hơn, có thể tách thêm app:

```bash
python manage.py startapp orders
```

Thêm vào `INSTALLED_APPS` trong `config/settings.py`:

```python
INSTALLED_APPS = [
    ...
    "orders",
]
```

## Tạo superuser

```bash
python manage.py createsuperuser
```

Admin URL:

```txt
http://localhost:8000/admin/
```

## Migrate database

Tạo migration:

```bash
python manage.py makemigrations
```

Chạy migration:

```bash
python manage.py migrate
```

## Collect static files

Khi deploy production:

```bash
python manage.py collectstatic --noinput
```

## Quy trình khuyến nghị khi tạo service mới

```bash
git clone https://github.com/your-name/django-ms-template.git payment-service
cd payment-service

./init-service.sh payment-service 8002

docker compose up --build
```

Sau đó kiểm tra:

```txt
http://localhost:8002/api/health
```

## Lưu ý

Template này cố tình tối giản, chưa tích hợp sẵn:

```txt
- JWT authentication
- Swagger/OpenAPI
- Celery
- Redis
- Nginx
- CI/CD
- Kubernetes
```

Các thành phần này nên được thêm sau khi service thật sự cần, tránh làm template ban đầu quá nặng.

## Gợi ý mở rộng

Có thể cài thêm Swagger/OpenAPI bằng `drf-spectacular`:

```bash
pip install drf-spectacular
pip freeze > requirements.txt
```

Có thể thêm JWT bằng:

```bash
pip install djangorestframework-simplejwt
pip freeze > requirements.txt
```

Có thể thêm CORS bằng:

```bash
pip install django-cors-headers
pip freeze > requirements.txt
```

## License

MIT
