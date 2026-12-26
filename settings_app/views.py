from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import SystemSetting
from .serializers import SystemSettingSerializer


class PublicSettingsView(generics.ListAPIView):
    serializer_class = SystemSettingSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return SystemSetting.objects.filter(
            key__in=['company_name', 'company_phone', 'commission_rate', 'currency', 'min_order_kg']
        )


class AdminSettingsView(generics.ListCreateAPIView):
    queryset = SystemSetting.objects.all()
    serializer_class = SystemSettingSerializer
    permission_classes = [permissions.IsAdminUser]


class UpdateSettingView(APIView):
    permission_classes = [permissions.IsAdminUser]

    def patch(self, request, pk):
        try:
            s = SystemSetting.objects.get(pk=pk)
            s.value = request.data.get('value', s.value)
            s.save()
            return Response(SystemSettingSerializer(s).data)
        except SystemSetting.DoesNotExist:
            return Response({'error': 'Not found'}, status=404)