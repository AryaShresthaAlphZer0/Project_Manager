
from django.test import TestCase
from django.urls import reverse

from .models import User, Project, Task, Comment


class ProjectModelTest(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="arya",
            email="arya@example.com",
            password="testpassword123"
        )

        self.project = Project.objects.create(
            name="Website Development",
            owner=self.user
        )

    def test_project_creation(self):
        self.assertEqual(
            self.project.name,
            "Website Development"
        )

    def test_project_owner(self):
        self.assertEqual(
            self.project.owner,
            self.user
        )


class TaskModelTest(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="ram",
            email="ram@example.com",
            password="testpassword123"
        )

        self.project = Project.objects.create(
            name="Website",
            owner=self.user
        )

    def test_task_creation(self):
        task = Task.objects.create(
            project=self.project,
            name="Create homepage",
            description="Build homepage"
        )

        self.assertEqual(task.status, Task.Status.TODO)
        self.assertEqual(task.priority, Task.Priority.MEDIUM)


class ProjectViewTest(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="arya",
            password="testpassword123"
        )

        self.project = Project.objects.create(
            name="My Project",
            owner=self.user
        )

    def test_project_list_requires_login(self):
        response = self.client.get(
            reverse("project_list")
        )

        self.assertEqual(response.status_code, 302)

    def test_project_list_authenticated(self):
        self.client.login(
            username="arya",
            password="testpassword123"
        )

        response = self.client.get(
            reverse("project_list")
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "My Project")

    def test_member_can_view_project(self):
        member = User.objects.create_user(
            username="ram",
            password="testpassword123"
        )

        self.project.members.add(member)

        self.client.login(
            username="ram",
            password="testpassword123"
        )

        response = self.client.get(
            reverse(
                "project_detail",
                args=[self.project.id]
            )
        )

        self.assertEqual(response.status_code, 200)

    def test_unrelated_user_cannot_view_project(self):
        other_user = User.objects.create_user(
            username="hari",
            password="testpassword123"
        )

        self.client.login(
            username="hari",
            password="testpassword123"
        )

        response = self.client.get(
            reverse(
                "project_detail",
                args=[self.project.id]
            )
        )

        self.assertEqual(response.status_code, 404)
