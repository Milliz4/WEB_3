from rest_framework.permissions import BasePermission, SAFE_METHODS

from products.models import Profile


def is_staff(user):
    # сотрудник - это суперюзер или пользователь с ролью «Администратор» в профиле
    if not user.is_authenticated:
        return False
    if user.is_superuser:
        return True
    return user.profile.role == Profile.Role.administrator# Profile создаётся сигналом post_save из models

class IsStaffOrReadOnly(BasePermission):
    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True

        return is_staff(request.user)