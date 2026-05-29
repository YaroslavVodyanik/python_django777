from django.contrib import admin

from .models import Order, Product


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = "name", "price", "discount", "archived", "created_at"
    list_filter = "archived", "created_at"
    search_fields = "name", "description"


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = "id", "user", "promocode", "created_at"
    list_filter = "created_at", "products"
    search_fields = "delivery_address", "promocode", "user__username"
    filter_horizontal = ("products",)
