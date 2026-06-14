from django.contrib.auth.views import LoginView
from django.urls import path

from .views import get_cookie, get_session, set_cookie, set_session, MyLogoutView


app_name = "myauth"

urlpatterns = [
    path(
        "login/",
        LoginView.as_view(
            template_name="myauth/login.html",
            redirect_authenticated_user=True,
        ),
        name="login",
    ),
    path("logout/", MyLogoutView.as_view(), name="logout"),
    path("get-cookie/", get_cookie, name="get-cookie"),
    path("set-cookie/", set_cookie, name="set-cookie"),
    path("get-session/", get_session, name="get-session"),
    path("set-session/", set_session, name="set-session"),
]
