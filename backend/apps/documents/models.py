from django.conf import settings
from django.db import models
from apps.common.models import TenantModel

class Document(TenantModel):
    class Status(models.TextChoices):
        PENDING='PENDING','Pending'; PROCESSING='PROCESSING','Processing'; READY='READY','Ready'; FAILED='FAILED','Failed'
    title = models.CharField(max_length=180)
    file = models.FileField(upload_to='documents/%Y/%m/')
    category = models.CharField(max_length=100, blank=True)
    description = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    extracted_text = models.TextField(blank=True)
    processing_error = models.TextField(blank=True)
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='uploaded_documents')
    class Meta:
        ordering = ['-created_at']
    def __str__(self):
        return self.title
