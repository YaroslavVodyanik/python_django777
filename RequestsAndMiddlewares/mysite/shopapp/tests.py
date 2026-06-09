from tempfile import TemporaryDirectory

from django.core.files.uploadedfile import SimpleUploadedFile
from django.http import HttpResponse
from django.test import RequestFactory, TestCase, override_settings
from django.urls import reverse

from .middleware import ThrottlingMiddleware


class UploadFileTests(TestCase):
    def setUp(self):
        ThrottlingMiddleware.last_request_by_ip.clear()

    def test_upload_rejects_file_larger_than_1_mb(self):
        large_file = SimpleUploadedFile(
            "large.txt",
            b"a" * (1024 * 1024 + 1),
            content_type="text/plain",
        )

        response = self.client.post(reverse("shopapp:upload_file"), {"file": large_file})

        self.assertEqual(response.status_code, 400)
        self.assertContains(response, "File is too large", status_code=400)

    def test_upload_saves_file_with_allowed_size(self):
        with TemporaryDirectory() as media_root:
            small_file = SimpleUploadedFile(
                "small.txt",
                b"small file",
                content_type="text/plain",
            )

            with override_settings(MEDIA_ROOT=media_root):
                response = self.client.post(
                    reverse("shopapp:upload_file"),
                    {"file": small_file},
                )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Uploaded file")


class ThrottlingMiddlewareTests(TestCase):
    def setUp(self):
        ThrottlingMiddleware.last_request_by_ip.clear()
        self.factory = RequestFactory()

    def test_frequent_requests_from_same_ip_return_429(self):
        middleware = ThrottlingMiddleware(lambda request: HttpResponse("ok"))
        request = self.factory.get("/", REMOTE_ADDR="127.0.0.1")

        first_response = middleware(request)
        second_response = middleware(request)

        self.assertEqual(first_response.status_code, 200)
        self.assertEqual(second_response.status_code, 429)
