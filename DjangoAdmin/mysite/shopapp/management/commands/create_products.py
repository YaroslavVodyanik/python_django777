from decimal import Decimal

from django.core.management import BaseCommand

from shopapp.models import Product


class Command(BaseCommand):
    help = "Create demo products with get_or_create."

    def handle(self, *args, **options):
        products = [
            {
                "name": "Laptop",
                "description": "Portable computer for study and work.",
                "price": Decimal("899.99"),
                "discount": 10,
            },
            {
                "name": "Keyboard",
                "description": "Mechanical keyboard with backlight.",
                "price": Decimal("119.50"),
                "discount": 5,
            },
            {
                "name": "Mouse",
                "description": "Wireless ergonomic mouse.",
                "price": Decimal("49.90"),
                "discount": 0,
            },
        ]

        for product_data in products:
            product, created = Product.objects.get_or_create(
                name=product_data["name"],
                defaults=product_data,
            )
            action = "Created" if created else "Already exists"
            self.stdout.write(f"{action}: {product.name}")
