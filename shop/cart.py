from .models import Product


class Cart:
    """Sessiyaga asoslangan savatcha: {mahsulot_id: miqdor}."""

    def __init__(self, request):
        self.session = request.session
        self.data = self.session.setdefault("cart", {})

    def _save(self):
        self.session.modified = True

    def qty(self, pid):
        return self.data.get(str(pid), 0)

    def set(self, pid, qty):
        if qty <= 0:
            self.data.pop(str(pid), None)
        else:
            self.data[str(pid)] = qty
        self._save()

    def remove(self, pid):
        self.set(pid, 0)

    def clear(self):
        self.session["cart"] = {}
        self.data = self.session["cart"]
        self._save()

    def __len__(self):
        return sum(self.data.values())

    def items(self):
        products = Product.objects.filter(pk__in=[int(i) for i in self.data], is_active=True)
        return [{"product": p, "quantity": self.data[str(p.pk)], "subtotal": p.price * self.data[str(p.pk)]} for p in products]

    def total(self):
        return sum(i["subtotal"] for i in self.items())
