from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from django.shortcuts import get_object_or_404
from .models import TransportRequest
from .serializers import TransportSerializer


class CreateTransportView(generics.CreateAPIView):
    serializer_class = TransportSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(requester=self.request.user)


class OpenTransportsView(generics.ListAPIView):
    serializer_class = TransportSerializer
    permission_classes = [permissions.IsAuthenticated]
    queryset = TransportRequest.objects.filter(status='open').order_by('-created_at')


class MyTransportsView(generics.ListAPIView):
    serializer_class = TransportSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return TransportRequest.objects.filter(requester=self.request.user).order_by('-created_at')


class MyJobsView(generics.ListAPIView):
    serializer_class = TransportSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return TransportRequest.objects.filter(transporter=self.request.user).order_by('-created_at')


class AcceptTransportView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        t = get_object_or_404(TransportRequest, pk=pk, status='open')
        t.transporter = request.user
        t.status = 'accepted'
        t.save()
        return Response(TransportSerializer(t).data)


class UpdateTransportStatusView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def patch(self, request, pk):
        t = get_object_or_404(TransportRequest, pk=pk, transporter=request.user)
        ns = request.data.get('status')
        if ns in ['in_transit', 'delivered', 'cancelled']:
            t.status = ns
            t.save()
        return Response(TransportSerializer(t).data)