from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from rest_framework_simplejwt.authentication import JWTAuthentication

from apps.orders.models import Order
from core.utils import get_fresh_response_payload

from .models import Address
from .serializers import (
    AddressSerializer,
    ChangePasswordSerializer,
    LoginSerializer,
    LogoutSerializer,
    RegisterSerializer,
    UserSerializer,
    UserUpdateSerializer,
)


class LoginView(viewsets.ViewSet):
    permission_classes = [AllowAny]

    def create(self, request):
        response_payload = get_fresh_response_payload()

        serializer = LoginSerializer(data=request.data)

        if serializer.is_valid():
            data = serializer.validated_data

            response_payload["messages"] = ["Login successful"]
            response_payload["data"] = {
                "access": data["access"],
                "refresh": data["refresh"],
                "username": data["user"].username
            }

            return Response(response_payload, status=status.HTTP_200_OK)

        response_payload["messages"] = ["Login failed"]
        response_payload["errors"] = serializer.errors
        return Response(response_payload, status=status.HTTP_400_BAD_REQUEST)

# 🔐 Register
class RegisterView(viewsets.ViewSet):
    permission_classes = [permissions.AllowAny]

    def create(self, request):
        response_payload = get_fresh_response_payload()
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            response_payload["messages"] = ["User registered successfully"]
            response_payload["data"] = serializer.data
            return Response(response_payload, status=status.HTTP_201_CREATED)

        response_payload["messages"] = ["Validation failed"]
        response_payload["errors"] = serializer.errors
        return Response(response_payload, status=status.HTTP_400_BAD_REQUEST)




# 👤 Profile
class ProfileView(viewsets.ViewSet):
    permission_classes = [permissions.IsAuthenticated]
    authentication_classes = [JWTAuthentication]

    def list(self, request):
        response_payload = get_fresh_response_payload()
        serializer = UserSerializer(request.user)
        response_payload["messages"] = ["Profile fetched successfully"]
        response_payload["data"] = serializer.data
        return Response(response_payload, status=status.HTTP_200_OK)

    def partial_update(self, request):
        response_payload = get_fresh_response_payload()
        serializer = UserUpdateSerializer(request.user, data=request.data, partial=True)

        if serializer.is_valid():
            serializer.save()
            response_payload["messages"] = ["Profile updated successfully"]
            response_payload["data"] = UserSerializer(request.user).data
            return Response(response_payload, status=status.HTTP_200_OK)

        response_payload["messages"] = ["Validation failed"]
        response_payload["errors"] = serializer.errors
        return Response(response_payload, status=status.HTTP_400_BAD_REQUEST)


class ChangePasswordView(viewsets.ViewSet):
    permission_classes = [permissions.IsAuthenticated]
    authentication_classes = [JWTAuthentication]

    def create(self, request):
        response_payload = get_fresh_response_payload()
        serializer = ChangePasswordSerializer(data=request.data, context={"request": request})

        if serializer.is_valid():
            serializer.save()
            response_payload["messages"] = ["Password changed successfully"]
            return Response(response_payload, status=status.HTTP_200_OK)

        response_payload["messages"] = ["Validation failed"]
        response_payload["errors"] = serializer.errors
        return Response(response_payload, status=status.HTTP_400_BAD_REQUEST)


class LogoutView(viewsets.ViewSet):
    permission_classes = [permissions.IsAuthenticated]
    authentication_classes = [JWTAuthentication]

    def create(self, request):
        response_payload = get_fresh_response_payload()
        serializer = LogoutSerializer(data=request.data)

        if serializer.is_valid():
            blacklisted = serializer.save()
            if blacklisted:
                response_payload["messages"] = ["Logout successful"]
            else:
                response_payload["messages"] = [
                    "Logout successful. Enable token_blacklist app to invalidate refresh tokens server-side"
                ]
            return Response(response_payload, status=status.HTTP_200_OK)

        response_payload["messages"] = ["Validation failed"]
        response_payload["errors"] = serializer.errors
        return Response(response_payload, status=status.HTTP_400_BAD_REQUEST)


