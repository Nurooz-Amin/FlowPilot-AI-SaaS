# Generated for FlowPilot AI
import django.db.models.deletion
import uuid
from django.db import migrations, models

class Migration(migrations.Migration):
    initial=True
    dependencies=[('companies','0001_initial')]
    operations=[
        migrations.CreateModel(name='PaymentEvent',fields=[
            ('id',models.UUIDField(default=uuid.uuid4,editable=False,primary_key=True,serialize=False)),('created_at',models.DateTimeField(auto_now_add=True)),('updated_at',models.DateTimeField(auto_now=True)),
            ('stripe_event_id',models.CharField(max_length=160,unique=True)),('event_type',models.CharField(max_length=120)),('payload',models.JSONField(default=dict)),('processed',models.BooleanField(default=False)),
        ]),
        migrations.CreateModel(name='Plan',fields=[
            ('id',models.UUIDField(default=uuid.uuid4,editable=False,primary_key=True,serialize=False)),('created_at',models.DateTimeField(auto_now_add=True)),('updated_at',models.DateTimeField(auto_now=True)),
            ('name',models.CharField(max_length=80,unique=True)),('slug',models.SlugField(unique=True)),('description',models.TextField(blank=True)),('monthly_price',models.DecimalField(decimal_places=2,default=0,max_digits=9)),('stripe_price_id',models.CharField(blank=True,max_length=120)),('max_users',models.PositiveIntegerField(default=5)),('max_documents',models.PositiveIntegerField(default=100)),('features',models.JSONField(blank=True,default=list)),('is_active',models.BooleanField(default=True)),('sort_order',models.PositiveSmallIntegerField(default=0)),
        ],options={'ordering':['sort_order','monthly_price']}),
        migrations.CreateModel(name='Subscription',fields=[
            ('id',models.UUIDField(default=uuid.uuid4,editable=False,primary_key=True,serialize=False)),('created_at',models.DateTimeField(auto_now_add=True)),('updated_at',models.DateTimeField(auto_now=True)),
            ('status',models.CharField(choices=[('trialing','Trialing'),('active','Active'),('past_due','Past due'),('canceled','Canceled'),('incomplete','Incomplete')],default='trialing',max_length=30)),('stripe_customer_id',models.CharField(blank=True,max_length=120)),('stripe_subscription_id',models.CharField(blank=True,max_length=120)),('current_period_end',models.DateTimeField(blank=True,null=True)),('cancel_at_period_end',models.BooleanField(default=False)),
            ('company',models.ForeignKey(on_delete=django.db.models.deletion.CASCADE,related_name='subscriptions',to='companies.company')),
            ('plan',models.ForeignKey(on_delete=django.db.models.deletion.PROTECT,related_name='subscriptions',to='billing.plan')),
        ],options={'ordering':['-created_at']}),
    ]
