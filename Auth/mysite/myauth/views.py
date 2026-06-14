from django.contrib.auth.views import LogoutView
from django.http import HttpResponse
from django.urls import reverse_lazy


COOKIE_NAME = "favorite_color"
COOKIE_DEFAULT_VALUE = "cookie value is not set"
COOKIE_VALUE = "blue"

SESSION_KEY = "favorite_food"
SESSION_DEFAULT_VALUE = "session value is not set"
SESSION_VALUE = "pizza"


class MyLogoutView(LogoutView):
    next_page = reverse_lazy("myauth:login")


def get_cookie(request):
    value = request.COOKIES.get(COOKIE_NAME, COOKIE_DEFAULT_VALUE)
    return HttpResponse(f"{COOKIE_NAME}: {value}")


def set_cookie(request):
    response = HttpResponse(f"{COOKIE_NAME} was set to {COOKIE_VALUE}")
    response.set_cookie(COOKIE_NAME, COOKIE_VALUE)
    return response


def get_session(request):
    value = request.session.get(SESSION_KEY, SESSION_DEFAULT_VALUE)
    return HttpResponse(f"{SESSION_KEY}: {value}")


def set_session(request):
    request.session[SESSION_KEY] = SESSION_VALUE
    return HttpResponse(f"{SESSION_KEY} was set to {SESSION_VALUE}")
