# Generated for FlowPilot AI
import django.db.models.deletion
import uuid
from django.conf import settings
from django.db import migrations, models

class Migration(migrations.Migration):
    initial=True
    dependencies=[('accounts','0002_initial'),('companies','0001_initial'),('crm','0001_initial')]
    operations=[migrations.CreateModel(name='Task', fields=[
        ('id',models.UUIDField(default=uuid.uuid4,editable=False,primary_key=True,serialize=False)),('created_at',models.DateTimeField(auto_now_add=True)),('updated_at',models.DateTimeField(auto_now=True)),
        ('title',models.CharField(max_length=180)),('description',models.TextField(blank=True)),
        ('status',models.CharField(choices=[('TODO','To do'),('IN_PROGRESS','In progress'),('REVIEW','Review'),('DONE','Done'),('BLOCKED','Blocked')],default='TODO',max_length=20)),
        ('priority',models.CharField(choices=[('LOW','Low'),('MEDIUM','Medium'),('HIGH','High'),('URGENT','Urgent')],default='MEDIUM',max_length=20)),
        ('progress',models.PositiveSmallIntegerField(default=0)),('due_date',models.DateTimeField(blank=True,null=True)),
        ('assigned_to',models.ForeignKey(blank=True,null=True,on_delete=django.db.models.deletion.SET_NULL,related_name='assigned_tasks',to=settings.AUTH_USER_MODEL)),
        ('company',models.ForeignKey(on_delete=django.db.models.deletion.CASCADE,related_name='tasks',to='companies.company')),
        ('created_by',models.ForeignKey(null=True,on_delete=django.db.models.deletion.SET_NULL,related_name='created_tasks',to=settings.AUTH_USER_MODEL)),
        ('related_customer',models.ForeignKey(blank=True,null=True,on_delete=django.db.models.deletion.SET_NULL,related_name='tasks',to='crm.customer')),
    ],options={'ordering':['status','-priority','due_date']})]
