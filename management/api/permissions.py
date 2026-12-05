
from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsProjectOwnerOrReadOnly(BasePermission):

    def has_object_permission(self, request, view, obj):

        if request.method in SAFE_METHODS:
            return (
                obj.owner_id == request.user.pk
                or obj.members.filter(pk=request.user.pk).exists()
            )

        return obj.owner_id == request.user.pk
