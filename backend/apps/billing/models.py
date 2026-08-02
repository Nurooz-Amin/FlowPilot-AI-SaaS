from django.db import models
from apps.common.models import TenantModel, TimeStampedModel

class Plan(TimeStampedModel):
    name = models.CharField(max_length=80, unique=True)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True)
    monthly_price = models.DecimalField(max_digits=9, decimal_places=2, default=0)
    stripe_price_id = models.CharField(max_length=120, blank=True)
    max_users = models.PositiveIntegerField(default=5)
    max_documents = models.PositiveIntegerField(default=100)
    features = models.JSONField(default=list, blank=True)
    is_active = models.BooleanField(default=True)
    sort_order = models.PositiveSmallIntegerField(default=0)
    class Meta:
        ordering = ['sort_order','monthly_price']
    def __str__(self):
        return self.name

class Subscription(TenantModel):
    class Status(models.TextChoices):
        TRIALING='trialing','Trialing'; ACTIVE='active','Active'; PAST_DUE='past_due','Past due'; CANCELED='canceled','Canceled'; INCOMPLETE='incomplete','Incomplete'
    plan = models.ForeignKey(Plan, on_delete=models.PROTECT, related_name='subscriptions')
    status = models.CharField(max_length=30, choices=Status.choices, default=Status.TRIALING)
    stripe_customer_id = models.CharField(max_length=120, blank=True)
    stripe_subscription_id = models.CharField(max_length=120, blank=True)
    current_period_end = models.DateTimeField(null=True, blank=True)
    cancel_at_period_end = models.BooleanField(default=False)
    class Meta:
        ordering = ['-created_at']
    def __str__(self):
        return f'{self.company} — {self.plan}'

class PaymentEvent(TimeStampedModel):
    stripe_event_id = models.CharField(max_length=160, unique=True)
    event_type = models.CharField(max_length=120)
    payload = models.JSONField(default=dict)
    processed = models.BooleanField(default=False)
    def __str__(self):
        return self.event_type
