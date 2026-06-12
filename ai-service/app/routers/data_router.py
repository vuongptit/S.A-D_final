from fastapi import APIRouter

from app.services.behavior_generator_service import generate_user_behavior_dataset
from app.services.product_data_service import fetch_and_save_products, load_products
from app.services.session_generator_service import generate_session_shopping_dataset
from app.services.user_data_service import generate_and_save_users, load_users

router = APIRouter(prefix="/api/data", tags=["data"])


@router.get("/products")
def products():
    return load_products()


@router.get("/users")
def users():
    return load_users()


@router.post("/fetch-products")
def fetch_products(limit: int = 120):
    return {"status": "ok", "products": fetch_and_save_products(limit)}


@router.post("/generate-users")
def generate_users(count: int = 500):
    return {"status": "ok", "users": generate_and_save_users(count)}


@router.post("/generate/user-behavior")
def generate_user_behavior(event_count: int = 50000):
    return {"status": "ok", **generate_user_behavior_dataset(event_count)}


@router.post("/generate/session-shopping")
def generate_session_shopping(session_count: int = 10000):
    return {"status": "ok", **generate_session_shopping_dataset(session_count)}
