# Generated for FlowPilot AI
import django.db.models.deletion
import uuid
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True
    dependencies = [('accounts','0002_initial'),('companies','0001_initial')]
    operations = [
        migrations.CreateModel(
            name='Customer',
            fields=[
                ('id', models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ('created_at', models.DateTimeField(auto_now_add=True)), ('updated_at', models.DateTimeField(auto_now=True)),
                ('name', models.CharField(max_length=160)), ('email', models.EmailField(blank=True, max_length=254)),
                ('phone', models.CharField(blank=True, max_length=50)), ('organization', models.CharField(blank=True, max_length=160)),
                ('address', models.TextField(blank=True)), ('notes', models.TextField(blank=True)), ('is_active', models.BooleanField(default=True)),
                ('company', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='customers', to='companies.company')),
                ('created_by', models.ForeignKey(null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='created_customers', to=settings.AUTH_USER_MODEL)),
            ], options={'ordering':['-created_at']},
        ),
        migrations.CreateModel(
            name='Lead',
            fields=[
                ('id', models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ('created_at', models.DateTimeField(auto_now_add=True)), ('updated_at', models.DateTimeField(auto_now=True)),
                ('name', models.CharField(max_length=160)), ('email', models.EmailField(blank=True, max_length=254)),
                ('phone', models.CharField(blank=True, max_length=50)), ('organization', models.CharField(blank=True, max_length=160)),
                ('source', models.CharField(blank=True, max_length=100)),
                ('status', models.CharField(choices=[('NEW','New'),('CONTACTED','Contacted'),('QUALIFIED','Qualified'),('WON','Won'),('LOST','Lost')], default='NEW', max_length=20)),
                ('estimated_value', models.DecimalField(decimal_places=2, default=0, max_digits=12)), ('probability', models.PositiveSmallIntegerField(default=10)), ('notes', models.TextField(blank=True)),
                ('company', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='leads', to='companies.company')),
                ('owner', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='owned_leads', to=settings.AUTH_USER_MODEL)),
            ], options={'ordering':['-created_at']},
        ),
        migrations.AddConstraint(model_name='customer', constraint=models.UniqueConstraint(condition=~models.Q(('email', '')), fields=('company','email'), name='unique_customer_email_per_company')),
    ]
