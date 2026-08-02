# Generated for FlowPilot AI
import django.db.models.deletion
import uuid
from django.conf import settings
from django.db import migrations, models

class Migration(migrations.Migration):
    initial=True
    dependencies=[('accounts','0002_initial'),('companies','0001_initial')]
    operations=[
        migrations.CreateModel(name='AIConversation',fields=[
            ('id',models.UUIDField(default=uuid.uuid4,editable=False,primary_key=True,serialize=False)),('created_at',models.DateTimeField(auto_now_add=True)),('updated_at',models.DateTimeField(auto_now=True)),('title',models.CharField(default='New conversation',max_length=180)),
            ('company',models.ForeignKey(on_delete=django.db.models.deletion.CASCADE,related_name='aiconversations',to='companies.company')),
            ('created_by',models.ForeignKey(on_delete=django.db.models.deletion.CASCADE,related_name='ai_conversations',to=settings.AUTH_USER_MODEL)),
        ],options={'ordering':['-updated_at']}),
        migrations.CreateModel(name='AIMessage',fields=[
            ('id',models.UUIDField(default=uuid.uuid4,editable=False,primary_key=True,serialize=False)),('created_at',models.DateTimeField(auto_now_add=True)),('updated_at',models.DateTimeField(auto_now=True)),
            ('role',models.CharField(choices=[('user','User'),('assistant','Assistant'),('system','System')],max_length=20)),('content',models.TextField()),('sources',models.JSONField(blank=True,default=list)),('token_usage',models.PositiveIntegerField(default=0)),
            ('company',models.ForeignKey(on_delete=django.db.models.deletion.CASCADE,related_name='aimessages',to='companies.company')),
            ('conversation',models.ForeignKey(on_delete=django.db.models.deletion.CASCADE,related_name='messages',to='assistant.aiconversation')),
        ],options={'ordering':['created_at']}),
    ]
