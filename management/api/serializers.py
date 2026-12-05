
from rest_framework import serializers

from management.models import User, Project, Task, Comment


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("id", "username", "email")


class ProjectSerializer(serializers.ModelSerializer):
    owner = UserSerializer(read_only=True)

    members = serializers.PrimaryKeyRelatedField(
        many=True,
        queryset=User.objects.all(),
        required=False
    )

    class Meta:
        model = Project
        fields = (
            "id",
            "name",
            "description",
            "owner",
            "members",
            "created_at",
        )
        read_only_fields = ("id", "owner", "created_at")


class TaskSerializer(serializers.ModelSerializer):
    project = serializers.PrimaryKeyRelatedField(
        queryset=Project.objects.all()
    )

    assignee = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(),
        required=False,
        allow_null=True
    )

    class Meta:
        model = Task
        fields = (
            "id",
            "project",
            "name",
            "description",
            "status",
            "priority",
            "due_date",
            "assignee",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_at", "updated_at")

    def validate(self, attrs):
        project = attrs.get(
            "project",
            getattr(self.instance, "project", None)
        )

        assignee = attrs.get(
            "assignee",
            getattr(self.instance, "assignee", None)
        )

        if assignee and project:
            allowed_users = project.members.all()

            if project.owner_id == assignee.pk:
                return attrs

            if not allowed_users.filter(pk=assignee.pk).exists():
                raise serializers.ValidationError({
                    "assignee": "User must be a project owner or member."
                })

        return attrs


class CommentSerializer(serializers.ModelSerializer):
    author = UserSerializer(read_only=True)

    class Meta:
        model = Comment
        fields = (
            "id",
            "task",
            "author",
            "text",
            "created_at",
        )
        read_only_fields = ("id", "author", "created_at")
