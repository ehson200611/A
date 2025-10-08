from django.db import models
from django.contrib.auth.models import User   

class Student(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="student_profile")
    full_name = models.CharField(max_length=150)
    level = models.CharField(max_length=50, choices=[
        ('beginner', 'Beginner'),
        ('intermediate', 'Intermediate'),
        ('advanced', 'Advanced'),
    ])
    joined_date = models.DateField(auto_now_add=True)

    def __str__(self):
        return self.full_name
