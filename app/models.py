from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings
# Create your models here.
class User(AbstractUser):
    email = models.EmailField(unique=True,null=False,blank=False)


class Project(models.Model):
    name = models.CharField(max_length=100)
    description= models.TextField(blank=True)
    owner = models.ForeignKey(
        settings.AUTH.USER.MODEL,
        on_delete==models.CASCADE,
        related_name='owned Projects'
    )
    members = models.ManyToManyField(
        settings.AUTH.USER.MODELS,
        related_name="projects",
        blank = True
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class Tasks(models.Model):
    class Status(models.TextChoices):
        TODO="todom","To Do"
        IN_Progress = 'inprogress','IN Progress'
        DONE = 'done','Done'
    class Priority(models.TextChoices):
        LOW = "low", "Low"
        MEDIUM = "medium", "Medium"
        HIGH = "high", "High"

    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name='Tasks'
    )

    name = models.CharField(max_length=100)
    description= models.TextField(max_length=1000)
    status = models.CharField(
        max_length=20,choices=Status.choices,default=Status.TODO
    )
    priority=models.CharField(
        max_length=20,choices=Priority.choices,default=Priority.MEDIUM
    )
    due_date = models.DateTimeField(null=True,blank=True)
    assignee= models.ForeignKey(
        settings.AUTH.USER.MODEL,
        on_delete=models.CASCADE,
        null=True,
        related_name='assigned tasks'
        blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
 
    def __str__(self):
        return self.name

class Comment(models.Model):
    task = models.ForeignKey(
        Task,
        on_delete=models.CASCADE,
        related_name="comments",
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="comments",
    )
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
 
    def __str__(self):
        return f"Comment by {self.author} on {self.task}"