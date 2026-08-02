from rest_framework import serializers
from .models import AIConversation, AIMessage


class AIMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = AIMessage
        exclude = ['company']
        read_only_fields = ['created_at','updated_at']


class AIConversationListSerializer(serializers.ModelSerializer):
    message_count = serializers.IntegerField(read_only=True)
    last_message = serializers.SerializerMethodField()

    class Meta:
        model = AIConversation
        exclude = ['company']
        read_only_fields = ['created_by','created_at','updated_at']

    def get_last_message(self, obj):
        message = obj.messages.order_by('-created_at').first()
        if not message:
            return ''
        return message.content[:140]


class AIConversationSerializer(serializers.ModelSerializer):
    messages = AIMessageSerializer(many=True, read_only=True)

    class Meta:
        model = AIConversation
        exclude = ['company']
        read_only_fields = ['created_by','created_at','updated_at']
