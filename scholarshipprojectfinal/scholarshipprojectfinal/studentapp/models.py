from datetime import timedelta

from django.db import models
from django.utils import timezone

from accounts.models import User


class Scholarship(models.Model):
    title = models.CharField(max_length=150)
    provider = models.CharField(max_length=120)
    description = models.TextField()
    amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    minimum_cgpa = models.DecimalField(max_digits=4, decimal_places=2, default=0)
    deadline = models.DateField()
    application_link = models.URLField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['deadline', 'minimum_cgpa', 'title']

    def __str__(self):
        return self.title

    @property
    def is_deadline_near(self):
        today = timezone.localdate()
        return today <= self.deadline <= today + timedelta(days=7)


class Application(models.Model):
    STATUS_SUBMITTED = 'submitted'
    STATUS_IN_REVIEW = 'in_review'
    STATUS_APPROVED = 'approved'
    STATUS_REJECTED = 'rejected'

    STATUS_CHOICES = (
        (STATUS_SUBMITTED, 'Submitted'),
        (STATUS_IN_REVIEW, 'In Review'),
        (STATUS_APPROVED, 'Approved'),
        (STATUS_REJECTED, 'Rejected'),
    )

    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='applications')
    scholarship = models.ForeignKey(Scholarship, on_delete=models.CASCADE, related_name='applications')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_SUBMITTED)
    comments = models.TextField(blank=True)
    applied_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-applied_at']
        unique_together = ('student', 'scholarship')

    def __str__(self):
        return f'{self.student.username} - {self.scholarship.title}'


class Notification(models.Model):
    TYPE_DEADLINE = 'deadline'
    TYPE_STATUS = 'status'
    TYPE_SYSTEM = 'system'

    TYPE_CHOICES = (
        (TYPE_DEADLINE, 'Deadline'),
        (TYPE_STATUS, 'Status'),
        (TYPE_SYSTEM, 'System'),
    )

    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    title = models.CharField(max_length=120)
    message = models.TextField()
    notification_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default=TYPE_SYSTEM)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.student.username} - {self.title}'
