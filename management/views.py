
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from django.db.models import Q

from .models import User, Project, Task, Comment
from .forms import (
    SignUpForm,
    ProjectForm,
    TaskForm,
    CommentForm,
)


# -------------------------
# AUTHENTICATION
# -------------------------

def signup_view(request):
    if request.method == "POST":
        form = SignUpForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("project_list")

    else:
        form = SignUpForm()

    return render(request, "registration/signup.html", {
        "form": form
    })


def login_view(request):
    if request.method == "POST":
        form = AuthenticationForm(
            request,
            data=request.POST
        )

        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect("project_list")

    else:
        form = AuthenticationForm()

    return render(request, "registration/login.html", {
        "form": form
    })


@login_required
def logout_view(request):
    if request.method == "POST":
        logout(request)
        return redirect("login")

    return redirect("project_list")


@login_required
def profile_view(request):
    return render(request, "profile.html", {
        "user": request.user,
        "projects": (
             Project.objects.filter(owner=request.user)
            .union(Project.objects.filter(members=request.user))
)
    })


# -------------------------
# PROJECT PERMISSIONS
# -------------------------

def get_user_projects(user):
    return Project.objects.filter(
        Q(owner=user) | Q(members=user)
    ).distinct()


def get_user_project(user, project_id):
    return get_object_or_404(
        get_user_projects(user),
        pk=project_id
    )


def is_project_owner(user, project):
    return project.owner_id == user.pk


# -------------------------
# PROJECT CRUD
# -------------------------

@login_required
def project_list(request):
    projects = get_user_projects(request.user)

    return render(request, "projects/project_list.html", {
        "projects": projects
    })


@login_required
def project_create(request):
    if request.method == "POST":
        form = ProjectForm(
            request.POST,
            user=request.user
        )

        if form.is_valid():
            project = form.save(commit=False)
            project.owner = request.user
            project.save()
            form.save_m2m()

            messages.success(request, "Project created successfully.")
            return redirect("project_list")

    else:
        form = ProjectForm(user=request.user)

    return render(request, "projects/project_form.html", {
        "form": form,
        "title": "Create Project"
    })


@login_required
def project_detail(request, project_id):
    project = get_user_project(request.user, project_id)

    tasks = project.tasks.select_related("assignee").all()

    return render(request, "projects/project_detail.html", {
        "project": project,
        "tasks": tasks,
        "is_owner": is_project_owner(request.user, project)
    })


@login_required
def project_update(request, project_id):
    project = get_user_project(request.user, project_id)

    if not is_project_owner(request.user, project):
        messages.error(request, "Only the project owner can edit it.")
        return redirect("project_detail", project_id=project.id)

    if request.method == "POST":
        form = ProjectForm(
            request.POST,
            instance=project,
            user=request.user
        )

        if form.is_valid():
            form.save()
            messages.success(request, "Project updated.")
            return redirect("project_detail", project_id=project.id)

    else:
        form = ProjectForm(
            instance=project,
            user=request.user
        )

    return render(request, "projects/project_form.html", {
        "form": form,
        "title": "Update Project"
    })


@login_required
def project_delete(request, project_id):
    project = get_user_project(request.user, project_id)

    if not is_project_owner(request.user, project):
        messages.error(request, "Only the owner can delete this project.")
        return redirect("project_detail", project_id=project.id)

    if request.method == "POST":
        project.delete()
        messages.success(request, "Project deleted.")
        return redirect("project_list")

    return render(request, "projects/project_confirm_delete.html", {
        "project": project
    })


# -------------------------
# TASK CRUD
# -------------------------

@login_required
def task_create(request, project_id):
    project = get_user_project(request.user, project_id)

    if request.method == "POST":
        form = TaskForm(
            request.POST,
            project=project
        )

        if form.is_valid():
            task = form.save(commit=False)
            task.project = project
            task.save()

            messages.success(request, "Task created.")
            return redirect("project_detail", project_id=project.id)

    else:
        form = TaskForm(project=project)

    return render(request, "tasks/task_form.html", {
        "form": form,
        "title": "Create Task",
        "project": project
    })


@login_required
def task_detail(request, task_id):
    task = get_object_or_404(
        Task.objects.select_related("project", "assignee"),
        pk=task_id
    )

    project = get_user_project(request.user, task.project_id)

    comments = task.comments.select_related("author").all()

    form = CommentForm()

    return render(request, "tasks/task_detail.html", {
        "task": task,
        "comments": comments,
        "form": form,
        "project": project,
        "is_owner": is_project_owner(request.user, project)
    })


@login_required
def task_update(request, task_id):
    task = get_object_or_404(Task, pk=task_id)
    project = get_user_project(request.user, task.project_id)

    if request.method == "POST":
        form = TaskForm(
            request.POST,
            instance=task,
            project=project
        )

        if form.is_valid():
            form.save()
            messages.success(request, "Task updated.")
            return redirect("task_detail", task_id=task.id)

    else:
        form = TaskForm(
            instance=task,
            project=project
        )

    return render(request, "tasks/task_form.html", {
        "form": form,
        "title": "Update Task",
        "project": project
    })


@login_required
def task_delete(request, task_id):
    task = get_object_or_404(Task, pk=task_id)
    project = get_user_project(request.user, task.project_id)

    if not is_project_owner(request.user, project):
        messages.error(request, "Only the project owner can delete tasks.")
        return redirect("task_detail", task_id=task.id)

    if request.method == "POST":
        project_id = project.id
        task.delete()
        messages.success(request, "Task deleted.")
        return redirect("project_detail", project_id=project_id)

    return redirect("task_detail", task_id=task.id)


# -------------------------
# COMMENTS
# -------------------------

@login_required
def add_comment(request, task_id):
    task = get_object_or_404(Task, pk=task_id)

    project = get_user_project(request.user, task.project_id)

    if request.method == "POST":
        form = CommentForm(request.POST)

        if form.is_valid():
            comment = form.save(commit=False)
            comment.task = task
            comment.author = request.user
            comment.save()

            messages.success(request, "Comment added.")

    return redirect("task_detail", task_id=task.id)


# -------------------------
# FILTERING AND SORTING
# -------------------------

@login_required
def task_filter(request, project_id):
    project = get_user_project(request.user, project_id)

    tasks = project.tasks.select_related("assignee").all()

    status = request.GET.get("status")
    priority = request.GET.get("priority")
    assignee = request.GET.get("assignee")
    due_date = request.GET.get("due_date")
    sort = request.GET.get("sort", "created_at")

    if status:
        tasks = tasks.filter(status=status)

    if priority:
        tasks = tasks.filter(priority=priority)

    if assignee:
        tasks = tasks.filter(assignee_id=assignee)

    if due_date:
        tasks = tasks.filter(due_date=due_date)

    allowed_sorting = [
        "created_at",
        "-created_at",
        "due_date",
        "-due_date",
        "priority",
        "-priority",
    ]

    if sort not in allowed_sorting:
        sort = "created_at"

    tasks = tasks.order_by(sort)

    return render(request, "projects/project_detail.html", {
        "project": project,
        "tasks": tasks,
        "is_owner": is_project_owner(request.user, project)
    })
