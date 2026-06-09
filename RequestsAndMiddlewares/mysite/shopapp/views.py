from django.conf import settings
from django.core.files.storage import FileSystemStorage
from django.shortcuts import render
from django.utils import timezone

from .models import Order, Product


MAX_UPLOAD_SIZE = 1024 * 1024


def shop_index(request):
    pages = [
        {"title": "products list", "url_name": "shopapp:products_list"},
        {"title": "orders list", "url_name": "shopapp:orders_list"},
        {"title": "upload file", "url_name": "shopapp:upload_file"},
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


def upload_file(request):
    context = {"max_size_mb": MAX_UPLOAD_SIZE // (1024 * 1024)}

    if request.method == "POST":
        uploaded_file = request.FILES.get("file")

        if uploaded_file is None:
            context["error"] = "Choose a file to upload."
            return render(request, "shopapp/upload_file.html", context, status=400)

        if uploaded_file.size > MAX_UPLOAD_SIZE:
            context["error"] = "File is too large. Maximum size is 1 MB."
            return render(request, "shopapp/upload_file.html", context, status=400)

        storage = FileSystemStorage(location=settings.MEDIA_ROOT)
        filename = storage.save(uploaded_file.name, uploaded_file)
        context["uploaded_url"] = settings.MEDIA_URL + filename
        context["uploaded_name"] = filename

    return render(request, "shopapp/upload_file.html", context)
