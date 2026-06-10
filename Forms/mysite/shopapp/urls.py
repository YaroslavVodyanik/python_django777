from django.urls import path

from .views import (
    order_create,
    orders_list,
    product_create,
    products_list,
    groups_list,
    shop_index,
)

app_name = "shopapp"

urlpatterns = [
    path("", shop_index, name="index"),
    path("groups/", groups_list, name="groups_list"),
    path("products/", products_list, name="products_list"),
    path("products/create/", product_create, name="product_create"),
    path("orders/", orders_list, name="orders_list"),
    path("orders/create/", order_create, name="order_create"),
]
