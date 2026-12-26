from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from .views import (
    RegisterView, ProfileView, ChangePasswordView,
    NotificationListView, MarkNotificationReadView, MarkAllNotificationsReadView,
    AdminUserListView, AdminToggleVerifyView, AdminToggleSuspendView,
    AdminAuditLogView,
)

urlpatterns = [
    path('register/', RegisterView.as_view()),
    path('login/', TokenObtainPairView.as_view()),
    path('refresh/', TokenRefreshView.as_view()),
    path('profile/', ProfileView.as_view()),
    path('change-password/', ChangePasswordView.as_view()),
    path('notifications/', NotificationListView.as_view()),
    path('notifications/<int:pk>/read/', MarkNotificationReadView.as_view()),
    path('notifications/read-all/', MarkAllNotificationsReadView.as_view()),
    path('admin/users/', AdminUserListView.as_view()),
    path('admin/users/<int:pk>/verify/', AdminToggleVerifyView.as_view()),
    path('admin/users/<int:pk>/suspend/', AdminToggleSuspendView.as_view()),
    path('admin/audit-log/', AdminAuditLogView.as_view()),
]