from django.contrib import admin
from .models import StoredFile, AuditLog, SharedFile


@admin.register(StoredFile)
class StoredFileAdmin(admin.ModelAdmin):
    list_display = ("id", "owner", "s3_key", "sensitivity", "uploaded_at")
    list_filter = ("sensitivity", "uploaded_at")
    search_fields = ("s3_key", "owner__username")


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ("user", "action", "file", "timestamp")
    list_filter = ("action", "timestamp")
    search_fields = ("user__username", "details")


@admin.register(SharedFile)
class SharedFileAdmin(admin.ModelAdmin):
    list_display = (
        "file",
        "shared_by",
        "is_active",
        "expires_at",
        "created_at",
    )
    list_filter = ("is_active", "created_at")
    search_fields = ("file__s3_key", "shared_by__username")
