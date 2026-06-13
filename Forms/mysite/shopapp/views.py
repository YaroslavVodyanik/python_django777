from timeit import default_timer

from django.contrib.auth.models import Group
from django.http import HttpRequest
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from .forms import OrderForm, ProductForm
from .models import Product, Order


def shop_index(request: HttpRequest):
    products = [
        ('Laptop', 1999),
        ('Desktop', 2999),
        ('Smartphone', 999),
    ]
    context = {
        "time_running": default_timer(),
        "products": products,
    }
    return render(request, 'shopapp/shop-index.html', context=context)


def groups_list(request: HttpRequest):
    context = {
        "groups": Group.objects.prefetch_related('permissions').all(),
    }
    return render(request, 'shopapp/groups-list.html', context=context)


class ProductsListView(ListView):
    model = Product
    context_object_name = "products"
    template_name = "shopapp/products-list.html"

    def get_queryset(self):
        return Product.objects.filter(archived=False)


class ProductDetailsView(DetailView):
    model = Product
    context_object_name = "product"
    template_name = "shopapp/product-details.html"


class ProductCreateView(CreateView):
    model = Product
    form_class = ProductForm
    template_name = "shopapp/product-form.html"
    success_url = reverse_lazy("shopapp:products_list")


class ProductUpdateView(UpdateView):
    model = Product
    form_class = ProductForm
    template_name = "shopapp/product-form.html"

    def get_success_url(self):
        return reverse_lazy("shopapp:product_details", kwargs={"pk": self.object.pk})


class ProductArchiveView(DeleteView):
    model = Product
    template_name = "shopapp/product-confirm-archive.html"
    success_url = reverse_lazy("shopapp:products_list")

    def form_valid(self, form):
        self.object.archived = True
        self.object.save(update_fields=["archived"])
        return redirect(self.get_success_url())


class OrdersListView(ListView):
    model = Order
    context_object_name = "orders"
    template_name = "shopapp/orders-list.html"

    def get_queryset(self):
        return Order.objects.select_related("user").prefetch_related("products")


class OrderDetailsView(DetailView):
    model = Order
    context_object_name = "order"
    template_name = "shopapp/order-details.html"

    def get_queryset(self):
        return Order.objects.select_related("user").prefetch_related("products")


class OrderCreateView(CreateView):
    model = Order
    form_class = OrderForm
    template_name = "shopapp/order-form.html"
    success_url = reverse_lazy("shopapp:orders_list")


class OrderUpdateView(UpdateView):
    model = Order
    form_class = OrderForm
    template_name = "shopapp/order-form.html"

    def get_success_url(self):
        return reverse_lazy("shopapp:order_details", kwargs={"pk": self.object.pk})


class OrderDeleteView(DeleteView):
    model = Order
    template_name = "shopapp/order-confirm-delete.html"
    success_url = reverse_lazy("shopapp:orders_list")
