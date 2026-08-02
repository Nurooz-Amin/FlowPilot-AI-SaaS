from celery import shared_task
from django.conf import settings
from django.core.mail import send_mail
from .models import Task

@shared_task
def send_task_assignment_email(task_id):
    task = Task.objects.select_related('assigned_to','company').filter(id=task_id).first()
    if not task or not task.assigned_to or not task.assigned_to.email:
        return 'No recipient'
    send_mail(
        subject=f'New FlowPilot task: {task.title}',
        message=f'You were assigned "{task.title}" at {task.company.name}. Status: {task.get_status_display()}.',
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[task.assigned_to.email],
        fail_silently=False,
    )
    return 'Sent'
