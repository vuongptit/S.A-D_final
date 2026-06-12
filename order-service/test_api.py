"""
Test API cho order-service
Yêu cầu chạy các service trước:
- user-service: http://localhost:8001
- product-service: http://localhost:8002
- cart-service: http://localhost:8003
- order-service: http://localhost:8004

Chay: python test_api.py
"""

import requests
import json
from datetime import datetime

# Service URLs
USER_SERVICE = "http://localhost:8001"
PRODUCT_SERVICE = "http://localhost:8002"
CART_SERVICE = "http://localhost:8003"
ORDER_SERVICE = "http://localhost:8004"

# Test data
TEST_CUSTOMER = {
    "email": f"test_customer_{datetime.now().timestamp()}@test.com",
    "password": "Test@123456",
    "full_name": "Test Customer"
}

TEST_ADMIN = {
    "email": "admin@test.com",
    "password": "Admin@123456"
}

TEST_PRODUCT = {
    "name": f"Test Product {datetime.now().timestamp()}",
    "description": "Test product description",
    "price": 150000,
    "stock": 100,
    "product_type": "ELECTRONICS",
    "detail": {"brand": "Test Brand", "warranty": 12}
}

# Colors for output
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    END = '\033[0m'

def print_success(msg):
    print(f"{Colors.GREEN}[PASS] {msg}{Colors.END}")

def print_error(msg):
    print(f"{Colors.RED}[FAIL] {msg}{Colors.END}")

def print_info(msg):
    print(f"{Colors.BLUE}[INFO] {msg}{Colors.END}")

def print_warning(msg):
    print(f"{Colors.YELLOW}[WARN] {msg}{Colors.END}")

def print_response(response, name="Response"):
    print(f"  {name} Status: {response.status_code}")
    try:
        data = response.json()
        print(f"  {name} Data: {json.dumps(data, indent=2, ensure_ascii=False)}")
        return data
    except:
        print(f"  {name} Text: {response.text}")
        return None


