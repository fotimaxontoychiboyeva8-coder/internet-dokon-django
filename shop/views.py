from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .cart import Cart
from .forms import OrderForm, RegisterForm
from .models import Category, Order, Product
from .services import StockError, create_order

SORTS = {"asc": "price", "desc": "-price", "new": "-created_at"}


def catalog(request):
    qs = Product.objects.filter(is_active=True).select_related("category")
    q = request.GET.get("q", "").strip()
    if q:
        qs = qs.filter(Q(name__icontains=q) | Q(description__icontains=q))
    if request.GET.get("category", "").isdigit():
        qs = qs.filter(category_id=request.GET["category"])
    if request.GET.get("min", "").isdigit():
        qs = qs.filter(price__gte=request.GET["min"])
    if request.GET.get("max", "").isdigit():
        qs = qs.filter(price__lte=request.GET["max"])
    qs = qs.order_by(SORTS.get(request.GET.get("sort"), "-created_at"))
    page = Paginator(qs, 12).get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)
    return render(request, "shop/catalog.html", {
        "page": page, "categories": Category.objects.all(), "qs": params.urlencode(), "f": request.GET,
    })


def product_detail(request, pk):
    return render(request, "shop/product.html", {"p": get_object_or_404(Product, pk=pk, is_active=True)})


def _back(request):
    nxt = request.POST.get("next", "")
    return redirect(nxt if url_has_allowed_host_and_scheme(nxt, request.get_host()) else "cart")


def cart_view(request):
    cart = Cart(request)
    return render(request, "shop/cart.html", {"items": cart.items(), "total": cart.total()})


@require_POST
def cart_add(request, pk):
    p = get_object_or_404(Product, pk=pk, is_active=True)
    cart = Cart(request)
    if not p.in_stock:
        messages.error(request, "Mahsulot tugagan.")
    elif cart.qty(pk) + 1 > p.stock:
        messages.error(request, "Zaxirada yetarli emas.")
    else:
        cart.set(pk, cart.qty(pk) + 1)
        messages.success(request, f"Savatchaga qo‘shildi: {p.name}")
    return _back(request)


@require_POST
def cart_update(request, pk):
    p = get_object_or_404(Product, pk=pk)
    try:
        qty = int(request.POST.get("quantity", 1))
    except ValueError:
        qty = 1
    if qty > p.stock:
        qty = p.stock
        messages.warning(request, f"Zaxirada faqat {p.stock} dona bor.")
    Cart(request).set(pk, qty)
    return redirect("cart")


@require_POST
def cart_remove(request, pk):
    Cart(request).remove(pk)
    return redirect("cart")


@login_required
def checkout(request):
    cart = Cart(request)
    if not len(cart):
        return redirect("cart")
    form = OrderForm(request.POST or None, initial={"customer_name": request.user.get_full_name()})
    if request.method == "POST" and form.is_valid():
        try:
            order = create_order(request.user, form.cleaned_data, cart)
        except StockError as e:
            messages.error(request, str(e))
            return redirect("cart")
        messages.success(request, f"Buyurtma №{order.pk} qabul qilindi.")
        return redirect("order", pk=order.pk)
    return render(request, "shop/checkout.html", {"form": form, "items": cart.items(), "total": cart.total()})


@login_required
def order_list(request):
    return render(request, "shop/orders.html", {"orders": request.user.orders.all()})


@login_required
def order_detail(request, pk):
    order = get_object_or_404(Order.objects.prefetch_related("items__product"), pk=pk, user=request.user)
    return render(request, "shop/order.html", {"order": order})


def register(request):
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        login(request, form.save())
        return redirect("catalog")
    return render(request, "registration/register.html", {"form": form})
