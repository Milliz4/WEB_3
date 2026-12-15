from rest_framework import mixins, serializers
from rest_framework.viewsets import GenericViewSet
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly
from rest_framework.response import Response

import datetime

import pyotp

from openpyxl import Workbook
from django.http import FileResponse

from django.contrib.auth.models import User
from django.contrib.auth import logout as django_logout
from django.contrib.auth import login as django_login
from django.contrib.auth import authenticate
from django.shortcuts import get_object_or_404
from django.db.models import Avg, Count, Max, Min

from products.models import (
    Address,
    Category,
    Manufacturer,
    Product,
    ProductPhoto,
    Order,
    OrderItem,
    Review,
    Profile,
)

from products.serializers import (
    UserSerializer,
    AddressSerializer,
    CategorySerializer,
    ManufacturerSerializer,
    ProductSerializer,
    ProductPhotoSerializer,
    OrderSerializer,
    OrderItemSerializer,
    ReviewSerializer,
)

from products.permissions import TotpRequired


class CategoriesViewset(
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.ListModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet
):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

    class StatsSerializer(serializers.Serializer):
        count = serializers.IntegerField()

    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):
        stats = self.get_queryset().aggregate(count=Count("*"))
        serializer = self.StatsSerializer(instance=stats)
        return Response(serializer.data)


class ManufacturersViewset(
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.ListModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet
):
    queryset = Manufacturer.objects.all()
    serializer_class = ManufacturerSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

    class StatsSerializer(serializers.Serializer):
        count = serializers.IntegerField()

    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):
        stats = self.get_queryset().aggregate(count=Count("*"))
        serializer = self.StatsSerializer(instance=stats)
        return Response(serializer.data)


class ProductsViewset(
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.ListModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet
):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

    def get_permissions(self):
        if self.action in ['update', 'partial_update', 'destroy']:
            return [TotpRequired()]

        return super().get_permissions()

    def get_queryset(self):
        qs = super().get_queryset()

        product_id = self.request.query_params.get("id")
        if product_id:
            qs = qs.filter(id=product_id)

        category_id = self.request.query_params.get("category")
        if category_id:
            qs = qs.filter(category_id=category_id)

        manufacturer_id = self.request.query_params.get("manufacturer")
        if manufacturer_id:
            qs = qs.filter(manufacturer_id=manufacturer_id)

        name = self.request.query_params.get("name")
        if name:
            qs = qs.filter(name__icontains=name)

        price_min = self.request.query_params.get("price_min")
        if price_min:
            qs = qs.filter(price__gte=price_min)

        price_max = self.request.query_params.get("price_max")
        if price_max:
            qs = qs.filter(price__lte=price_max)

        stock_min = self.request.query_params.get("stock_min")
        if stock_min:
            qs = qs.filter(stock__gte=stock_min)

        stock_max = self.request.query_params.get("stock_max")
        if stock_max:
            qs = qs.filter(stock__lte=stock_max)

        return qs

    class StatsSerializer(serializers.Serializer):
        count = serializers.IntegerField()
        avg = serializers.FloatField()
        max = serializers.DecimalField(max_digits=10, decimal_places=2)
        min = serializers.DecimalField(max_digits=10, decimal_places=2)

    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):
        stats = Product.objects.aggregate(
            count=Count("*"),
            avg=Avg("price"),
            max=Max("price"),
            min=Min("price"),
        )

        serializer = self.StatsSerializer(instance=stats)

        return Response(serializer.data)

    @action(methods=['GET'], detail=False, url_path='generate-excel')
    def generate_excel(self, request, *args, **kwargs):
        wb = Workbook()
        ws = wb.active
        products = self.get_queryset().select_related('category', 'manufacturer')

        ws.append(["Название", "Цена", "Остаток", "Категория", "Производитель"])

        for p in products:
            ws.append([
                p.name,
                p.price,
                p.stock,
                p.category.name if p.category else None,
                p.manufacturer.name if p.manufacturer else None,
            ])

        ws.column_dimensions['A'].width = 40
        ws.column_dimensions['B'].width = 12
        ws.column_dimensions['C'].width = 12
        ws.column_dimensions['D'].width = 20
        ws.column_dimensions['E'].width = 20

        import io
        buffer = io.BytesIO()
        wb.save(buffer)
        buffer.seek(0)

        response = FileResponse(
            buffer,
            as_attachment=True,
            filename="Выгрузка.xlsx"
        )
        return response


class ProductPhotosViewset(
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,  
    mixins.RetrieveModelMixin,
    mixins.ListModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet
):
    queryset = ProductPhoto.objects.all()
    serializer_class = ProductPhotoSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]


