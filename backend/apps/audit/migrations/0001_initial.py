# Generated for FlowPilot AI
import django.db.models.deletion
import uuid
from django.conf import settings
from django.db import migrations, models

class Migration(migrations.Migration):
    initial=True
    dependencies=[('accounts','0002_initial'),('companies','0001_initial')]
    operations=[migrations.CreateModel(name='ActivityLog',fields=[
        ('id',models.UUIDField(default=uuid.uuid4,editable=False,primary_key=True,serialize=False)),('created_at',models.DateTimeField(auto_now_add=True)),('updated_at',models.DateTimeField(auto_now=True)),
        ('action',models.CharField(max_length=60)),('entity_type',models.CharField(max_length=80)),('entity_id',models.CharField(blank=True,max_length=80)),('description',models.TextField()),('metadata',models.JSONField(blank=True,default=dict)),('ip_address',models.GenericIPAddressField(blank=True,null=True)),
        ('actor',models.ForeignKey(blank=True,null=True,on_delete=django.db.models.deletion.SET_NULL,to=settings.AUTH_USER_MODEL)),
        ('company',models.ForeignKey(on_delete=django.db.models.deletion.CASCADE,related_name='activitylogs',to='companies.company')),
    ],options={'ordering':['-created_at']})]
