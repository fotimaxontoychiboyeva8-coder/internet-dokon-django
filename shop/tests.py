from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Category, Order, Product


class OrderFlowTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("ali", password="parol12345")
        cat = Category.objects.create(name="Test")
        self.p = Product.objects.create(category=cat, name="Telefon", price=1000, stock=2)
        self.client.login(username="ali", password="parol12345")
        self.data = {"customer_name": "Ali Valiyev", "phone": "+998901234567", "address": "Namangan shahri", "payment": "cash"}

    def test_order_decreases_stock(self):
        self.client.post(reverse("cart_add", args=[self.p.pk]))
        self.client.post(reverse("checkout"), self.data)
        self.p.refresh_from_db()
        self.assertEqual(self.p.stock, 1)
        self.assertEqual(Order.objects.get().total, 1000)

    def test_cannot_exceed_stock(self):
        for _ in range(3):
            self.client.post(reverse("cart_add", args=[self.p.pk]))
        self.assertEqual(self.client.session["cart"][str(self.p.pk)], 2)

    def test_invalid_phone_rejected(self):
        self.client.post(reverse("cart_add", args=[self.p.pk]))
        self.client.post(reverse("checkout"), {**self.data, "phone": "12345"})
        self.assertEqual(Order.objects.count(), 0)

    def test_checkout_requires_login(self):
        self.client.logout()
        r = self.client.get(reverse("checkout"))
        self.assertEqual(r.status_code, 302)
