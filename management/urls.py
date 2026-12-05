
from django.urls import path

from . import views

urlpatterns = [

    # Authentication
    path("signup/", views.signup_view, name="signup"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("profile/", views.profile_view, name="profile"),

    # Projects
    path("projects/", views.project_list, name="project_list"),
    path("projects/create/", views.project_create, name="project_create"),

    path(
        "projects/<int:project_id>/",
        views.project_detail,
        name="project_detail"
    ),

    path(
        "projects/<int:project_id>/edit/",
        views.project_update,
        name="project_update"
    ),

    path(
        "projects/<int:project_id>/delete/",
        views.project_delete,
        name="project_delete"
    ),

    # Tasks
    path(
        "projects/<int:project_id>/tasks/create/",
        views.task_create,
        name="task_create"
    ),

    path(
        "tasks/<int:task_id>/",
        views.task_detail,
        name="task_detail"
    ),

    path(
        "tasks/<int:task_id>/edit/",
        views.task_update,
        name="task_update"
    ),

    path(
        "tasks/<int:task_id>/delete/",
        views.task_delete,
        name="task_delete"
    ),

    # Comments
    path(
        "tasks/<int:task_id>/comments/",
        views.add_comment,
        name="add_comment"
    ),

    # Filtering
    path(
        "projects/<int:project_id>/tasks/filter/",
        views.task_filter,
        name="task_filter"
    ),
]
