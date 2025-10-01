from rest_framework.permissions import BasePermission, SAFE_METHODS
from .models import GroupMembership, Group, Photo

class IsGroupMember(BasePermission):
    def has_object_permission(self, request, view, obj):
        group = obj if isinstance(obj, Group) else getattr(obj, 'group', None)
        if not group:
            return False
        return GroupMembership.objects.filter(group=group, user=request.user).exists()

class IsGroupAdmin(BasePermission):
    def has_object_permission(self, request, view, obj):
        group = obj if isinstance(obj, Group) else getattr(obj, 'group', None)
        if not group:
            return False
        return GroupMembership.objects.filter(group=group, user=request.user, is_admin=True).exists()

class IsOwnerOrReadOnly(BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return True
        owner = getattr(obj, 'user', None)
        return owner == request.user
