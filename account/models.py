from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    name = models.CharField(max_length=100)
    username = models.CharField(max_length=100)
    email = models.EmailField(max_length=50, unique=True)
    role = models.CharField(max_length=20, choices=[('admin','Admin'),('user','User')])

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["name"]

    def __str__(self):
        return self.name


class Usertoken(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    token = models.CharField(max_length=300)
    created_at = models.DateTimeField(auto_now_add=True)
    expire_at = models.DateTimeField()
