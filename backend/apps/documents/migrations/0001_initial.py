# Generated for FlowPilot AI
import django.db.models.deletion
import uuid
from django.conf import settings
from django.db import migrations, models

class Migration(migrations.Migration):
    initial=True
    dependencies=[('accounts','0002_initial'),('companies','0001_initial')]
    operations=[migrations.CreateModel(name='Document',fields=[
        ('id',models.UUIDField(default=uuid.uuid4,editable=False,primary_key=True,serialize=False)),('created_at',models.DateTimeField(auto_now_add=True)),('updated_at',models.DateTimeField(auto_now=True)),
        ('title',models.CharField(max_length=180)),('file',models.FileField(upload_to='documents/%Y/%m/')),('category',models.CharField(blank=True,max_length=100)),('description',models.TextField(blank=True)),
        ('status',models.CharField(choices=[('PENDING','Pending'),('PROCESSING','Processing'),('READY','Ready'),('FAILED','Failed')],default='PENDING',max_length=20)),
        ('extracted_text',models.TextField(blank=True)),('processing_error',models.TextField(blank=True)),
        ('company',models.ForeignKey(on_delete=django.db.models.deletion.CASCADE,related_name='documents',to='companies.company')),
        ('uploaded_by',models.ForeignKey(null=True,on_delete=django.db.models.deletion.SET_NULL,related_name='uploaded_documents',to=settings.AUTH_USER_MODEL)),
    ],options={'ordering':['-created_at']})]
