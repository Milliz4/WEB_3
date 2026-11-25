from rest_framework import serializers

from django.contrib.auth.models import User

from products.models import (
    Address,
    Category,
    Manufacturer,
    Product,
    ProductPhoto,
    Order,
    OrderItem,
    Review,
)

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username']

class AddressSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

        # Вызывается из viewsetа при POST: serializer.save() 
    def create(self, validated_data):
        # self.context — словарь, который DRF передаёт сериализатору, н автоматически кладт туда request
        if "request" in self.context:
            validated_data["user"] = self.context["request"].user  # validated_data — словарь уже проверенных значений, поля user тут нет, потому что read_only

        return super().create(validated_data)

    class Meta:
        model = Address
        fields = ['id', 'user', 'street', 'city', 'postal_code']


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name']


class ManufacturerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Manufacturer
        fields = ['id', 'name', 'country']


class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = ['id', 'category', 'manufacturer', 'name', 'price', 'stock', 'picture']


class ProductPhotoSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductPhoto  # product — id товара. Чтобы добавить фото к товару:
        # POST /api/product-photos/  product=5, image=<файл>
        fields = ['id', 'product', 'image']


class OrderSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    def create(self, validated_data):
        if "request" in self.context:
            validated_data["user"] = self.context["request"].user# Заказ всегда принадлежит тому, кто его создал
            # Подставить чужой id через JSON неполучится
        return super().create(validated_data)

    class Meta:
        model = Order
        fields = ['id', 'user', 'address', 'created_at', 'status']
        read_only_fields = ['created_at']


class OrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = ['id', 'order', 'product', 'quantity', 'price']


class ReviewSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    def create(self, validated_data):
        if "request" in self.context:
            validated_data["user"] = self.context["request"].user

        return super().create(validated_data)

    class Meta:
        model = Review
        fields = ['id', 'user', 'product', 'rating', 'text', 'picture', 'created_at']
        read_only_fields = ['created_at']