class AddressesViewset(
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.ListModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet
):
    queryset = Address.objects.all()
    serializer_class = AddressSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        qs = super().get_queryset()#super() возвращает Address.objects.all() из атрибута queryset

        if self.request.user.is_superuser:
            user_id = self.request.query_params.get("user")
            if user_id:
                qs = qs.filter(user_id=user_id)
        else:
            qs = qs.filter(user=self.request.user)
        return qs #Сохранение автора при POST делает create() в сериализатор

def get_cart(user):
    # корзина - это заказ пользователя со статусом CART, если его нет, создаем
    cart = Order.objects.filter(user=user, status=Order.StatusType.CART).first()
    if cart is None:
        cart = Order.objects.create(user=user, status=Order.StatusType.CART)
    return cart

class OrdersViewset(
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.ListModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet
):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        qs = super().get_queryset().exclude(status=Order.StatusType.CART)

        if not self.request.user.is_authenticated:
            return qs.none()

        if self.request.user.is_superuser:
            user_id = self.request.query_params.get("user")
            if user_id:
                qs = qs.filter(user_id=user_id)
        else:
            qs = qs.filter(user=self.request.user)
        return qs

    class StatsSerializer(serializers.Serializer):
        count = serializers.IntegerField()

    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):
        stats = self.get_queryset().aggregate(count=Count("*"))
        serializer = self.StatsSerializer(instance=stats)
        return Response(serializer.data)

    def cart_response(self, cart):
        items = OrderItem.objects.filter(order=cart)
        return Response({
            'id': cart.id,
            'items': OrderItemSerializer(items, many=True).data,
        })

    @action(detail=False, methods=["GET"], url_path="cart", permission_classes=[IsAuthenticated])
    def get_cart_data(self, request, *args, **kwargs):
        return self.cart_response(get_cart(request.user))


    @action(detail=False, methods=["POST"], url_path="cart-add", permission_classes=[IsAuthenticated])
    def cart_add(self, request, *args, **kwargs):
        product = get_object_or_404(Product, id=request.data['product'])
        cart = get_cart(request.user)

        item = OrderItem.objects.filter(order=cart, product=product).first()
        if item:
            item.quantity += 1
            item.save()
        else:
            OrderItem.objects.create(order=cart, product=product, quantity=1, price=product.price)
        return self.cart_response(cart)

    @action(detail=False, methods=["POST"], url_path="cart-set", permission_classes=[IsAuthenticated])
    def cart_set(self, request, *args, **kwargs):
        cart = get_cart(request.user)

        item = get_object_or_404(OrderItem, id=request.data['item'], order=cart)
        quantity = int(request.data.get('quantity', 1))

        if quantity <= 0:
            item.delete()
        else:
            item.quantity = quantity
            item.save()
        return self.cart_response(cart)

    @action(detail=False, methods=["POST"], url_path="cart-remove", permission_classes=[IsAuthenticated])
    def cart_remove(self, request, *args, **kwargs):
        cart = get_cart(request.user)

        item = get_object_or_404(OrderItem, id=request.data['item'], order=cart)
        item.delete() #Условие order=cart не даёт удалить позицию из чужой корзины

        return self.cart_response(cart)

    # корзина становится заказом со статусом «Создан»
    @action(detail=False, methods=["POST"], url_path="cart-checkout", permission_classes=[IsAuthenticated])
    def cart_checkout(self, request, *args, **kwargs):
        cart = get_cart(request.user)
        address = get_object_or_404(Address, id=request.data['address'], user=request.user)

        for item in OrderItem.objects.filter(order=cart):
            item.price = item.product.price
            item.save()

        cart.address = address
        cart.status = Order.StatusType.CREATED
        cart.save()#Корзина становится заказом. Следующий вызов get_cart создаст новую корзину.

        return Response({'id': cart.id})


class OrderItemsViewset(
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.ListModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet
):
    queryset = OrderItem.objects.all()
    serializer_class = OrderItemSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        qs = super().get_queryset().exclude(order__status=Order.StatusType.CART)

        if not self.request.user.is_authenticated:
            return qs.none()

        if self.request.user.is_superuser:
            user_id = self.request.query_params.get("user")
            if user_id:
                qs = qs.filter(order__user_id=user_id)
        else:
            qs = qs.filter(order__user=self.request.user)
        return qs

    class StatsSerializer(serializers.Serializer):
        count = serializers.IntegerField()
        avg = serializers.FloatField()
        max = serializers.DecimalField(max_digits=10, decimal_places=2)
        min = serializers.DecimalField(max_digits=10, decimal_places=2)

    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):
        stats = self.get_queryset().aggregate(
            count=Count("*"),
            avg=Avg("price"),
            max=Max("price"),
            min=Min("price"),
        )
        serializer = self.StatsSerializer(instance=stats)
        return Response(serializer.data)


