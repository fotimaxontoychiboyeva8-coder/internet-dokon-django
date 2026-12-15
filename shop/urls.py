from django.urls import path

from . import views

urlpatterns = [
    path("", views.catalog, name="catalog"),
    path("mahsulot/<int:pk>/", views.product_detail, name="product"),
    path("savat/", views.cart_view, name="cart"),
    path("savat/qoshish/<int:pk>/", views.cart_add, name="cart_add"),
    path("savat/yangilash/<int:pk>/", views.cart_update, name="cart_update"),
    path("savat/olib-tashlash/<int:pk>/", views.cart_remove, name="cart_remove"),
    path("buyurtma/", views.checkout, name="checkout"),
    path("buyurtmalarim/", views.order_list, name="orders"),
    path("buyurtmalarim/<int:pk>/", views.order_detail, name="order"),
    path("royxatdan-otish/", views.register, name="register"),
]
