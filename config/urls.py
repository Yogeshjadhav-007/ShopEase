
from django.contrib import admin
from django.urls import path
from store import views

urlpatterns = [
    path("admin/", admin.site.urls),

    # Home and shop
    path("", views.home, name="home"),
    path("shop/", views.shop, name="shop"),

    # Product
    path(
        "product/<slug:slug>/",
        views.product_detail,
        name="product_detail",
    ),

    # Cart
    path(
        "cart/add/<int:product_id>/",
        views.add_to_cart,
        name="add_to_cart",
    ),
    path(
        "cart/update/<int:product_id>/",
        views.update_cart,
        name="update_cart",
    ),
    path("cart/", views.cart, name="cart"),

    # Checkout and order confirmation
    path("checkout/", views.checkout, name="checkout"),
    path(
        "order-success/<int:order_id>/",
        views.order_success,
        name="order_success",
    ),
    path("track-order/", views.track_order, name="track_order"),
    path("register/", views.register, name="register"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("about/", views.about, name="about"),
    path("contact/", views.contact, name="contact"),

    path("my-orders/", views.my_orders, name="my_orders"),
    path(
        "my-orders/<int:order_id>/",
        views.order_detail,
        name="order_detail"
    ),

]