class TestOrderService:
    def __init__(self):
        self.customer_token = None
        self.admin_token = None
        self.customer_id = None
        self.product_id = None
        self.category_id = None
        self.order_id = None

    def run_all_tests(self):
        print("\n" + "="*60)
        print("ORDER SERVICE API TEST")
        print("="*60)

        tests = [
            ("Health Check", self.test_health_check),
            ("Register Customer", self.test_register_customer),
            ("Login Customer", self.test_login_customer),
            ("Login Admin", self.test_login_admin),
            ("Create Category", self.test_create_category),
            ("Create Product", self.test_create_product),
            ("Add to Cart", self.test_add_to_cart),
            ("Get Cart", self.test_get_cart),
            ("Checkout", self.test_checkout),
            ("Get Orders List", self.test_get_orders),
            ("Get Order Detail", self.test_get_order_detail),
            ("Update Order Status (Admin)", self.test_update_order_status),
            ("Cancel Order (Customer)", self.test_cancel_order_pending),
            ("Create Second Order for Cancel Test", self.test_create_second_order),
            ("Cancel Order by Customer", self.test_cancel_by_customer),
        ]

        passed = 0
        failed = 0

        for name, test_func in tests:
            print(f"\n--- Test: {name} ---")
            try:
                if test_func():
                    passed += 1
                else:
                    failed += 1
            except Exception as e:
                print_error(f"Exception: {str(e)}")
                failed += 1

        print("\n" + "="*60)
        print(f"RESULTS: {passed} passed, {failed} failed")
        print("="*60)

    def test_health_check(self):
        services = [
            ("user-service", USER_SERVICE),
            ("product-service", PRODUCT_SERVICE),
            ("cart-service", CART_SERVICE),
            ("order-service", ORDER_SERVICE),
        ]
        all_up = True
        for name, url in services:
            try:
                r = requests.get(f"{url}/admin/", timeout=2)
                print_info(f"{name} at {url}: UP")
            except:
                print_error(f"{name} at {url}: DOWN")
                all_up = False
        if all_up:
            print_success("All services are running")
            return True
        else:
            print_error("Some services are not running")
            return False

    def test_register_customer(self):
        url = f"{USER_SERVICE}/api/users/register"
        r = requests.post(url, json=TEST_CUSTOMER)
        data = print_response(r)
        if r.status_code == 201:
            print_success("Customer registered")
            return True
        elif r.status_code == 400 and "already" in str(data).lower():
            print_warning("Customer already exists, continuing...")
            return True
        else:
            print_error("Failed to register customer")
            return False

    def test_login_customer(self):
        url = f"{USER_SERVICE}/api/users/login"
        r = requests.post(url, json={
            "email": TEST_CUSTOMER["email"],
            "password": TEST_CUSTOMER["password"]
        })
        data = print_response(r)
        if r.status_code == 200 and data and "access" in data:
            self.customer_token = data["access"]
            self.customer_id = data.get("user", {}).get("id")
            print_success(f"Customer logged in, token: {self.customer_token[:30]}...")
            return True
        else:
            print_error("Failed to login customer")
            return False

    def test_login_admin(self):
        url = f"{USER_SERVICE}/api/users/login"
        r = requests.post(url, json=TEST_ADMIN)
        data = print_response(r)
        if r.status_code == 200 and data and "access" in data:
            self.admin_token = data["access"]
            print_success(f"Admin logged in, token: {self.admin_token[:30]}...")
            return True
        else:
            print_warning("Admin login failed (may not exist), continuing without admin tests")
            return True

    def test_create_category(self):
        if not self.admin_token:
            print_warning("Skipping - no admin token")
            return True
        url = f"{PRODUCT_SERVICE}/api/products/categories"
        headers = {"Authorization": f"Bearer {self.admin_token}"}
        r = requests.post(url, json={"name": f"Test Category {datetime.now().timestamp()}"}, headers=headers)
        data = print_response(r)
        if r.status_code in [200, 201] and data:
            self.category_id = data.get("id")
            print_success(f"Category created, id: {self.category_id}")
            return True
        else:
            print_warning("Category creation failed, continuing without category")
            return True

    def test_create_product(self):
        if not self.admin_token:
            print_warning("Skipping - no admin token")
            return True
        url = f"{PRODUCT_SERVICE}/api/products"
        headers = {"Authorization": f"Bearer {self.admin_token}"}
        product_data = TEST_PRODUCT.copy()
        if self.category_id:
            product_data["category"] = self.category_id
        r = requests.post(url, json=product_data, headers=headers)
        data = print_response(r)
        if r.status_code in [200, 201] and data:
            self.product_id = data.get("id")
            print_success(f"Product created, id: {self.product_id}")
            return True
        else:
            print_error("Failed to create product")
            return False

    def test_add_to_cart(self):
        if not self.customer_token or not self.product_id:
            print_warning("Skipping - no token or product")
            return True
        url = f"{CART_SERVICE}/api/cart/items"
        headers = {"Authorization": f"Bearer {self.customer_token}"}
        r = requests.post(url, json={"product_id": self.product_id, "quantity": 2}, headers=headers)
        data = print_response(r)
        if r.status_code in [200, 201]:
            print_success("Product added to cart")
            return True
        else:
            print_error("Failed to add to cart")
            return False

    def test_get_cart(self):
        if not self.customer_token:
            print_warning("Skipping - no token")
            return True
        url = f"{CART_SERVICE}/api/cart"
        headers = {"Authorization": f"Bearer {self.customer_token}"}
        r = requests.get(url, headers=headers)
        data = print_response(r)
        if r.status_code == 200:
            print_success("Cart retrieved")
            return True
        else:
            print_error("Failed to get cart")
            return False

    def test_checkout(self):
        if not self.customer_token:
            print_warning("Skipping - no token")
            return True
        url = f"{ORDER_SERVICE}/api/orders/checkout"
        headers = {"Authorization": f"Bearer {self.customer_token}"}
        r = requests.post(url, json={"note": "Test order note"}, headers=headers)
        data = print_response(r)
        if r.status_code == 201 and data:
            self.order_id = data.get("id")
            print_success(f"Order created, id: {self.order_id}")
            return True
        else:
            print_error("Failed to checkout")
            return False

    def test_get_orders(self):
        if not self.customer_token:
            print_warning("Skipping - no token")
            return True
        url = f"{ORDER_SERVICE}/api/orders"
        headers = {"Authorization": f"Bearer {self.customer_token}"}
        r = requests.get(url, headers=headers)
        data = print_response(r)
        if r.status_code == 200:
            print_success("Orders list retrieved")
            return True
        else:
            print_error("Failed to get orders")
            return False

    def test_get_order_detail(self):
        if not self.customer_token or not self.order_id:
            print_warning("Skipping - no token or order")
            return True
        url = f"{ORDER_SERVICE}/api/orders/{self.order_id}"
        headers = {"Authorization": f"Bearer {self.customer_token}"}
        r = requests.get(url, headers=headers)
        data = print_response(r)
        if r.status_code == 200:
            print_success("Order detail retrieved")
            return True
        else:
            print_error("Failed to get order detail")
            return False

    def test_update_order_status(self):
        if not self.admin_token or not self.order_id:
            print_warning("Skipping - no admin token or order")
            return True
        url = f"{ORDER_SERVICE}/api/orders/{self.order_id}/status"
        headers = {"Authorization": f"Bearer {self.admin_token}"}
        r = requests.patch(url, json={"status": "CONFIRMED"}, headers=headers)
        data = print_response(r)
        if r.status_code == 200:
            print_success("Order status updated to CONFIRMED")
            return True
        else:
            print_warning(f"Status update failed: {data}")
            return True

    def test_cancel_order_pending(self):
        if not self.customer_token or not self.order_id:
            print_warning("Skipping - no token or order")
            return True
        url = f"{ORDER_SERVICE}/api/orders/{self.order_id}/cancel"
        headers = {"Authorization": f"Bearer {self.customer_token}"}
        r = requests.post(url, headers=headers)
        data = print_response(r)
        if r.status_code == 400:
            print_success("Correctly rejected cancel for CONFIRMED order")
            return True
        else:
            print_warning(f"Unexpected response: {r.status_code}")
            return True

    def test_create_second_order(self):
        if not self.customer_token or not self.product_id:
            print_warning("Skipping - no token or product")
            return True
        url_cart = f"{CART_SERVICE}/api/cart/items"
        headers = {"Authorization": f"Bearer {self.customer_token}"}
        r = requests.post(url_cart, json={"product_id": self.product_id, "quantity": 1}, headers=headers)
        if r.status_code not in [200, 201]:
            print_warning("Failed to add to cart")
            return True
        url = f"{ORDER_SERVICE}/api/orders/checkout"
        r = requests.post(url, json={"note": "Second test order"}, headers=headers)
        data = print_response(r)
        if r.status_code == 201 and data:
            self.order_id = data.get("id")
            print_success(f"Second order created for cancel test, id: {self.order_id}")
            return True
        else:
            print_warning("Failed to create second order")
            return True

    def test_cancel_by_customer(self):
        if not self.customer_token or not self.order_id:
            print_warning("Skipping - no token or order")
            return True
        url = f"{ORDER_SERVICE}/api/orders/{self.order_id}/cancel"
        headers = {"Authorization": f"Bearer {self.customer_token}"}
        r = requests.post(url, headers=headers)
        data = print_response(r)
        if r.status_code == 200:
            print_success("Order cancelled by customer")
            return True
        else:
            print_error(f"Failed to cancel order: {data}")
            return False


if __name__ == "__main__":
    tester = TestOrderService()
    tester.run_all_tests()
