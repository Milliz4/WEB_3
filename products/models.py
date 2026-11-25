from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
#сделай что-то, когда произойдёт событие
# post_save = после сохранения объекта
from django.db.models.signals import post_save
from django.dispatch import receiver  # декоратор функции обработчика
from django.contrib.auth.models import User

class Profile(models.Model):  # таблица products_profile
    class Role(models.IntegerChoices):
        undefined = 0, "Не определена"
        customer = 1, "Покупатель"
        administrator = 2, "Администратор"

    user = models.OneToOneField("auth.User", on_delete=models.CASCADE, null=True, blank=True)  # null=True, blank=True — разрешаем профиль без пользователя
    # IntegerField + choices = выпадающий список в админке
    # default=Role.undefined —  будет 0, если не указали
    role = models.IntegerField("Роль", choices=Role, default=Role.undefined)
    full_name = models.TextField("ФИ", blank=True)
    phone = models.TextField("Телефон", blank=True)

    class Meta: # как называется таблица в меню в админке
        verbose_name = "Профиль"
        verbose_name_plural = "Профили"

    def __str__(self): # Вызывается при печати объекта: print(profile), в выпадающих списках админки
        return self.user.username if self.user else f"Profile {self.id}"


@receiver(post_save, sender=User)
def on_user_create(sender, instance, created, *args, **kwargs):
    if created: # Автоматически создаём профиль для нового пользователя, sender — класс, который прислал сигнал (User),instance — конкретный сохранённый объект пользователя 
        Profile.objects.create(user=instance, role=Profile.Role.undefined)


class Address(models.Model): # таблица products_address
    user = models.ForeignKey(#разрешаем адрес без владельца (про null)
        "auth.User", on_delete=models.CASCADE, null=True, verbose_name="Пользователь"
    )
    street = models.TextField("Улица")
    city = models.TextField("Город")
    postal_code = models.TextField("Почтовый индекс")

    class Meta:
        verbose_name = "Адрес"
        verbose_name_plural = "Адреса"

    def __str__(self) -> str:
        return f"{self.city}, {self.street}"


class Category(models.Model): # таблица products_category
    name = models.TextField("Название")# Просто справочник. Ни на кого не ссылается,но на него ссылается Product

    class Meta:
        verbose_name = "Категория"
        verbose_name_plural = "Категории"

    def __str__(self) -> str:
        return self.name


class Manufacturer(models.Model): # таблица products_manufacturer
    name = models.TextField("Название")
    country = models.TextField("Страна")

    class Meta:
        verbose_name = "Производитель"
        verbose_name_plural = "Производители"

    def __str__(self) -> str:
        return self.name


class Product(models.Model):# таблица products_product
    category = models.ForeignKey(# Два внешних ключа
        "products.Category", # строка, а не класс — защита от циклических импортов
         on_delete=models.CASCADE, null=True, verbose_name="Категория"
    )
    manufacturer = models.ForeignKey(
        "products.Manufacturer", on_delete=models.CASCADE, null=True, verbose_name="Производитель"
    )
    name = models.TextField("Название")
    price = models.DecimalField("Цена", max_digits=10, decimal_places=2)
    stock = models.IntegerField("Остаток на складе", default=0)
    # картинка №1 для задания 3 (главное фото товара)
    picture = models.ImageField("Изображение", null=True, blank=True, upload_to="products/")

    class Meta:
        verbose_name = "Товар"
        verbose_name_plural = "Товары"

    def __str__(self) -> str:
        return self.name


# Задание 4: к одному товару можно привязать много фотографий (альбом)
class ProductPhoto(models.Model): # таблица products_productphoto
    product = models.ForeignKey(
        "products.Product", on_delete=models.CASCADE, null=True, verbose_name="Товар"
    )
    image = models.ImageField("Фото", upload_to="product_photos/")

    class Meta:
        verbose_name = "Фото товара"
        verbose_name_plural = "Фото товаров"

    def __str__(self) -> str:
        return f"Фото {self.id} — {self.product}"
#отдельная таблица, одна строка = одно фото. с отдельной таблицей у фото может быть больше полей (подпись, порядок), а ManyToMany просто связывает


class Order(models.Model):#  таблица products_order
    user = models.ForeignKey(
        "auth.User", on_delete=models.CASCADE, null=True, verbose_name="Пользователь"
    )
    address = models.ForeignKey(
        "products.Address", on_delete=models.CASCADE, null=True, verbose_name="Адрес доставки"
    )
    # auto_now_add=True — дата ставится один раз, при создании,
    # изменить её потом нельзя. В API это поле read-only автоматически.
    created_at = models.DateTimeField("Дата создания", auto_now_add=True)

    class StatusType(models.TextChoices):
        CART = "CART", "Корзина"
        CREATED = "CREATED", "Создан"
        PAID = "PAID", "Оплачен"
        DELIVERED = "DELIVERED", "Доставлен"
        CANCELLED = "CANCELLED", "Отменён"

    # .choices — список пар 
    status = models.TextField("Статус", choices=StatusType.choices, default=StatusType.CREATED)

    class Meta:
        verbose_name = "Заказ"
        verbose_name_plural = "Заказы"

    def __str__(self) -> str:
        return f"Заказ #{self.id} — {self.user}"


class OrderItem(models.Model):# таблица products_orderitem
    order = models.ForeignKey(
        "products.Order", on_delete=models.CASCADE, null=True, verbose_name="Заказ"
    )
    product = models.ForeignKey(
        "products.Product", on_delete=models.CASCADE, null=True, verbose_name="Товар"
    )
    quantity = models.IntegerField("Количество", default=1)
    # Цена считается на момент заказа. Если товар подорожает, в старом заказе останется старая цена 
    price = models.DecimalField("Цена на момент заказа", max_digits=10, decimal_places=2)

    class Meta:
        verbose_name = "Позиция заказа"
        verbose_name_plural = "Позиции заказа"

    def __str__(self) -> str:
        return f"{self.product} x{self.quantity}"


class Review(models.Model):
    user = models.ForeignKey(
        "auth.User", on_delete=models.CASCADE, null=True, verbose_name="Пользователь"
    )
    product = models.ForeignKey(
        "products.Product", on_delete=models.CASCADE, null=True, verbose_name="Товар"
    )
    rating = models.IntegerField(
        "Оценка", validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    text = models.TextField("Текст отзыва")
    picture = models.ImageField("Изображение", null=True, blank=True, upload_to="reviews/")
    created_at = models.DateTimeField("Дата создания", auto_now_add=True)

    class Meta:
        verbose_name = "Отзыв"
        verbose_name_plural = "Отзывы"

    def __str__(self) -> str:
        return f"{self.user} о {self.product}"