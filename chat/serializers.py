from rest_framework import serializers
from .models import ChatMessage


class ChatMessageSerializer(serializers.ModelSerializer):

    class Meta:
        model  = ChatMessage
        fields = ['id', 'role', 'contenu', 'created_at']
        read_only_fields = ['id', 'role', 'created_at']