from django.urls import include, path
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView

from .views import (
    AddressViewSet,
    ChangePasswordView,
    LoginView,
    LogoutView,
    OrderHistoryView,
    ProfileView,
    RegisterView,
)

router = DefaultRouter()
router.register("addresses", AddressViewSet, basename="user-addresses")

urlpatterns = [
    path("register/", RegisterView.as_view({"post": "create"}), name="user-register"),
    path("login/", LoginView.as_view({"post": "create"}), name="user-login"),
    path("logout/", LogoutView.as_view({"post": "create"}), name="user-logout"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token-refresh"),
    path("profile/", ProfileView.as_view({"get": "list", "patch": "partial_update"}), name="user-profile"),
    path("password/change/", ChangePasswordView.as_view({"post": "create"}), name="user-password-change"),
    path("orders/history/", OrderHistoryView.as_view({"get": "list"}), name="order-history"),
    path("", include(router.urls)),
]
