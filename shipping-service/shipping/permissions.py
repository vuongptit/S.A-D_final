from django.conf import settings
from rest_framework import permissions

from .models import Shipment


class IsAuthenticatedUser(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated


class IsAdminOrStaff(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.is_staff


class IsOwnerOrAdminStaff(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated

    def has_object_permission(self, request, view, obj):
        if not request.user or not request.user.is_authenticated:
            return False
        if request.user.is_staff:
            return True
        if isinstance(obj, Shipment):
            return obj.user_id == request.user.id
        return False


class HasInternalApiKey(permissions.BasePermission):
    def has_permission(self, request, view):
        configured_key = settings.INTERNAL_API_KEY
        provided_key = request.headers.get("X-Internal-Api-Key", "")
        return bool(configured_key) and provided_key == configured_key

