# Generated for FlowPilot AI
import django.db.models.deletion
import uuid
from django.conf import settings
from django.db import migrations, models

class Migration(migrations.Migration):
    initial=True
    dependencies=[('accounts','0002_initial'),('companies','0001_initial'),('crm','0001_initial')]
    operations=[
        migrations.CreateModel(name='Ticket',fields=[
            ('id',models.UUIDField(default=uuid.uuid4,editable=False,primary_key=True,serialize=False)),('created_at',models.DateTimeField(auto_now_add=True)),('updated_at',models.DateTimeField(auto_now=True)),
            ('subject',models.CharField(max_length=180)),('description',models.TextField()),
            ('status',models.CharField(choices=[('OPEN','Open'),('IN_PROGRESS','In progress'),('WAITING','Waiting'),('RESOLVED','Resolved'),('CLOSED','Closed')],default='OPEN',max_length=20)),
            ('priority',models.CharField(choices=[('LOW','Low'),('MEDIUM','Medium'),('HIGH','High'),('URGENT','Urgent')],default='MEDIUM',max_length=20)),
            ('assigned_to',models.ForeignKey(blank=True,null=True,on_delete=django.db.models.deletion.SET_NULL,related_name='support_tickets',to=settings.AUTH_USER_MODEL)),
            ('company',models.ForeignKey(on_delete=django.db.models.deletion.CASCADE,related_name='tickets',to='companies.company')),
            ('created_by',models.ForeignKey(null=True,on_delete=django.db.models.deletion.SET_NULL,related_name='created_tickets',to=settings.AUTH_USER_MODEL)),
            ('customer',models.ForeignKey(blank=True,null=True,on_delete=django.db.models.deletion.SET_NULL,related_name='tickets',to='crm.customer')),
        ],options={'ordering':['-created_at']}),
        migrations.CreateModel(name='TicketMessage',fields=[
            ('id',models.UUIDField(default=uuid.uuid4,editable=False,primary_key=True,serialize=False)),('created_at',models.DateTimeField(auto_now_add=True)),('updated_at',models.DateTimeField(auto_now=True)),
            ('message',models.TextField()),('is_internal',models.BooleanField(default=False)),
            ('author',models.ForeignKey(null=True,on_delete=django.db.models.deletion.SET_NULL,to=settings.AUTH_USER_MODEL)),
            ('company',models.ForeignKey(on_delete=django.db.models.deletion.CASCADE,related_name='ticketmessages',to='companies.company')),
            ('ticket',models.ForeignKey(on_delete=django.db.models.deletion.CASCADE,related_name='messages',to='support.ticket')),
        ],options={'ordering':['created_at']}),
    ]
