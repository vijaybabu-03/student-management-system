from django.db import models
from django.contrib.auth.models import User


class Student(models.Model):
    roll_no = models.CharField(max_length=20)
    name = models.CharField(max_length=100)
    email = models.EmailField()
    branch = models.CharField(max_length=50)
    year = models.CharField(max_length=10)
    phone = models.CharField(max_length=15)

    # Soft delete
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class ActivityLog(models.Model):
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    action = models.CharField(max_length=100)
    student = models.ForeignKey(Student, on_delete=models.SET_NULL, null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user} - {self.action}"
