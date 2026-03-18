from django.urls import include, path
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView

from .views import AddressViewSet, LoginView, OrderHistoryView, ProfileView, RegisterView

router = DefaultRouter()
router.register("addresses", AddressViewSet, basename="user-addresses")

urlpatterns = [
    path("register/", RegisterView.as_view(), name="user-register"),
    path("login/", LoginView.as_view(), name="user-login"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token-refresh"),
    path("profile/", ProfileView.as_view(), name="user-profile"),
    path("orders/history/", OrderHistoryView.as_view(), name="order-history"),
    path("", include(router.urls)),
]
