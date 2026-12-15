from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models

LOW_STOCK = 3  # zaxiraning minimal chegarasi


class Category(models.Model):
    name = models.CharField("Nomi", max_length=100, unique=True)

    class Meta:
        verbose_name = "Turkum"
        verbose_name_plural = "Turkumlar"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Product(models.Model):
    category = models.ForeignKey(Category, verbose_name="Turkum", on_delete=models.PROTECT, related_name="products")
    name = models.CharField("Nomi", max_length=200)
    description = models.TextField("Tavsif", blank=True)
    unit = models.CharField("O‘lchov birligi", max_length=20, default="dona")
    price = models.DecimalField("Narx (so‘m)", max_digits=12, decimal_places=0, validators=[MinValueValidator(1)])
    stock = models.PositiveIntegerField("Zaxira", default=0)
    image = models.ImageField("Rasm", upload_to="products/", blank=True)
    emoji = models.CharField("Belgi", max_length=4, default="📦", help_text="Rasm bo‘lmasa ko‘rsatiladi")
    is_active = models.BooleanField("Sotuvda", default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Mahsulot"
        verbose_name_plural = "Mahsulotlar"
        ordering = ["-created_at"]

    def __str__(self):
        return self.name

    @property
    def in_stock(self):
        return self.stock > 0

    @property
    def is_low(self):
        return 0 < self.stock <= LOW_STOCK


class Order(models.Model):
    class Status(models.TextChoices):
        NEW = "new", "Yangi"
        PACKING = "packing", "Yig‘ilmoqda"
        SHIPPING = "shipping", "Yetkazilmoqda"
        DONE = "done", "Bajarildi"
        CANCELLED = "cancelled", "Bekor qilindi"

    class Payment(models.TextChoices):
        CASH = "cash", "Naqd pul"
        CARD = "card", "Bank kartasi"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="Xaridor", null=True, on_delete=models.SET_NULL, related_name="orders")
    customer_name = models.CharField("Ism-familiya", max_length=150)
    phone = models.CharField("Telefon", max_length=13)
    address = models.CharField("Manzil", max_length=255)
    payment = models.CharField("To‘lov", max_length=10, choices=Payment.choices, default=Payment.CASH)
    total = models.DecimalField("Jami", max_digits=14, decimal_places=0, default=0)
    status = models.CharField("Holati", max_length=10, choices=Status.choices, default=Status.NEW)
    created_at = models.DateTimeField("Sana", auto_now_add=True)

    class Meta:
        verbose_name = "Buyurtma"
        verbose_name_plural = "Buyurtmalar"
        ordering = ["-created_at"]

    def __str__(self):
        return f"Buyurtma №{self.pk}"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, verbose_name="Mahsulot", on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField("Soni")
    unit_price = models.DecimalField("Sotilgan narx", max_digits=12, decimal_places=0)  # sotilgan paytdagi narx

    class Meta:
        verbose_name = "Buyurtma bandi"
        verbose_name_plural = "Buyurtma bandlari"

    @property
    def subtotal(self):
        return self.unit_price * self.quantity
