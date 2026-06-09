from time import monotonic

from django.conf import settings
from django.http import HttpResponse


class ThrottlingMiddleware:
    last_request_by_ip = {}

    def __init__(self, get_response):
        self.get_response = get_response
        self.timeout = getattr(settings, "THROTTLE_TIMEOUT_SECONDS", 1)

    def __call__(self, request):
        ip_address = self.get_client_ip(request)
        now = monotonic()
        last_request_time = self.last_request_by_ip.get(ip_address)

        if (
            last_request_time is not None
            and now - last_request_time < self.timeout
        ):
            return HttpResponse(
                "Too many requests. Please try again later.",
                status=429,
            )

        self.last_request_by_ip[ip_address] = now
        return self.get_response(request)

    @staticmethod
    def get_client_ip(request):
        forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
        if forwarded_for:
            return forwarded_for.split(",")[0].strip()
        return request.META.get("REMOTE_ADDR", "")
