import random
from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from faker import Faker

from products.models import (
    Address,
    Category,
    Manufacturer,
    Order,
    OrderItem,
    Product,
    Review,
)
CATEGORIES = ["Ноутбуки", "Смартфоны", "Наушники", "Клавиатуры", "Мыши", "Мониторы"]
MANUFACTURERS = [("Lenovo", "Китай"),("HP", "США"),("Samsung", "Корея"),("ASUS", "Тайвань"),]
PRODUCT_NAMES = ["Ноутбук", "Смартфон", "Наушники", "Клавиатура", "Мышь", "Монитор"]
STATUSES = ["CREATED", "PAID", "DELIVERED", "CANCELLED"]
REVIEW_TEXTS = ["Отличный товар", "Работает хорошо", "Не рекомендую", "Нормально за свои деньги",]

class Command(BaseCommand):

    def handle(self, *args, **options):
        fake = Faker(["ru_RU"])

        categories = [Category.objects.create(name=name) for name in CATEGORIES]
        manufacturers = [Manufacturer.objects.create(name=name, country=country) for name, country in MANUFACTURERS]

        users = []
        addresses = {}
        for i in range(11):
            user = User.objects.create_user(username=f"user{i}", password="12345")
            users.append(user)
            addresses[user.id] = Address.objects.create(
                user=user,
                city=fake.city(),
                street=fake.street_name(),
                postal_code=fake.postcode(),
            )

        products = []
        for _ in range(1000):
            products.append(
                Product.objects.create(
                    category=random.choice(categories),
                    manufacturer=random.choice(manufacturers),
                    name=f"{random.choice(PRODUCT_NAMES)} {fake.random_int(100, 999)}",
                    price=fake.random_int(1000, 10000),
                    stock=fake.random_int(0, 20),
                )
            )

        for _ in range(1000):
            user = random.choice(users)
            order = Order.objects.create(
                user=user,
                address=addresses[user.id],
                status=random.choice(STATUSES),
            )
            for _ in range(fake.random_int(1, 3)):
                product = random.choice(products)
                OrderItem.objects.create(
                    order=order,
                    product=product,
                    quantity=fake.random_int(1, 5),
                    price=product.price,
                )

        for _ in range(1000):
            Review.objects.create(
                user=random.choice(users),
                product=random.choice(products),
                rating=fake.random_int(1, 5),
                text=random.choice(REVIEW_TEXTS),
            )
