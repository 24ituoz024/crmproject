from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    ROLE_CHOICES = (
        ('admin', 'Admin'),
        ('sales', 'Sales Executive'),
        ('manager', 'Manager'),
        ('support', 'Support Executive'),
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)


class ActivityLog(models.Model):

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    action = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.action}"