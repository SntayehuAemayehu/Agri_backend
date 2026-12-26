
from rest_framework import serializers
from .models import User, Notification, AuditLog


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)

    class Meta:
        model = User
        fields = ['username', 'password', 'phone', 'role', 'region',
                  'woreda', 'first_name', 'last_name']

    def validate_role(self, v):
        if v == 'admin': raise serializers.ValidationError('Not allowed')
        return v

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)


class UserSerializer(serializers.ModelSerializer):
    average_rating = serializers.FloatField(read_only=True)

    class Meta:
        model = User
        fields = ['id', 'username', 'phone', 'role', 'region', 'woreda',
                  'is_verified', 'first_name', 'last_name', 'average_rating',
                  'language', 'avatar', 'bio', 'is_staff', 'is_superuser',
                  'is_suspended', 'date_joined']


class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(required=True)
    new_password = serializers.CharField(required=True, min_length=6)


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = '__all__'
        read_only_fields = ['user']


class AuditLogSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)

    class Meta:
        model = AuditLog
        fields = '__all__'