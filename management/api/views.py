
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from django.db.models import Q
from management.models import Project, Task, Comment
from .serializers import (
    ProjectSerializer,
    TaskSerializer,
    CommentSerializer,
)
from .permissions import IsProjectOwnerOrReadOnly


class ProjectViewSet(viewsets.ModelViewSet):

    serializer_class = ProjectSerializer
    permission_classes = [
        IsAuthenticated,
        IsProjectOwnerOrReadOnly
    ]


    def get_queryset(self):
        return Project.objects.filter(
            Q(owner=self.request.user) |
            Q(members=self.request.user)
        ).distinct()

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class TaskViewSet(viewsets.ModelViewSet):

    serializer_class = TaskSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Task.objects.filter(
            Q(project__owner=self.request.user) |
            Q(project__members=self.request.user)
        ).distinct()

    def perform_create(self, serializer):
        project = serializer.validated_data["project"]

        if not (
            project.owner_id == self.request.user.pk
            or project.members.filter(
                pk=self.request.user.pk
            ).exists()
        ):
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied(
                "You are not a member of this project."
            )

        serializer.save()


class CommentViewSet(viewsets.ModelViewSet):

    serializer_class = CommentSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Comment.objects.filter(
            Q(task__project__owner=self.request.user) |
            Q(task__project__members=self.request.user)
        ).distinct()

    def perform_create(self, serializer):
        task = serializer.validated_data["task"]

        project = task.project

        if not (
            project.owner_id == self.request.user.pk
            or project.members.filter(
                pk=self.request.user.pk
            ).exists()
        ):
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied(
                "You cannot comment on this task."
            )

        serializer.save(author=self.request.user)
