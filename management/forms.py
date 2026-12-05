
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.db.models import Q

from .models import User, Project, Task, Comment


class SignUpForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email")


class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = ("name", "description", "members")
        widgets = {
            "description": forms.Textarea(attrs={"rows": 3}),
            "members": forms.CheckboxSelectMultiple(),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)

        if user is not None:
            self.fields["members"].queryset = User.objects.exclude(
                pk=user.pk
            )


class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = (
            "name",
            "description",
            "status",
            "priority",
            "due_date",
            "assignee",
        )

        widgets = {
            "description": forms.Textarea(attrs={"rows": 3}),
            "due_date": forms.DateInput(attrs={"type": "date"}),
        }

    def __init__(self, *args, project=None, **kwargs):
        super().__init__(*args, **kwargs)

        if project is not None:
            self.fields["assignee"].queryset = User.objects.filter(
                Q(pk=project.owner_id) | Q(projects=project)
            ).distinct()


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ("text",)

        widgets = {
            "text": forms.Textarea(
                attrs={
                    "rows": 2,
                    "placeholder": "Add a comment..."
                }
            ),
        }
