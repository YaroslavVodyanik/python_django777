from django.contrib.auth.models import Permission, User
from django.test import TestCase
from django.urls import reverse

from .models import Order, Product


class OrderDetailViewTestCase(TestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.user = User.objects.create_user(
            username="order-viewer",
            password="test-password",
        )
        permission = Permission.objects.get(codename="view_order")
        cls.user.user_permissions.add(permission)

    @classmethod
    def tearDownClass(cls):
        cls.user.delete()
        super().tearDownClass()

    def setUp(self):
        self.client.force_login(self.user)
        self.product = Product.objects.create(
            name="Test product",
            price="100.00",
        )
        self.order = Order.objects.create(
            delivery_address="Test delivery address",
            promocode="TESTPROMO",
            user=self.user,
        )
        self.order.products.add(self.product)

    def tearDown(self):
        self.order.delete()
        self.product.delete()

    def test_order_details(self):
        response = self.client.get(
            reverse("shopapp:order_details", kwargs={"pk": self.order.pk}),
        )

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "shopapp/order_detail.html")
        self.assertContains(response, self.order.delivery_address)
        self.assertContains(response, self.order.promocode)
        self.assertEqual(response.context["object"].pk, self.order.pk)


class OrdersExportTestCase(TestCase):
    fixtures = [
        "users.json",
        "products.json",
        "orders.json",
    ]

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.user = User.objects.create_user(
            username="orders-exporter",
            password="test-password",
            is_staff=True,
        )

    @classmethod
    def tearDownClass(cls):
        cls.user.delete()
        super().tearDownClass()

    def setUp(self):
        self.client.force_login(self.user)

    def test_orders_export(self):
        response = self.client.get(reverse("shopapp:orders_export"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {
                "orders": [
                    {
                        "id": 301,
                        "delivery_address": "Fixture delivery address 1",
                        "promocode": "PROMO1",
                        "user_id": 101,
                        "products": [201, 202],
                    },
                    {
                        "id": 302,
                        "delivery_address": "Fixture delivery address 2",
                        "promocode": "PROMO2",
                        "user_id": 102,
                        "products": [202],
                    },
                ],
            },
        )
