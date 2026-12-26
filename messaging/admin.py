from django.contrib import admin

# Register your models here.
from django.contrib import admin
from .models import Conversation, Message


@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = ('id', 'participant1', 'participant2', 'order', 'updated_at')


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('conversation', 'sender', 'body_preview', 'is_read', 'created_at')

    def body_preview(self, obj):
        return obj.body[:50]