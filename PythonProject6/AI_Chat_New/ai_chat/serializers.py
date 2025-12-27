from rest_framework import serializers
from .models import PlatformUser, Message

class MessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Message
        fields = ['id', 'role', 'text', 'created_at']

class ChatHistorySerializer(serializers.ModelSerializer):
    messages = MessageSerializer(many=True, read_only=True)

    class Meta:
        model = PlatformUser
        fields = ['platform_id', 'messages']