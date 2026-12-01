from decimal import Decimal

from django.shortcuts import render, get_object_or_404, redirect
from .models import Product, Category

from django.shortcuts import render, get_object_or_404
from .models import Product, Category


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


def shop(request):
    products = Product.objects.filter(
        is_available=True
    ).select_related("category")

    categories = Category.objects.all()

    # Search products by name
    search_query = request.GET.get("q", "")

    if search_query:
        products = products.filter(name__icontains=search_query)

    # Filter products by category
    category_id = request.GET.get("category", "")

    if category_id:
        products = products.filter(category_id=category_id)

    context = {
        "products": products,
        "categories": categories,
        "search_query": search_query,
        "selected_category": category_id,
    }

    return render(request, "store/shop.html", context)

def product_detail(request, slug):
    product = get_object_or_404(
        Product,
        slug=slug,
        is_available=True
    )

    context = {
        "product": product,
    }

    return render(
        request,
        "store/product_detail.html",
        context
    )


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

        request.session["cart"] = cart
        request.session.modified = True

    return redirect("cart")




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
