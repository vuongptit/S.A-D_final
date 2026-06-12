from rest_framework import permissions
from .models import Order, OrderStatus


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
        
        if isinstance(obj, Order):
            return obj.user_id == request.user.id
        
        return False


class CanCancelOrder(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated

    def has_object_permission(self, request, view, obj):
        if not request.user or not request.user.is_authenticated:
            return False
        
        if isinstance(obj, Order):
            if request.user.is_staff:
                return obj.can_be_cancelled_by_admin_staff()
            if obj.user_id == request.user.id:
                return obj.can_be_cancelled_by_customer()
        
        return False
