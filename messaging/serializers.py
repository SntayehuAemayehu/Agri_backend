from rest_framework import serializers
from .models import Conversation, Message
from accounts.serializers import UserSerializer


class MessageSerializer(serializers.ModelSerializer):
    sender_name = serializers.CharField(source='sender.username', read_only=True)

    class Meta:
        model = Message
        fields = '__all__'
        read_only_fields = ['sender', 'conversation']


class ConversationSerializer(serializers.ModelSerializer):
    participant1_detail = UserSerializer(source='participant1', read_only=True)
    participant2_detail = UserSerializer(source='participant2', read_only=True)
    last_message = serializers.SerializerMethodField()
    unread_count = serializers.SerializerMethodField()

    class Meta:
        model = Conversation
        fields = '__all__'

    def get_last_message(self, obj):
        msg = obj.messages.last()
        if msg:
            return {'body': msg.body, 'sender': msg.sender.username, 'created_at': msg.created_at}
        return None

    def get_unread_count(self, obj):
        me = self.context.get('request').user if self.context.get('request') else None
        if not me: return 0
        return obj.messages.filter(is_read=False).exclude(sender=me).count()