from django.conf import settings
from django.db import models
from apps.common.models import TenantModel

class Task(TenantModel):
    class Status(models.TextChoices):
        TODO='TODO','To do'; IN_PROGRESS='IN_PROGRESS','In progress'; REVIEW='REVIEW','Review'; DONE='DONE','Done'; BLOCKED='BLOCKED','Blocked'
    class Priority(models.TextChoices):
        LOW='LOW','Low'; MEDIUM='MEDIUM','Medium'; HIGH='HIGH','High'; URGENT='URGENT','Urgent'
    title = models.CharField(max_length=180)
    description = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.TODO)
    priority = models.CharField(max_length=20, choices=Priority.choices, default=Priority.MEDIUM)
    progress = models.PositiveSmallIntegerField(default=0)
    due_date = models.DateTimeField(null=True, blank=True)
    assigned_to = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_tasks')
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='created_tasks')
    related_customer = models.ForeignKey('crm.Customer', on_delete=models.SET_NULL, null=True, blank=True, related_name='tasks')
    class Meta:
        ordering = ['status','-priority','due_date']
    def __str__(self):
        return self.title
