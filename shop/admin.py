from django.contrib import admin
from django.db import transaction

from .models import LOW_STOCK, Category, Order, OrderItem, Product

admin.site.site_header = "Internet-do‘kon — boshqaruv paneli"
admin.site.site_title = "Internet-do‘kon"
admin.site.index_title = "Mahsulotlar va buyurtmalarni boshqarish"


class StockFilter(admin.SimpleListFilter):
    title = "zaxira holati"
    parameter_name = "zaxira"

    def lookups(self, request, model_admin):
        return [("low", f"Kam (≤ {LOW_STOCK})"), ("out", "Tugagan")]

    def queryset(self, request, qs):
        if self.value() == "low":
            return qs.filter(stock__gt=0, stock__lte=LOW_STOCK)
        if self.value() == "out":
            return qs.filter(stock=0)


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    search_fields = ["name"]


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ["name", "category", "price", "stock", "holat", "is_active"]
    list_editable = ["price", "stock", "is_active"]
    list_filter = ["category", "is_active", StockFilter]
    search_fields = ["name", "description"]

    @admin.display(description="Holati")
    def holat(self, p):
        return "Tugagan" if not p.in_stock else ("Kam qoldi" if p.is_low else "Yetarli")


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    can_delete = False
    readonly_fields = ["product", "quantity", "unit_price"]

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ["id", "customer_name", "phone", "total", "payment", "status", "created_at"]
    list_editable = ["status"]
    list_filter = ["status", "payment", "created_at"]
    search_fields = ["customer_name", "phone", "address"]
    readonly_fields = ["user", "total", "created_at"]
    inlines = [OrderItemInline]
    actions = ["cancel_orders"]

    @admin.action(description="Tanlangan buyurtmalarni bekor qilish (zaxira qaytariladi)")
    @transaction.atomic
    def cancel_orders(self, request, queryset):
        n = 0
        for order in queryset.exclude(status=Order.Status.CANCELLED).prefetch_related("items__product"):
            for it in order.items.all():
                it.product.stock += it.quantity
                it.product.save(update_fields=["stock"])
            order.status = Order.Status.CANCELLED
            order.save(update_fields=["status"])
            n += 1
        self.message_user(request, f"Bekor qilindi: {n} ta buyurtma.")