class ReviewsViewset(
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.ListModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet
):
    queryset = Review.objects.all()
    serializer_class = ReviewSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        qs = super().get_queryset()

        product_id = self.request.query_params.get("product")
        if product_id:
            qs = qs.filter(product_id=product_id)

        if self.request.user.is_superuser:
            user_id = self.request.query_params.get("user")
            if user_id:
                qs = qs.filter(user_id=user_id)
        elif self.action in ("update", "partial_update", "destroy"):
            qs = qs.filter(user=self.request.user)
        return qs

    class StatsSerializer(serializers.Serializer):
        count = serializers.IntegerField()
        avg = serializers.FloatField()
        max = serializers.IntegerField()
        min = serializers.IntegerField()

    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):
        stats = self.get_queryset().aggregate(
            count=Count("*"),
            avg=Avg("rating"),
            max=Max("rating"),
            min=Min("rating"),
        )
        serializer = self.StatsSerializer(instance=stats)
        return Response(serializer.data)

class UsersViewset(
    mixins.ListModelMixin,
    GenericViewSet
):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        if not self.request.user.is_superuser:
            return User.objects.none()
        return super().get_queryset()

    class StatsSerializer(serializers.Serializer):
        count = serializers.IntegerField()

    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):
        stats = self.get_queryset().aggregate(count=Count("*"))
        serializer = self.StatsSerializer(instance=stats)
        return Response(serializer.data)


class ProfileViewSet(GenericViewSet):
    queryset = User.objects.all()

    @action(detail=False, url_path="refresh-totp", methods=['POST'])
    def refresh_totp(self, request, *args, **kwargs):
        random_str = pyotp.random_base32()
        self.request.user.profile.totp_key = random_str
        self.request.user.profile.save()

        k = pyotp.totp.TOTP(self.request.user.profile.totp_key)

        url = k.provisioning_uri(name=self.request.user.username, issuer_name="Магазин")
        return Response({
            "url": url
        })

    @action(detail=False, url_path="validate-totp", methods=["POST"])
    def validate_totp(self, request, *args, **kwargs):
        class InnerSerializer(serializers.Serializer):
            key = serializers.CharField()

        serializer = InnerSerializer(data=self.request.data)
        serializer.is_valid()

        k = pyotp.totp.TOTP(self.request.user.profile.totp_key)

        if k.verify(serializer.validated_data['key']):
            request.session["totp_activated"] = True
            request.session['totp_timeout'] = datetime.datetime.now().timestamp() + 30
            return Response({'status': 'ok'})

        request.session["totp_activated"] = False
        return Response({'status': 'resticted'})

    @action(detail=False, url_path="me", methods=['GET', 'PATCH'])
    def get_me(self, request, *args, **kwargs):
        if request.method == 'PATCH' and self.request.user.is_authenticated:
            profile = self.request.user.profile
            profile.full_name = request.data.get('full_name', profile.full_name)
            profile.phone = request.data.get('phone', profile.phone)
            profile.save()

            self.request.user.email = request.data.get('email', self.request.user.email)
            self.request.user.save()

        data = {
            'is_authenticated': self.request.user.is_authenticated
        }

        if self.request.user.is_authenticated:
            data.update({
                "username": self.request.user.username,
                "id": self.request.user.id,
                "role": self.request.user.profile.role,
                "is_superuser": self.request.user.is_superuser,
                "full_name": self.request.user.profile.full_name,
                "phone": self.request.user.profile.phone,
                "email": self.request.user.email
            })

        return Response(data=data)

    @action(detail=False, url_path="logout", methods=['POST'])
    def logout(self, *args, **kwargs):
        django_logout(self.request)
        return Response()

    @action(detail=False, url_path="login", methods=['POST'])
    def login(self, *args, **kwargs):
        username = self.request.data['username']
        password = self.request.data['password']

        success = False
        status_code = 403

        user = authenticate(username=username, password=password)
        if user:
            success = True
            status_code = 200
            django_login(self.request, user)

        return Response({
            'success': success
        }, status=status_code)

    @action(detail=False, url_path="register", methods=['POST'])
    def register(self, *args, **kwargs):
        username = self.request.data.get('username')
        password = self.request.data.get('password')

        if not username or not password:
            return Response({'success': False, 'error': 'Введите логин и пароль'}, status=400)

        if User.objects.filter(username=username).exists():
            return Response({'success': False, 'error': 'Такой логин уже занят'}, status=400)

        user = User.objects.create_user(
            username=username,
            password=password,
            email=self.request.data.get('email', ''),
        )

        user.profile.role = Profile.Role.customer
        user.profile.full_name = self.request.data.get('full_name', '')
        user.profile.phone = self.request.data.get('phone', '')
        user.profile.save()

        django_login(self.request, user)

        return Response({'success': True})