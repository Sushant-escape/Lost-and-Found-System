"""
User
----
Maps directly to the "User" class in the UML diagram.

Attributes (diagram)       -> Django field
    userId : int            -> id (implicit primary key from AbstractUser)
    fullName : String        -> full_name
    email : String           -> email
    phone : String            -> phone
    role : String              -> role (choice field: 'user' or 'admin')

Methods (diagram)          -> implementation
    register()               -> handled by core.forms.UserRegisterForm + auth_views.register_view
    login()                   -> handled by django.contrib.auth.views / auth_views.login_view
"""

from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    ROLE_USER = 'user'
    ROLE_ADMIN = 'admin'
    ROLE_CHOICES = [
        (ROLE_USER, 'User'),
        (ROLE_ADMIN, 'Admin'),
    ]

    full_name = models.CharField(max_length=150, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default=ROLE_USER)

    def is_admin_role(self):
        return self.role == self.ROLE_ADMIN

    def __str__(self):
        return self.full_name or self.username
