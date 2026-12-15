from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from shop.models import Category, Product

DATA = {
    "Elektronika": [("Smartfon X12", 3200000, 8, "📱"), ("Simsiz quloqchin", 450000, 15, "🎧"), ("Noutbuk 15.6\"", 7800000, 3, "💻")],
    "Maishiy texnika": [("Changyutgich", 1250000, 6, "🧹"), ("Elektr choynak", 210000, 0, "🫖")],
    "Kitoblar": [("Python asoslari", 95000, 20, "📘"), ("Veb dasturlash", 120000, 12, "📗")],
    "Kiyim": [("Sport kurtka", 380000, 9, "🧥")],
}


class Command(BaseCommand):
    help = "Namunaviy ma’lumotlar va admin (admin / admin12345) yaratadi"

    def handle(self, *args, **opts):
        for cat, items in DATA.items():
            c, _ = Category.objects.get_or_create(name=cat)
            for name, price, stock, emoji in items:
                Product.objects.get_or_create(name=name, defaults={"category": c, "price": price, "stock": stock, "emoji": emoji})
        if not User.objects.filter(username="admin").exists():
            User.objects.create_superuser("admin", "", "admin12345", first_name="Administrator")
        self.stdout.write(self.style.SUCCESS("Tayyor. Admin: admin / admin12345 (faqat sinov uchun!)"))
