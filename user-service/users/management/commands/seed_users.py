import json
import random
from datetime import date, timedelta

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction

from users.models import Address, UserProfile


FIRST_NAMES = [
    "An",
    "Bao",
    "Chi",
    "Dung",
    "Giang",
    "Hanh",
    "Khanh",
    "Linh",
    "Minh",
    "Nam",
    "Ngoc",
    "Phuong",
    "Quang",
    "Thao",
    "Trang",
    "Tuan",
    "Vy",
    "Huy",
    "Mai",
    "Son",
]
LAST_NAMES = ["Nguyen", "Tran", "Le", "Pham", "Hoang", "Phan", "Vu", "Dang", "Bui", "Do"]
PROVINCES = ["Ha Noi", "Ho Chi Minh", "Da Nang", "Can Tho", "Hai Phong", "Binh Duong", "Dong Nai", "Hue"]
DISTRICTS = ["District 1", "District 3", "Cau Giay", "Thanh Xuan", "Hai Chau", "Ninh Kieu", "Thu Duc", "Long Bien"]

PERSONAS = {
    "tech_enthusiast": {"categories": ["electronics"], "brands": ["Apple", "Samsung", "Sony", "ASUS"], "income": "upper_middle", "sensitivity": "medium"},
    "book_reader": {"categories": ["book"], "brands": ["O'Reilly Media", "Prentice Hall", "No Starch Press"], "income": "middle", "sensitivity": "medium"},
    "fashion_lover": {"categories": ["fashion"], "brands": ["Nike", "Adidas", "Levi's", "Zara"], "income": "middle", "sensitivity": "medium"},
    "budget_hunter": {"categories": ["electronics", "book", "fashion"], "brands": ["Xiaomi", "Uniqlo", "Muji"], "income": "low", "sensitivity": "high"},
    "premium_buyer": {"categories": ["electronics", "fashion"], "brands": ["Apple", "Dyson", "Coach", "Sony"], "income": "high", "sensitivity": "low"},
    "researcher": {"categories": ["book", "electronics"], "brands": ["O'Reilly Media", "Lenovo", "Canon"], "income": "upper_middle", "sensitivity": "medium"},
    "gift_buyer": {"categories": ["fashion", "book", "electronics"], "brands": ["Bose", "Ray-Ban", "Avery"], "income": "middle", "sensitivity": "medium"},
}


class Command(BaseCommand):
    help = "Seed admin, staff, and production-like customer users for AI behavior generation."

    def add_arguments(self, parser):
        parser.add_argument("--customers", type=int, default=1000)
        parser.add_argument("--seed", type=int, default=42)
        parser.add_argument("--reset-customers", action="store_true", help="Remove generated customers before seeding.")

    @transaction.atomic
    def handle(self, *args, **options):
        random.seed(options["seed"])
        user_model = get_user_model()
        self._ensure_system_user(user_model, "admin@example.com", "System Admin", "ADMIN", True, True, "Admin@123456")
        self._ensure_system_user(user_model, "staff@example.com", "Staff User", "STAFF", True, False, "Staff@123456")

        if options["reset_customers"]:
            user_model.objects.filter(role="CUSTOMER").delete()

        created = updated = 0
        for idx in range(1, options["customers"] + 1):
            was_created = self._upsert_customer(user_model, idx)
            created += int(was_created)
            updated += int(not was_created)

        self.stdout.write(self.style.SUCCESS(f"Seeded customers: {created} created, {updated} updated."))

    def _ensure_system_user(self, user_model, email, full_name, role, is_staff, is_superuser, password):
        user = user_model.objects.filter(email=email).first()
        if user is None:
            user = user_model(email=email, full_name=full_name)
            user.set_password(password)
        user.role = role
        user.is_staff = is_staff
        user.is_superuser = is_superuser
        user.is_active = True
        user.save()
        UserProfile.objects.get_or_create(user=user)

    def _upsert_customer(self, user_model, idx):
        persona_name = random.choice(list(PERSONAS))
        persona = PERSONAS[persona_name]
        first = random.choice(FIRST_NAMES)
        last = random.choice(LAST_NAMES)
        full_name = f"{last} {first}"
        email = f"customer{idx:04d}@shop.test"
        phone = f"09{random.randint(10000000, 99999999)}"
        user = user_model.objects.filter(email=email).first()
        created = user is None
        if user is None:
            user = user_model(email=email)
            user.set_password("Customer@123456")
        user.full_name = full_name
        user.phone = phone
        user.role = "CUSTOMER"
        user.is_staff = False
        user.is_superuser = False
        user.is_active = True
        user.avatar_url = f"https://i.pravatar.cc/256?u={email}"
        user.save()

        profile, _ = UserProfile.objects.get_or_create(user=user)
        profile.gender = random.choice(["MALE", "FEMALE", "OTHER"])
        profile.date_of_birth = date.today() - timedelta(days=random.randint(18 * 365, 60 * 365))
        profile.bio = json.dumps(
            {
                "shopping_persona": persona_name,
                "income_level": persona["income"],
                "price_sensitivity": persona["sensitivity"],
                "preferred_categories": persona["categories"],
                "preferred_brands": random.sample(persona["brands"], k=min(len(persona["brands"]), random.randint(1, 3))),
            },
            ensure_ascii=False,
        )
        profile.save()

        Address.objects.update_or_create(
            user=user,
            is_default=True,
            defaults={
                "receiver_name": full_name,
                "phone": phone,
                "house_number": f"{random.randint(1, 250)} Nguyen Trai",
                "district": random.choice(DISTRICTS),
                "province": random.choice(PROVINCES),
            },
        )
        return created
