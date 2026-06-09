from django.contrib import admin

from .models import Order, Product


class OrderInline(admin.TabularInline):
    model = Order.products.through
    extra = 0


@admin.action(description="Archive selected products")
def archive_products(modeladmin, request, queryset):
    queryset.update(archived=True)


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = "name", "price", "discount", "archived", "created_at"
    list_filter = "archived", "created_at"
    search_fields = "name", "description", "price", "discount"
    fieldsets = (
        (
            None,
            {
                "fields": ("name", "description"),
            },
        ),
        (
            "Price options",
            {
                "fields": ("price", "discount"),
            },
        ),
        (
            "Extra options",
            {
                "classes": ("collapse",),
                "fields": ("archived",),
            },
        ),
    )
    inlines = (OrderInline,)
    actions = (archive_products,)


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = "id", "user", "promocode", "created_at"
    list_filter = "created_at", "products"
    search_fields = "delivery_address", "promocode", "user__username"
    filter_horizontal = ("products",)
