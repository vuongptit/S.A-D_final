from rest_framework.permissions import BasePermission, SAFE_METHODS


def _is_admin_or_staff(user):
    if not user or not user.is_authenticated:
        return False
    role = getattr(user, "role", None)
    if role in {"ADMIN", "STAFF"}:
        return True
    return bool(getattr(user, "is_staff", False) or getattr(user, "is_superuser", False))


class IsAdminOrStaff(BasePermission):
    def has_permission(self, request, view):
        return _is_admin_or_staff(request.user)


class IsAdminStaffOrReadOnly(BasePermission):
    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True
        return _is_admin_or_staff(request.user)