# 🏠 Address CRUD ViewSet
class AddressViewSet(viewsets.ViewSet):
    permission_classes = [permissions.IsAuthenticated]
    authentication_classes = [JWTAuthentication]
    serializer_class = AddressSerializer

    def list(self, request):
        response_payload = get_fresh_response_payload()
        addresses = Address.objects.filter(user=request.user)
        serializer = AddressSerializer(addresses, many=True)
        response_payload["messages"] = ["Addresses fetched successfully"]
        response_payload["data"] = serializer.data
        return Response(response_payload, status=status.HTTP_200_OK)

    def create(self, request):
        response_payload = get_fresh_response_payload()
        serializer = AddressSerializer(data=request.data)
        if serializer.is_valid():
            if serializer.validated_data.get("is_default"):
                Address.objects.filter(user=request.user, is_default=True).update(is_default=False)
            serializer.save(user=request.user)
            response_payload["messages"] = ["Address created successfully"]
            response_payload["data"] = serializer.data
            return Response(response_payload, status=status.HTTP_201_CREATED)

        response_payload["messages"] = ["Validation failed"]
        response_payload["errors"] = serializer.errors
        return Response(response_payload, status=status.HTTP_400_BAD_REQUEST)

    def partial_update(self, request, pk=None):
        response_payload = get_fresh_response_payload()
        address_id = pk or request.data.get("id")

        if not address_id:
            response_payload["messages"] = ["Address ID is required"]
            return Response(response_payload, status=status.HTTP_400_BAD_REQUEST)

        try:
            address = Address.objects.get(id=address_id, user=request.user)
        except Address.DoesNotExist:
            response_payload["messages"] = ["Address not found"]
            return Response(response_payload, status=status.HTTP_404_NOT_FOUND)

        serializer = AddressSerializer(address, data=request.data, partial=True)

        if serializer.is_valid():
            if serializer.validated_data.get("is_default"):
                Address.objects.filter(user=request.user, is_default=True).exclude(id=address.id).update(is_default=False)
            serializer.save()
            response_payload["messages"] = ["Address updated successfully"]
            response_payload["data"] = serializer.data
            return Response(response_payload, status=status.HTTP_200_OK)

        response_payload["messages"] = ["Validation failed"]
        response_payload["errors"] = serializer.errors
        return Response(response_payload, status=status.HTTP_400_BAD_REQUEST)

    def destroy(self, request, pk=None):
        response_payload = get_fresh_response_payload()
        address_id = pk or request.data.get("id")

        if not address_id:
            response_payload["messages"] = ["Address ID is required"]
            return Response(response_payload, status=status.HTTP_400_BAD_REQUEST)

        try:
            address = Address.objects.get(id=address_id, user=request.user)
        except Address.DoesNotExist:
            response_payload["messages"] = ["Address not found"]
            return Response(response_payload, status=status.HTTP_404_NOT_FOUND)

        address.delete()
        response_payload["messages"] = ["Address deleted successfully"]
        return Response(response_payload, status=status.HTTP_200_OK)

    def retrieve(self, request, pk=None):
        response_payload = get_fresh_response_payload()

        try:
            address = Address.objects.get(id=pk, user=request.user)
        except Address.DoesNotExist:
            response_payload["messages"] = ["Address not found"]
            return Response(response_payload, status=status.HTTP_404_NOT_FOUND)

        serializer = AddressSerializer(address)
        response_payload["messages"] = ["Address fetched successfully"]
        response_payload["data"] = serializer.data
        return Response(response_payload, status=status.HTTP_200_OK)

    @action(detail=True, methods=["post"], url_path="set-default")
    def set_default(self, request, pk=None):
        response_payload = get_fresh_response_payload()

        try:
            address = Address.objects.get(id=pk, user=request.user)
        except Address.DoesNotExist:
            response_payload["messages"] = ["Address not found"]
            return Response(response_payload, status=status.HTTP_404_NOT_FOUND)

        Address.objects.filter(user=request.user, is_default=True).exclude(id=address.id).update(is_default=False)
        address.is_default = True
        address.save(update_fields=["is_default"])

        response_payload["messages"] = ["Default address updated successfully"]
        response_payload["data"] = AddressSerializer(address).data
        return Response(response_payload, status=status.HTTP_200_OK)


class OrderHistoryView(viewsets.ViewSet):
    permission_classes = [permissions.IsAuthenticated]
    authentication_classes = [JWTAuthentication]

    def list(self, request):
        response_payload = get_fresh_response_payload()
        orders = Order.objects.filter(user=request.user).order_by("-created_at")

        response_payload["messages"] = ["Order history fetched successfully"]
        response_payload["data"] = [
            {
                "id": order.id,
                "status": order.status,
                "total_amount": str(order.total_amount),
                "created_at": order.created_at,
            }
            for order in orders
        ]
        return Response(response_payload, status=status.HTTP_200_OK)