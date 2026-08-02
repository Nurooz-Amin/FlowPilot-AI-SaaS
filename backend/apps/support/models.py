from django.conf import settings
from django.db import models
from apps.common.models import TenantModel

class Ticket(TenantModel):
    class Status(models.TextChoices):
        OPEN='OPEN','Open'; IN_PROGRESS='IN_PROGRESS','In progress'; WAITING='WAITING','Waiting'; RESOLVED='RESOLVED','Resolved'; CLOSED='CLOSED','Closed'
    class Priority(models.TextChoices):
        LOW='LOW','Low'; MEDIUM='MEDIUM','Medium'; HIGH='HIGH','High'; URGENT='URGENT','Urgent'
    subject = models.CharField(max_length=180)
    description = models.TextField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.OPEN)
    priority = models.CharField(max_length=20, choices=Priority.choices, default=Priority.MEDIUM)
    customer = models.ForeignKey('crm.Customer', on_delete=models.SET_NULL, null=True, blank=True, related_name='tickets')
    assigned_to = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='support_tickets')
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='created_tickets')
    class Meta:
        ordering = ['-created_at']
    def __str__(self):
        return self.subject

class TicketMessage(TenantModel):
    ticket = models.ForeignKey(Ticket, on_delete=models.CASCADE, related_name='messages')
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    message = models.TextField()
    is_internal = models.BooleanField(default=False)
    class Meta:
        ordering = ['created_at']
    def __str__(self):
        return f'Message on {self.ticket.subject}'
