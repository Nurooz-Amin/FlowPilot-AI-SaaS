from django.conf import settings
from django.db import models
from apps.common.models import TenantModel

class AIConversation(TenantModel):
    title = models.CharField(max_length=180, default='New conversation')
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='ai_conversations')
    class Meta:
        ordering = ['-updated_at']
    def __str__(self):
        return self.title

class AIMessage(TenantModel):
    class Roles(models.TextChoices):
        USER='user','User'; ASSISTANT='assistant','Assistant'; SYSTEM='system','System'
    conversation = models.ForeignKey(AIConversation, on_delete=models.CASCADE, related_name='messages')
    role = models.CharField(max_length=20, choices=Roles.choices)
    content = models.TextField()
    sources = models.JSONField(default=list, blank=True)
    token_usage = models.PositiveIntegerField(default=0)
    class Meta:
        ordering = ['created_at']
    def __str__(self):
        return f'{self.role}: {self.content[:60]}'
