import uuid
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class StoredFile(models.Model):
    owner = models.ForeignKey(User, on_delete=models.CASCADE)
    s3_key = models.CharField(max_length=255)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    sensitivity = models.CharField(
        max_length=10,
        choices=[
            ('LOW', 'Low'),
            ('MEDIUM', 'Medium'),
            ('HIGH', 'High'),
        ],
    )

    def __str__(self):
        return self.s3_key


class AuditLog(models.Model):
    ACTION_CHOICES = [
        ('UPLOAD', 'Upload'),
        ('SCAN', 'Scan'),
        ('SHARE_ATTEMPT', 'Share Attempt'),
        ('SHARED_DOWNLOAD', 'Shared Download'),
        ('BLOCKED', 'Blocked'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    file = models.ForeignKey(
        StoredFile,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
    )
    action = models.CharField(max_length=20, choices=ACTION_CHOICES)
    details = models.TextField(blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.action}"


class SharedFile(models.Model):
    file = models.ForeignKey(
        StoredFile,
        on_delete=models.CASCADE,
        related_name="shared_links",
    )
    shared_by = models.ForeignKey(User, on_delete=models.CASCADE)
    token = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False,
    )
    is_active = models.BooleanField(default=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def is_expired(self):
        return self.expires_at and timezone.now() > self.expires_at

    def __str__(self):
        return f"SharedFile({self.file.id})"
