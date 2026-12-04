
from django.core.mail import send_mail
from django.conf import settings
from decimal import Decimal

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.db import transaction

from .models import ContactMessage
from .models import Product, Category, Order, OrderItem

from django.contrib.auth import login, logout
from .forms import EasyUserCreationForm, EasyLoginForm
from django.contrib.auth.decorators import login_required


# =========================
# CART COUNT
# =========================

def cart_count(request):
    cart = request.session.get("cart", {})

    return {
        "cart_count": sum(cart.values())
    }


# =========================
# HOME PAGE
# =========================

def home(request):
    products = Product.objects.filter(
        is_available=True,
        is_featured=True
    ).select_related("category")[:8]

    categories = Category.objects.all()[:4]

    context = {
        "products": products,
        "categories": categories,
    }

    return render(request, "store/home.html", context)


# =========================
# SHOP PAGE
# =========================

def shop(request):
    products = Product.objects.filter(
        is_available=True
    ).select_related("category")

    categories = Category.objects.all()

    search_query = request.GET.get("q", "")

    if search_query:
        products = products.filter(
            name__icontains=search_query
        )

    category_id = request.GET.get("category", "")

    if category_id:
        products = products.filter(
            category_id=category_id
        )

    context = {
        "products": products,
        "categories": categories,
        "search_query": search_query,
        "selected_category": category_id,
    }

    return render(request, "store/shop.html", context)


# =========================
# PRODUCT DETAILS
# =========================

def product_detail(request, slug):
    product = get_object_or_404(
        Product,
        slug=slug,
        is_available=True
    )

    return render(
        request,
        "store/product_detail.html",
        {"product": product}
    )


# =========================
# ADD TO CART
# =========================

def add_to_cart(request, product_id):
    product = get_object_or_404(
        Product,
        id=product_id,
        is_available=True
    )

    if request.method == "POST":
        cart = request.session.get("cart", {})
        product_id_str = str(product.id)

        current_quantity = cart.get(product_id_str, 0)

        if current_quantity < product.stock:
            cart[product_id_str] = current_quantity + 1
        else:
            messages.warning(
                request,
                "Maximum available stock reached."
            )

        request.session["cart"] = cart
        request.session.modified = True

    return redirect("cart")


# =========================
# CART PAGE
# =========================

def cart(request):
    cart_data = request.session.get("cart", {})

    products = Product.objects.filter(
        id__in=cart_data.keys(),
        is_available=True
    )

    cart_items = []
    total = Decimal("0.00")

    for product in products:
        product_id = str(product.id)
        quantity = cart_data.get(product_id, 0)

        if quantity <= 0:
            continue

        subtotal = product.price * quantity

        cart_items.append({
            "product": product,
            "quantity": quantity,
            "subtotal": subtotal,
        })

        total += subtotal

    context = {
        "cart_items": cart_items,
        "total": total,
    }

    return render(request, "store/cart.html", context)


# =========================
# UPDATE CART
# =========================

def update_cart(request, product_id):
    if request.method == "POST":
        cart = request.session.get("cart", {})
        product_key = str(product_id)

        if product_key not in cart:
            return redirect("cart")

        product = get_object_or_404(
            Product,
            id=product_id
        )

        quantity = int(cart.get(product_key, 1))
        action = request.POST.get("action")

        if not product.is_available or product.stock <= 0:
            cart.pop(product_key, None)

        elif action == "increase":
            if quantity < product.stock:
                cart[product_key] = quantity + 1

        elif action == "decrease":
            if quantity > 1:
                cart[product_key] = quantity - 1

        request.session["cart"] = cart
        request.session.modified = True

    return redirect("cart")


# =========================
# CHECKOUT PAGE
# =========================

