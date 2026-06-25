import csv

from django.contrib import admin
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.db.models import QuerySet
from django.db import transaction
from django.http import HttpRequest, HttpResponseRedirect
from django.shortcuts import render
from django.urls import path, reverse

from .forms import CSVImportForm
from .models import Product, Order, ProductImage
from .admin_mixins import ExportAsCSVMixin


class OrderInline(admin.TabularInline):
    model = Product.orders.through


class ProductInline(admin.StackedInline):
    model = ProductImage


@admin.action(description="Archive products")
def mark_archived(modeladmin: admin.ModelAdmin, request: HttpRequest, queryset: QuerySet):
    queryset.update(archived=True)


@admin.action(description="Unarchive products")
def mark_unarchived(modeladmin: admin.ModelAdmin, request: HttpRequest, queryset: QuerySet):
    queryset.update(archived=False)


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin, ExportAsCSVMixin):
    actions = [
        mark_archived,
        mark_unarchived,
        "export_csv",
    ]
    inlines = [
        OrderInline,
        ProductInline,
    ]
    # list_display = "pk", "name", "description", "price", "discount"
    list_display = "pk", "name", "description_short", "price", "discount", "archived"
    list_display_links = "pk", "name"
    ordering = "-name", "pk"
    search_fields = "name", "description"
    fieldsets = [
        (None, {
           "fields": ("name", "description"),
        }),
        ("Price options", {
            "fields": ("price", "discount"),
            "classes": ("wide", "collapse"),
        }),
        ("Images", {
            "fields": ("preview", ),
        }),
        ("Extra options", {
            "fields": ("archived",),
            "classes": ("collapse",),
            "description": "Extra options. Field 'archived' is for soft delete",
        })
    ]

    def description_short(self, obj: Product) -> str:
        if len(obj.description) < 48:
            return obj.description
        return obj.description[:48] + "..."


# admin.site.register(Product, ProductAdmin)


# class ProductInline(admin.TabularInline):
class ProductInline(admin.StackedInline):
    model = Order.products.through


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    change_list_template = "shopapp/orders_changelist.html"
    inlines = [
        ProductInline,
    ]
    list_display = "delivery_address", "promocode", "created_at", "user_verbose"

    def get_urls(self):
        custom_urls = [
            path(
                "import-csv/",
                self.admin_site.admin_view(self.import_csv),
                name="shopapp_order_import_csv",
            ),
        ]
        return custom_urls + super().get_urls()

    def import_csv(self, request: HttpRequest):
        if request.method == "POST":
            form = CSVImportForm(request.POST, request.FILES)
            if form.is_valid():
                try:
                    imported_count = self._import_orders(form.cleaned_data["csv_file"])
                except (UnicodeDecodeError, csv.Error, ValueError) as error:
                    form.add_error("csv_file", str(error))
                else:
                    self.message_user(
                        request,
                        f"Successfully imported {imported_count} orders.",
                        messages.SUCCESS,
                    )
                    return HttpResponseRedirect(reverse("admin:shopapp_order_changelist"))
        else:
            form = CSVImportForm()

        context = {
            **self.admin_site.each_context(request),
            "opts": self.model._meta,
            "form": form,
            "title": "Import orders from CSV",
        }
        return render(request, "admin/csv_form.html", context)

    @staticmethod
    @transaction.atomic
    def _import_orders(csv_file):
        text_file = csv_file.read().decode("utf-8-sig").splitlines()
        reader = csv.DictReader(text_file)
        required_columns = {"user_id", "delivery_address", "promocode", "product_ids"}
        if not reader.fieldnames or not required_columns.issubset(reader.fieldnames):
            raise ValueError(
                "CSV columns must include: user_id, delivery_address, promocode, product_ids."
            )

        imported_count = 0
        user_model = get_user_model()
        for row_number, row in enumerate(reader, start=2):
            try:
                user = user_model.objects.get(pk=int(row["user_id"]))
                product_ids = [
                    int(value.strip())
                    for value in row["product_ids"].split(";")
                    if value.strip()
                ]
                if not product_ids:
                    raise ValueError("at least one product ID is required")
                products = list(Product.objects.filter(pk__in=product_ids))
                if len(products) != len(set(product_ids)):
                    raise ValueError("one or more products do not exist")
            except (TypeError, ValueError, user_model.DoesNotExist) as error:
                raise ValueError(f"Invalid data on row {row_number}: {error}") from error

            order = Order.objects.create(
                user=user,
                delivery_address=row["delivery_address"],
                promocode=row["promocode"],
            )
            order.products.set(products)
            imported_count += 1

        return imported_count

    def get_queryset(self, request):
        return Order.objects.select_related("user").prefetch_related("products")

    def user_verbose(self, obj: Order) -> str:
        return obj.user.first_name or obj.user.username
