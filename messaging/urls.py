from django.urls import path
from .views import MyConversationsView, StartConversationView, MessagesView

urlpatterns = [
    path('conversations/', MyConversationsView.as_view()),
    path('conversations/start/', StartConversationView.as_view()),
    path('conversations/<int:conv_id>/messages/', MessagesView.as_view()),
]