def checkout(request):

    cart_data = request.session.get("cart", {})

    if not cart_data:
        messages.warning(request, "Your cart is empty.")
        return redirect("cart")

    products = Product.objects.filter(
        id__in=cart_data.keys(),
        is_available=True
    )

    cart_items = []
    total = Decimal("0.00")

    for product in products:

        product_id = str(product.id)
        quantity = cart_data.get(product_id, 0)

        if quantity <= 0:
            continue

        if quantity > product.stock:
            messages.error(
                request,
                f"Please update the quantity for {product.name}."
            )
            return redirect("cart")

        subtotal = product.price * quantity

        cart_items.append({
            "product": product,
            "quantity": quantity,
            "subtotal": subtotal,
        })

        total += subtotal

    if not cart_items:
        return redirect("cart")

    # =========================
    # PROCESS CHECKOUT
    # =========================

    if request.method == "POST":

        customer_name = request.POST.get(
            "customer_name", ""
        ).strip()

        email = request.POST.get(
            "email", ""
        ).strip()

        phone = request.POST.get(
            "phone", ""
        ).strip()

        address = request.POST.get(
            "address", ""
        ).strip()

        city = request.POST.get(
            "city", ""
        ).strip()

        postal_code = request.POST.get(
            "postal_code", ""
        ).strip()

        if not all([
            customer_name,
            email,
            phone,
            address,
            city,
            postal_code,
        ]):
            messages.error(
                request,
                "Please fill in all the fields."
            )
            return redirect("checkout")

        # =========================
        # SAVE ORDER AND ORDER ITEMS
        # =========================

        try:
            with transaction.atomic():

                # Refresh product stock before saving
                for item in cart_items:

                    product = Product.objects.select_for_update().get(
                        id=item["product"].id
                    )

                    if (
                        not product.is_available
                        or item["quantity"] > product.stock
                    ):
                        raise ValueError(
                            f"Insufficient stock for {product.name}."
                        )

                order = Order.objects.create(

                    # Link order to logged-in customer.
                    # Guest orders remain unlinked.
                    user=(
                        request.user
                        if request.user.is_authenticated
                        else None
                    ),

                    customer_name=customer_name,
                    email=email,
                    phone=phone,
                    address=address,
                    city=city,
                    postal_code=postal_code,
                    total_amount=total,
                )

                for item in cart_items:

                    product = Product.objects.select_for_update().get(
                        id=item["product"].id
                    )

                    quantity = item["quantity"]

                    OrderItem.objects.create(
                        order=order,
                        product=product,
                        product_name=product.name,
                        price=product.price,
                        quantity=quantity,
                        subtotal=item["subtotal"],
                    )

                    product.stock -= quantity
                    product.save(update_fields=["stock"])

        except ValueError as e:

            messages.error(request, str(e))
            return redirect("cart")

        # =========================
        # ORDER CONFIRMATION EMAIL
        # =========================

        email_subject = (
            f"ShopEase - Order Confirmation #{order.id}"
        )

        order_products = ""

        for item in cart_items:

            product = item["product"]

            order_products += (
                f"\nProduct: {product.name}"
                f"\nQuantity: {item['quantity']}"
                f"\nSubtotal: ₹{item['subtotal']}\n"
            )

        email_message = f"""
Hello {order.customer_name},

Thank you for shopping with ShopEase!

Your order has been successfully placed.

Order ID: #{order.id}
Order Date: {order.created_at.strftime('%d %B %Y')}

Your Order:
{order_products}

Total Amount: ₹{order.total_amount}

Delivery Address:
{order.address}
{order.city} - {order.postal_code}

You can track your order using your Order ID
and registered email on the Track Order page.

Thank you for shopping with us!

Team ShopEase
"""

        try:

            result = send_mail(
                subject=email_subject,
                message=email_message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[order.email],
                fail_silently=False,
            )

            if result == 1:
                print(
                    f"Order confirmation email sent to {order.email}"
                )
            else:
                print("Order confirmation email was not sent.")

        except Exception as e:

            print("Order confirmation email failed:", e)

        # =========================
        # CLEAR CART
        # =========================

        request.session["cart"] = {}
        request.session.modified = True

        return redirect(
            "order_success",
            order_id=order.id
        )

    context = {
        "cart_items": cart_items,
        "total": total,
    }

    return render(
        request,
        "store/checkout.html",
        context
    )


