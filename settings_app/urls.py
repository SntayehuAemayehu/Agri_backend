from django.urls import path
from .views import PublicSettingsView, AdminSettingsView, UpdateSettingView

urlpatterns = [
    path('public/', PublicSettingsView.as_view()),
    path('admin/all/', AdminSettingsView.as_view()),
    path('admin/<int:pk>/', UpdateSettingView.as_view()),
]