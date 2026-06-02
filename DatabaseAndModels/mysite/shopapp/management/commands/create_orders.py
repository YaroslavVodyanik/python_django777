from django.contrib.auth import get_user_model
from django.core.management import BaseCommand, CommandError

from shopapp.models import Order, Product


class Command(BaseCommand):
    help = "Create demo orders with get_or_create and attach existing products."

    def handle(self, *args, **options):
        User = get_user_model()
        user = User.objects.filter(is_superuser=True).first() or User.objects.first()

        if user is None:
            raise CommandError("Create a user first: python manage.py createsuperuser")

        products = list(Product.objects.all())
        if not products:
            raise CommandError("Create products first: python manage.py create_products")

        orders = [
            {
                "delivery_address": "10 Django Street",
                "promocode": "SKILLBOX",
                "product_names": ["Laptop", "Mouse"],
            },
            {
                "delivery_address": "25 Python Avenue",
                "promocode": "",
                "product_names": ["Keyboard"],
            },
        ]

        products_by_name = {product.name: product for product in products}

        for order_data in orders:
            product_names = order_data["product_names"]
            order, created = Order.objects.get_or_create(
                user=user,
                delivery_address=order_data["delivery_address"],
                defaults={"promocode": order_data["promocode"]},
            )
            order.products.set(
                [
                    products_by_name[name]
                    for name in product_names
                    if name in products_by_name
                ]
            )
            action = "Created" if created else "Already exists"
            self.stdout.write(f"{action}: order #{order.pk}")