# =========================
# ORDER SUCCESS PAGE
# =========================

def order_success(request, order_id):

    order = get_object_or_404(
        Order,
        id=order_id
    )

    return render(
        request,
        "store/order_success.html",
        {"order": order}
    )


# =========================
# MY ORDER HISTORY
# =========================

@login_required
def my_orders(request):

    # Fetch ALL orders belonging to logged-in customer
    orders = Order.objects.filter(
        user=request.user
    ).prefetch_related(
        "items"
    ).order_by("-created_at")

    context = {
        "orders": orders,
    }

    return render(
        request,
        "store/order_history.html",
        context
    )


# =========================
# ORDER DETAILS
# =========================

@login_required
def order_detail(request, order_id):

    order = get_object_or_404(
        Order.objects.prefetch_related("items"),
        id=order_id,
        user=request.user
    )

    return render(
        request,
        "store/order_detail.html",
        {"order": order}
    )


# =========================
# TRACK ORDER
# =========================

def track_order(request):

    order = None
    error = ""

    # Show all orders for logged-in customer
    orders = Order.objects.none()

    if request.user.is_authenticated:

        orders = Order.objects.filter(
            user=request.user
        ).prefetch_related(
            "items"
        ).order_by("-created_at")

    # Existing tracking using Order ID and Email
    if request.method == "POST":

        order_id = request.POST.get(
            "order_id", ""
        ).strip()

        email = request.POST.get(
            "email", ""
        ).strip()

        if order_id and email:

            try:

                order = Order.objects.prefetch_related(
                    "items"
                ).get(
                    id=int(order_id),
                    email__iexact=email,
                )

            except (Order.DoesNotExist, ValueError):

                error = (
                    "Order not found. Please check "
                    "your Order ID and email."
                )

        else:
            error = "Please enter both Order ID and email."

    return render(
        request,
        "store/track_order.html",
        {
            "order": order,
            "error": error,
            "orders": orders,
        }
    )


# =========================
# CUSTOMER REGISTRATION
# =========================

def register(request):

    if request.method == "POST":

        form = EasyUserCreationForm(request.POST)

        if form.is_valid():

            user = form.save()
            login(request, user)

            return redirect("home")

    else:
        form = EasyUserCreationForm()

    return render(
        request,
        "store/register.html",
        {"form": form}
    )


# =========================
# CUSTOMER LOGIN
# =========================

def login_view(request):

    if request.method == "POST":

        form = EasyLoginForm(
            request,
            data=request.POST
        )

        if form.is_valid():

            user = form.get_user()
            login(request, user)

            return redirect("home")

    else:
        form = EasyLoginForm()

    return render(
        request,
        "store/login.html",
        {"form": form}
    )


# =========================
# CUSTOMER LOGOUT
# =========================

def logout_view(request):

    if request.method == "POST":
        logout(request)

    return redirect("home")


# =========================
# ABOUT PAGE
# =========================

def about(request):
    return render(request, "store/about.html")


# =========================
# CONTACT PAGE
# =========================

def contact(request):

    if request.method == "POST":

        name = request.POST.get(
            "name", ""
        ).strip()

        email = request.POST.get(
            "email", ""
        ).strip()

        subject = request.POST.get(
            "subject", ""
        ).strip()

        message = request.POST.get(
            "message", ""
        ).strip()

        if name and email and subject and message:

            ContactMessage.objects.create(
                name=name,
                email=email,
                subject=subject,
                message=message,
            )

            messages.success(
                request,
                "Your message has been sent successfully!"
            )

            return redirect("contact")

        messages.error(
            request,
            "Please fill in all fields."
        )

    return render(
        request,
        "store/contact.html"
    )
