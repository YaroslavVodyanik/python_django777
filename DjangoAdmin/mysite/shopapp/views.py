from django.shortcuts import render
from django.utils import timezone

from .models import Order, Product


def shop_index(request):
    pages = [
        {"title": "products list", "url_name": "shopapp:products_list"},
        {"title": "orders list", "url_name": "shopapp:orders_list"},
    ]
    context = {
        "pages": pages,
        "shop_name": "skillbox shop",
        "now": timezone.now(),
    }
    return render(request, "shopapp/index.html", context)


def products_list(request):
    products = Product.objects.filter(archived=False).order_by("name")
    return render(request, "shopapp/products_list.html", {"products": products})


def orders_list(request):
    orders = (
        Order.objects.select_related("user")
        .prefetch_related("products")
        .order_by("-created_at")
    )
    return render(request, "shopapp/orders_list.html", {"orders": orders})
