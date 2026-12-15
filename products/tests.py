import base64
import datetime
import tempfile

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from model_bakery import baker
from rest_framework.test import APIClient

from products.models import (
    Address,
    Category,
    Manufacturer,
    Order,
    OrderItem,
    Product,
    ProductPhoto,
    Review,
)


class BaseTestCase(TestCase):
    client_class = APIClient

    def setUp(self):
        user = User.objects.create_superuser(username="tester", password="12345")
        self.client.force_login(user)
        session = self.client.session
        session["totp_activated"] = True
        session["totp_timeout"] = datetime.datetime.now().timestamp() + 30
        session.save()


class CategoryViewsetTestCase(BaseTestCase):
    def test_get_list(self):
        baker.make("products.Category", 10)
        r = self.client.get('/api/categories/')
        assert r.status_code == 200
        assert len(r.json()) == 10

    def test_create(self):
        r = self.client.post("/api/categories/", {"name": "Ноутбуки"})
        assert r.status_code == 201
        assert Category.objects.filter(name="Ноутбуки").exists()

    def test_delete(self):
        categories = baker.make("products.Category", 10)
        self.client.delete(f'/api/categories/{categories[0].id}/')
        assert Category.objects.count() == 9


class ManufacturerViewsetTestCase(BaseTestCase):
    def test_get_list(self):
        baker.make("products.Manufacturer", 10)
        r = self.client.get('/api/manufacturers/')
        assert r.status_code == 200
        assert len(r.json()) == 10

    def test_create(self):
        r = self.client.post("/api/manufacturers/", {"name": "Bosch", "country": "Германия"})
        assert r.status_code == 201
        assert Manufacturer.objects.filter(name="Bosch").exists()

    def test_delete(self):
        manufacturers = baker.make("products.Manufacturer", 10)
        self.client.delete(f'/api/manufacturers/{manufacturers[0].id}/')
        assert Manufacturer.objects.count() == 9


class ProductViewsetTestCase(BaseTestCase):
    def test_get_list(self):
        baker.make("products.Product", 10)
        r = self.client.get('/api/products/')
        assert r.status_code == 200
        assert len(r.json()) == 10

    def test_create(self):
        r = self.client.post("/api/products/", {"name": "iPhone", "price": "999.99"})
        assert r.status_code == 201
        assert Product.objects.filter(name="iPhone").exists()

    def test_delete(self):
        products = baker.make("products.Product", 10)
        self.client.delete(f'/api/products/{products[0].id}/')
        assert Product.objects.count() == 9


@override_settings(MEDIA_ROOT=tempfile.mkdtemp())
class ProductPhotoViewsetTestCase(BaseTestCase):
    def test_get_list(self):
        product = baker.make("products.Product")
        for i in range(3):
            ProductPhoto.objects.create(product=product, image=f"product_photos/{i}.png")
        r = self.client.get('/api/product-photos/')
        assert r.status_code == 200
        assert len(r.json()) == 3

    def test_create(self):
        product = baker.make("products.Product")
        image = SimpleUploadedFile(
            "photo.png",
            base64.b64decode(
                "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg=="
            ),
            content_type="image/png",
        )
        r = self.client.post("/api/product-photos/", {"product": product.id, "image": image})
        assert r.status_code == 201
        assert ProductPhoto.objects.count() == 1

    def test_delete(self):
        product = baker.make("products.Product")
        for i in range(10):
            ProductPhoto.objects.create(product=product, image=f"product_photos/{i}.png")
        self.client.delete(f'/api/product-photos/{ProductPhoto.objects.first().id}/')
        assert ProductPhoto.objects.count() == 9


class AddressViewsetTestCase(BaseTestCase):
    def test_get_list(self):
        baker.make("products.Address", 10)
        r = self.client.get('/api/addresses/')
        assert r.status_code == 200
        assert len(r.json()) == 10

    def test_create(self):
        r = self.client.post("/api/addresses/", {"street": "Ленина 1", "city": "Иркутск", "postal_code": "664000"})
        assert r.status_code == 201
        assert Address.objects.filter(street="Ленина 1").exists()

    def test_delete(self):
        addresses = baker.make("products.Address", 10)
        self.client.delete(f'/api/addresses/{addresses[0].id}/')
        assert Address.objects.count() == 9


class OrderViewsetTestCase(BaseTestCase):
    def test_get_list(self):
        baker.make("products.Order", 10, status=Order.StatusType.CREATED)
        r = self.client.get('/api/orders/')
        assert r.status_code == 200
        assert len(r.json()) == 10

    def test_create(self):
        r = self.client.post("/api/orders/", {"status": "CREATED"})
        assert r.status_code == 201
        assert Order.objects.filter(status="CREATED").exists()

    def test_delete(self):
        orders = baker.make("products.Order", 10, status=Order.StatusType.CREATED)
        self.client.delete(f'/api/orders/{orders[0].id}/')
        assert Order.objects.count() == 9


class OrderItemViewsetTestCase(BaseTestCase):
    def test_get_list(self):
        order = baker.make("products.Order", status=Order.StatusType.CREATED)
        product = baker.make("products.Product")
        baker.make("products.OrderItem", 10, order=order, product=product)
        r = self.client.get('/api/order-items/')
        assert r.status_code == 200
        assert len(r.json()) == 10

    def test_create(self):
        order = baker.make("products.Order", status=Order.StatusType.CREATED)
        product = baker.make("products.Product")
        r = self.client.post("/api/order-items/", {"order": order.id, "product": product.id, "price": "599.99"})
        assert r.status_code == 201
        assert OrderItem.objects.count() == 1

    def test_delete(self):
        order = baker.make("products.Order", status=Order.StatusType.CREATED)
        product = baker.make("products.Product")
        items = baker.make("products.OrderItem", 10, order=order, product=product)
        self.client.delete(f'/api/order-items/{items[0].id}/')
        assert OrderItem.objects.count() == 9


class ReviewViewsetTestCase(BaseTestCase):
    def test_get_list(self):
        baker.make("products.Review", 10)
        r = self.client.get('/api/reviews/')
        assert r.status_code == 200
        assert len(r.json()) == 10

    def test_create(self):
        product = baker.make("products.Product")
        r = self.client.post("/api/reviews/", {"product": product.id, "rating": 5, "text": "Отличный товар!"})
        assert r.status_code == 201
        assert Review.objects.filter(text="Отличный товар!").exists()

    def test_delete(self):
        reviews = baker.make("products.Review", 10)
        self.client.delete(f'/api/reviews/{reviews[0].id}/')
        assert Review.objects.count() == 9


class UserViewsetTestCase(BaseTestCase):
    def test_get_list(self):
        r = self.client.get('/api/users/')
        assert r.status_code == 200
        assert len(r.json()) == User.objects.count()
