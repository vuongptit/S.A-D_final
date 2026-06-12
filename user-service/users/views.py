import logging

import requests
from django.conf import settings
from django.contrib.auth import get_user_model
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.views import TokenObtainPairView

from .models import Address
from .serializers import (
    AddressSerializer,
    UserMeSerializer,
    UserProfileUpdateSerializer,
    UserRegisterSerializer,
)

User = get_user_model()
logger = logging.getLogger(__name__)


class RegisterView(generics.CreateAPIView):
    serializer_class = UserRegisterSerializer
    permission_classes = [permissions.AllowAny]

    def perform_create(self, serializer):
        user = serializer.save()
        self._create_cart_for_user(user)

    def _create_cart_for_user(self, user):
        url = f"{settings.CART_SERVICE_BASE_URL}/api/cart/internal/create"
        headers = {"X-Internal-Api-Key": settings.INTERNAL_API_KEY}
        payload = {"user_id": user.id}
        try:
            requests.post(url, json=payload, headers=headers, timeout=5)
        except requests.RequestException:
            logger.warning("Failed to create cart for user_id=%s", user.id)


class EmailTokenObtainPairSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token["user_id"] = user.id
        token["email"] = user.email
        token["role"] = user.role
        token["full_name"] = user.full_name
        return token

    def validate(self, attrs):
        data = super().validate(attrs)
        user = self.user
        data["user"] = {
            "id": user.id,
            "email": user.email,
            "full_name": user.full_name,
            "role": user.role,
        }
        return data


class LoginView(TokenObtainPairView):
    serializer_class = EmailTokenObtainPairSerializer
    permission_classes = [permissions.AllowAny]


class MeView(generics.RetrieveAPIView):
    serializer_class = UserMeSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user


class ProfileUpdateView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def patch(self, request):
        serializer = UserProfileUpdateSerializer(instance=request.user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(UserMeSerializer(request.user).data, status=status.HTTP_200_OK)


class AddressListCreateView(generics.ListCreateAPIView):
    serializer_class = AddressSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Address.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        is_default = serializer.validated_data.get("is_default", False)
        if is_default:
            Address.objects.filter(user=self.request.user, is_default=True).update(is_default=False)
        serializer.save(user=self.request.user)


class AddressDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = AddressSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Address.objects.filter(user=self.request.user)

    def perform_update(self, serializer):
        is_default = serializer.validated_data.get("is_default")
        if is_default is True:
            Address.objects.filter(user=self.request.user, is_default=True).exclude(
                id=serializer.instance.id
            ).update(is_default=False)
        serializer.save()


class AddressSetDefaultView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        address = Address.objects.filter(id=pk, user=request.user).first()
        if address is None:
            return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)
        Address.objects.filter(user=request.user, is_default=True).exclude(id=address.id).update(
            is_default=False
        )
        if not address.is_default:
            address.is_default = True
            address.save(update_fields=["is_default"])
        return Response(AddressSerializer(address).data, status=status.HTTP_200_OK)


class InternalAIUserExportView(APIView):
    permission_classes = []

    def get(self, request):
        if request.headers.get("X-Internal-Api-Key") != settings.INTERNAL_API_KEY:
            return Response({"detail": "Forbidden."}, status=status.HTTP_403_FORBIDDEN)
        users = (
            User.objects.filter(role="CUSTOMER", is_active=True)
            .select_related("profile")
            .prefetch_related("addresses")
            .order_by("id")
        )
        return Response([self._serialize(user) for user in users], status=status.HTTP_200_OK)

    def _serialize(self, user):
        profile = getattr(user, "profile", None)
        address = next((item for item in user.addresses.all() if item.is_default), None)
        return {
            "id": user.id,
            "email": user.email,
            "full_name": user.full_name,
            "phone": user.phone,
            "avatar_url": user.avatar_url,
            "role": user.role,
            "gender": profile.gender if profile else None,
            "date_of_birth": profile.date_of_birth.isoformat() if profile and profile.date_of_birth else None,
            "bio": profile.bio if profile else None,
            "city": address.province if address else None,
            "district": address.district if address else None,
            "created_at": user.created_at.isoformat(),
        }
