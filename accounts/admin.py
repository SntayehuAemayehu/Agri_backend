from django.contrib import admin
from .models import User, Notification, AuditLog


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('username', 'phone', 'role', 'region', 'is_verified', 'is_suspended', 'average_rating')
    list_filter = ('role', 'is_verified', 'is_suspended', 'region')
    search_fields = ('username', 'phone')


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('user', 'title', 'is_read', 'created_at')


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ('user', 'action', 'ip_address', 'created_at')