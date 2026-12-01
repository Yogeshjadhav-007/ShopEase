
from django.contrib import admin
from django.urls import path
from store import views

urlpatterns = [
    path("admin/", admin.site.urls),

    # Homepage
    path("", views.home, name="home"),

    # Shop page
    path("shop/", views.shop, name="shop"),

    # Product details
    path(
        "product/<slug:slug>/",
        views.product_detail,
        name="product_detail"
    ),

    # Add product to cart
    path(
        "cart/add/<int:product_id>/",
        views.add_to_cart,
        name="add_to_cart"
    ),

    # Shopping cart
    path("cart/", views.cart, name="cart"),
]
