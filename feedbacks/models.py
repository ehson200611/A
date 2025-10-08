from django.db import models
from instructions.models import Instructor
from django.contrib.auth.models import User   


class Feedback(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name="feedbacks")
    instructor = models.ForeignKey(Instructor, on_delete=models.CASCADE, related_name="feedbacks")
    comment = models.TextField()
    rating = models.IntegerField(default=5)  # scale 1-10
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.student.username} → {self.instructor.full_name}"
