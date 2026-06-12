from django.conf import settings
from rest_framework.permissions import BasePermission


class IsAuthenticatedUser(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated)


class HasInternalApiKey(BasePermission):
    def has_permission(self, request, view):
        api_key = request.headers.get("X-Internal-Api-Key")
        return bool(api_key and api_key == settings.INTERNAL_API_KEY)
