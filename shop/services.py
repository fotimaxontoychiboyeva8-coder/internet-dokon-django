from django.db import transaction

from .models import Order, OrderItem, Product


class StockError(Exception):
    pass


@transaction.atomic
def create_order(user, data, cart):
    """Buyurtmani atomar yaratadi: qatorlar bloklanadi, zaxira tekshiriladi va kamaytiriladi.
    Xatolik bo‘lsa, butun amal bekor qilinadi (zaxira manfiy bo‘lmaydi)."""
    ids = [int(i) for i in cart.data]
    products = {p.pk: p for p in Product.objects.select_for_update().filter(pk__in=ids, is_active=True)}
    order = Order.objects.create(user=user, total=0, **data)
    total = 0
    for pid, qty in cart.data.items():
        p = products.get(int(pid))
        if p is None or qty > p.stock:
            raise StockError(f"Zaxirada yetarli emas: {p.name if p else 'mahsulot topilmadi'}")
        OrderItem.objects.create(order=order, product=p, quantity=qty, unit_price=p.price)
        p.stock -= qty
        p.save(update_fields=["stock"])
        total += p.price * qty
    order.total = total
    order.save(update_fields=["total"])
    cart.clear()
    return order
