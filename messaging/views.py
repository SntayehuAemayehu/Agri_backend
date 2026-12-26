from django.shortcuts import render

# Create your views here.
from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from django.shortcuts import get_object_or_404
from django.db.models import Q
from .models import Conversation, Message
from .serializers import ConversationSerializer, MessageSerializer
from accounts.models import User


class MyConversationsView(generics.ListAPIView):
    serializer_class = ConversationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        u = self.request.user
        return Conversation.objects.filter(Q(participant1=u) | Q(participant2=u)).order_by('-updated_at')

    def get_serializer_context(self):
        return {'request': self.request}


class StartConversationView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        other_id = request.data.get('user_id')
        order_id = request.data.get('order_id')
        if not other_id:
            return Response({'error': 'user_id required'}, status=400)
        other = get_object_or_404(User, pk=other_id)
        if other == request.user:
            return Response({'error': 'Cannot chat with yourself'}, status=400)
        p1, p2 = sorted([request.user, other], key=lambda u: u.id)
        conv, _ = Conversation.objects.get_or_create(
            participant1=p1, participant2=p2, order_id=order_id,
        )
        return Response(ConversationSerializer(conv, context={'request': request}).data, status=201)


class MessagesView(generics.ListCreateAPIView):
    serializer_class = MessageSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        conv_id = self.kwargs['conv_id']
        conv = get_object_or_404(Conversation, pk=conv_id)
        if conv.participant1 != self.request.user and conv.participant2 != self.request.user:
            return Message.objects.none()
        conv.messages.exclude(sender=self.request.user).update(is_read=True)
        return conv.messages.all()

    def perform_create(self, serializer):
        conv_id = self.kwargs['conv_id']
        conv = get_object_or_404(Conversation, pk=conv_id)
        if conv.participant1 != self.request.user and conv.participant2 != self.request.user:
            raise permissions.PermissionDenied
        serializer.save(conversation=conv, sender=self.request.user)