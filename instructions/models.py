from django.db import models
from django.contrib.auth.models import User   

class Instructor(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="instructor_profile")
    full_name = models.CharField(max_length=150)
    bio = models.TextField()
    motto = models.CharField(max_length=255, blank=True, null=True)
    experience_years = models.IntegerField(default=0)
    education = models.CharField(max_length=255, blank=True, null=True)
    ielts_score = models.FloatField(blank=True, null=True)

    def __str__(self):
        return self.full_name
