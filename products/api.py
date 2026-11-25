from rest_framework import mixins
from rest_framework.viewsets import GenericViewSet
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from django.contrib.auth.models import User
from django.contrib.auth import logout as django_logout
from django.contrib.auth import login as django_login
from django.contrib.auth import authenticate
from django.shortcuts import get_object_or_404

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

from products.permissions import is_staff, IsStaffOrReadOnly


# Каталог: покупатель только смотрит, менять может сотрудник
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
    permission_classes = [IsStaffOrReadOnly]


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
    permission_classes = [IsStaffOrReadOnly]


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
    permission_classes = [IsStaffOrReadOnly]


class ProductPhotosViewset(
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.ListModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet
):
    queryset = ProductPhoto.objects.all()
    serializer_class = ProductPhotoSerializer
    permission_classes = [IsStaffOrReadOnly]


# Адреса: покупатель работает со своими, сотрудник видит все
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

        if is_staff(self.request.user):#Если в адресе есть ?user=5, записи сужаются до пятого пользователя
# query_params — это часть адреса после ?. Для сотрудника это фильтр с фронтtенда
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

#покупатель заказы только смотрит, а создаются они из корзины
class OrdersViewset(
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.ListModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet
):
    queryset = Order.objects.all()#откуда берет категории
    serializer_class = OrderSerializer#каким сериализатором переводить в джон и назад
    permission_classes = [IsStaffOrReadOnly]

    def get_queryset(self):
        # Корзины исключаются из списка заказов. сотрудник видит всё и фильтрует по ?user=, покупатель видит только свои.
        qs = super().get_queryset().exclude(status=Order.StatusType.CART)

        if is_staff(self.request.user):
            user_id = self.request.query_params.get("user")
            if user_id:
                qs = qs.filter(user_id=user_id)
        else:
            qs = qs.filter(user=self.request.user)
        return qs

    def cart_response(self, cart):#Вспомогательный метод для ответов корзины. many=True значит, что сериализуется список. .data — готовый список словарей.
        items = OrderItem.objects.filter(order=cart)
        return Response({
            'id': cart.id,
            'items': OrderItemSerializer(items, many=True).data,
        })

    @action(detail=False, methods=["GET"], url_path="cart", permission_classes=[IsAuthenticated])
    def get_cart_data(self, request, *args, **kwargs):
        return self.cart_response(get_cart(request.user))
    #detail-адрес без id. methods - какие http методы принимают, permission_classes - из-за этого покупатель может делать POST в корзину, хотя обычные заказы только читает. Они работают напрямую через get_cart(request.user).

    # добавить товар в корзину, если он там уже есть, увеличиваем количество
    @action(detail=False, methods=["POST"], url_path="cart-add", permission_classes=[IsAuthenticated])
    def cart_add(self, request, *args, **kwargs):
        product = get_object_or_404(Product, id=request.data['product'])
        cart = get_cart(request.user)

        item = OrderItem.objects.filter(order=cart, product=product).first()
        if item:#Если товар уже в корзине =+ 1. Иначе создаётся позиция с текущей ценой
            item.quantity += 1
            item.save()
        else:
            OrderItem.objects.create(order=cart, product=product, quantity=1, price=product.price)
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
            # цена фиксируется на момент заказа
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
    permission_classes = [IsStaffOrReadOnly]

    def get_queryset(self):
        qs = super().get_queryset().exclude(order__status=Order.StatusType.CART)#для сотрудника ?user= превращается в filter(order__user_id=user_id);
        #для покупателя filter(order__user=request.user)

        # у позиции нет своего юзера, берем его из заказа
        if is_staff(self.request.user):
            user_id = self.request.query_params.get("user")
            if user_id:
                qs = qs.filter(order__user_id=user_id)
        else:
            qs = qs.filter(order__user=self.request.user)
        return qs


# Отзывы видят все (они в карточке товара), а менять и удалять можно только свои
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
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        qs = super().get_queryset()

        product_id = self.request.query_params.get("product")#Фильтр ?product=3 работает для всех. Он нужен карточке товара
        if product_id:
            qs = qs.filter(product_id=product_id)

        if is_staff(self.request.user):
            user_id = self.request.query_params.get("user")
            if user_id:
                qs = qs.filter(user_id=user_id)
        elif self.action in ("update", "partial_update", "destroy"):
            qs = qs.filter(user=self.request.user)# Покупателю выборка сужается до своих отзывов только при изменении и удалении, а читать может все. 

        return qs

class UsersViewset(
    mixins.ListModelMixin,
    GenericViewSet
):#Только ListModelMixin, можно получить список. Не сотруднику возвращается User.objects.none(). Для сотрудника отдаются id и username через UserSerializer.
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        # список пользователей нужен сотруднику для фильтра по юзеру
        if not is_staff(self.request.user):
            return User.objects.none()
        return super().get_queryset()


class ProfileViewSet(GenericViewSet):
    queryset = User.objects.all()

    @action(detail=False, url_path="me", methods=['GET', 'PATCH'])
    def get_me(self, request, *args, **kwargs):
        # PATCH меняет данные профиля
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
                "is_staff": is_staff(self.request.user),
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

        # профиль создался сам (сигнал в models.py), заполняем его
        user.profile.role = Profile.Role.customer
        user.profile.full_name = self.request.data.get('full_name', '')
        user.profile.phone = self.request.data.get('phone', '')
        user.profile.save()

        django_login(self.request, user)

        return Response({'success': True})