from rest_framework import permissions


class IsOwner(permissions.BasePermission):
    """Разрешение: доступ только владельцу объекта."""

    def has_object_permission(self, request, view, obj):
        # Объекты должны иметь поле `user`.
        return getattr(obj, "user", None) == request.user
