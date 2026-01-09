from django.contrib.auth.models import AbstractUser
from django.db import models

class Customer(AbstractUser):
    contact_no = models.CharField(max_length=15, null=True, blank=True)
    address = models.TextField(null=True, blank=True)

    def __str__(self):
        return self.username
