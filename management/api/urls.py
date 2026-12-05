
from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import (
    ProjectViewSet,
    TaskViewSet,
    CommentViewSet,
)

router = DefaultRouter()

router.register(
    "projects",
    ProjectViewSet,
    basename="api-project"
)

router.register(
    "tasks",
    TaskViewSet,
    basename="api-task"
)

router.register(
    "comments",
    CommentViewSet,
    basename="api-comment"
)

urlpatterns = [
    path("", include(router.urls)),
]
