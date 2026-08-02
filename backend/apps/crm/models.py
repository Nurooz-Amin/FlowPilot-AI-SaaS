from django.conf import settings
from django.db import models
from django.db.models import Q
from apps.common.models import TenantModel

class Customer(TenantModel):
    name = models.CharField(max_length=160)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=50, blank=True)
    organization = models.CharField(max_length=160, blank=True)
    address = models.TextField(blank=True)
    notes = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='created_customers')
    class Meta:
        ordering = ['-created_at']
        constraints = [models.UniqueConstraint(fields=['company','email'], condition=~Q(email=''), name='unique_customer_email_per_company')]
    def __str__(self):
        return self.name

class Lead(TenantModel):
    class Status(models.TextChoices):
        NEW='NEW','New'; CONTACTED='CONTACTED','Contacted'; QUALIFIED='QUALIFIED','Qualified'; WON='WON','Won'; LOST='LOST','Lost'
    name = models.CharField(max_length=160)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=50, blank=True)
    organization = models.CharField(max_length=160, blank=True)
    source = models.CharField(max_length=100, blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.NEW)
    estimated_value = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    probability = models.PositiveSmallIntegerField(default=10)
    notes = models.TextField(blank=True)
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='owned_leads')
    class Meta:
        ordering = ['-created_at']
    def __str__(self):
        return self.name
