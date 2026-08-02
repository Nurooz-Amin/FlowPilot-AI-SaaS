from django.db.models import Count
from rest_framework import permissions, status, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.common.permissions import IsCompanyMember
from .models import AIConversation, AIMessage
from .serializers import AIConversationListSerializer, AIConversationSerializer
from .services import generate_answer


class AIConversationViewSet(viewsets.ModelViewSet):
    permission_classes = [permissions.IsAuthenticated, IsCompanyMember]
    search_fields = ['title']
    ordering_fields = ['created_at','updated_at','title']

    def get_queryset(self):
        return AIConversation.objects.filter(
            company=self.request.user.company,
            created_by=self.request.user,
        ).annotate(message_count=Count('messages')).prefetch_related('messages')

    def get_serializer_class(self):
        return AIConversationListSerializer if self.action == 'list' else AIConversationSerializer

    def perform_create(self, serializer):
        serializer.save(company=self.request.user.company, created_by=self.request.user)


class AIStatusView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsCompanyMember]

    def get(self, request):
        from django.conf import settings
        configured = (
            settings.AI_PROVIDER == 'openai' and bool(settings.OPENAI_API_KEY)
        ) or (
            settings.AI_PROVIDER == 'gemini' and bool(settings.GEMINI_API_KEY)
        )
        return Response({
            'provider': settings.AI_PROVIDER,
            'configured': configured,
            'model': settings.OPENAI_MODEL if settings.AI_PROVIDER == 'openai' else settings.GEMINI_MODEL if settings.AI_PROVIDER == 'gemini' else 'FlowPilot Local Copilot',
        })


class AIChatView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsCompanyMember]

    def post(self, request):
        question = str(request.data.get('message','')).strip()
        if not question:
            return Response({'detail': 'Message is required.'}, status=status.HTTP_400_BAD_REQUEST)
        if len(question) > 8000:
            return Response({'detail': 'Message is too long. Maximum length is 8,000 characters.'}, status=status.HTTP_400_BAD_REQUEST)

        conversation_id = request.data.get('conversation_id')
        conversation = AIConversation.objects.filter(
            id=conversation_id,
            company=request.user.company,
            created_by=request.user,
        ).first()
        if not conversation:
            conversation = AIConversation.objects.create(
                company=request.user.company,
                created_by=request.user,
                title=question[:70],
            )

        user_message = AIMessage.objects.create(
            company=request.user.company,
            conversation=conversation,
            role='user',
            content=question,
        )
        previous = conversation.messages.exclude(pk=user_message.pk).exclude(role='system').order_by('-created_at')[:12]
        history = [{'role': message.role, 'content': message.content} for message in reversed(list(previous))]
        answer, sources, provider = generate_answer(request.user.company, question, history)
        message = AIMessage.objects.create(
            company=request.user.company,
            conversation=conversation,
            role='assistant',
            content=answer,
            sources=sources,
        )
        conversation.save(update_fields=['updated_at'])
        return Response({
            'conversation_id': str(conversation.id),
            'conversation_title': conversation.title,
            'provider': provider,
            'message': {
                'id': str(message.id),
                'role':'assistant',
                'content':answer,
                'sources':sources,
                'created_at':message.created_at,
            },
        })
