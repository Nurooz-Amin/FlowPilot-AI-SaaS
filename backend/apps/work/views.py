import csv
from datetime import timedelta
from io import BytesIO, StringIO

from django.db.models import Count, Sum
from django.http import HttpResponse
from django.utils import timezone
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from rest_framework import permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.audit.models import ActivityLog
from apps.audit.serializers import ActivityLogSerializer
from apps.common.permissions import TaskRolePermission
from apps.common.viewsets import TenantModelViewSet
from apps.crm.models import Customer, Lead
from apps.documents.models import Document
from apps.support.models import Ticket
from .models import Task
from .serializers import TaskSerializer


class TaskViewSet(TenantModelViewSet):
    permission_classes = [TaskRolePermission]
    queryset = Task.objects.select_related('assigned_to','created_by','related_customer').all()
    serializer_class = TaskSerializer
    search_fields = ['title','description']
    filterset_fields = ['status','priority','assigned_to','related_customer']
    ordering_fields = ['created_at','due_date','priority','progress']

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if user.role == 'EMPLOYEE':
            return qs.filter(assigned_to=user)
        return qs

    def perform_create(self, serializer):
        instance = serializer.save(company=self.request.user.company, created_by=self.request.user)
        self._audit('created', instance)
        if instance.assigned_to and instance.assigned_to.email:
            from .tasks import send_task_assignment_email
            try:
                send_task_assignment_email.delay(str(instance.id))
            except Exception:
                send_task_assignment_email.apply(args=[str(instance.id)])


class DashboardView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @staticmethod
    def _growth(current, previous):
        if previous == 0:
            return 100.0 if current else 0.0
        return round(((current - previous) / previous) * 100, 1)

    def get(self, request):
        company = request.user.company
        now = timezone.now()
        today = timezone.localdate()
        current_start = now - timedelta(days=30)
        previous_start = now - timedelta(days=60)

        customers = Customer.objects.filter(company=company)
        tasks = Task.objects.filter(company=company)
        leads = Lead.objects.filter(company=company)
        tickets = Ticket.objects.filter(company=company)
        documents = Document.objects.filter(company=company)

        lead_pipeline = list(leads.values('status').annotate(count=Count('id'), value=Sum('estimated_value')).order_by('status'))
        task_status = list(tasks.values('status').annotate(count=Count('id')).order_by('status'))
        ticket_status = list(tickets.values('status').annotate(count=Count('id')).order_by('status'))
        recent_tasks = TaskSerializer(tasks.select_related('assigned_to','created_by')[:7], many=True).data

        won = leads.filter(status='WON').count()
        closed_leads = leads.filter(status__in=['WON','LOST']).count()
        completed_tasks = tasks.filter(status='DONE').count()
        total_tasks = tasks.count()

        trend = []
        for offset in range(13, -1, -1):
            day = today - timedelta(days=offset)
            trend.append({
                'date': day.strftime('%d %b'),
                'customers': customers.filter(created_at__date=day).count(),
                'leads': leads.filter(created_at__date=day).count(),
                'tasks': tasks.filter(created_at__date=day).count(),
                'tickets': tickets.filter(created_at__date=day).count(),
            })

        current_customers = customers.filter(created_at__gte=current_start).count()
        previous_customers = customers.filter(created_at__gte=previous_start, created_at__lt=current_start).count()
        current_leads = leads.filter(created_at__gte=current_start).count()
        previous_leads = leads.filter(created_at__gte=previous_start, created_at__lt=current_start).count()
        current_tasks = tasks.filter(created_at__gte=current_start).count()
        previous_tasks = tasks.filter(created_at__gte=previous_start, created_at__lt=current_start).count()

        top_leads = list(leads.exclude(status='LOST').order_by('-estimated_value').values(
            'id','name','organization','status','estimated_value','probability'
        )[:5])
        recent_activity = ActivityLogSerializer(
            ActivityLog.objects.filter(company=company).select_related('actor')[:6], many=True
        ).data

        return Response({
            'metrics': {
                'customers': customers.count(),
                'active_leads': leads.exclude(status__in=['WON','LOST']).count(),
                'pipeline_value': leads.exclude(status='LOST').aggregate(total=Sum('estimated_value'))['total'] or 0,
                'open_tasks': tasks.exclude(status='DONE').count(),
                'overdue_tasks': tasks.exclude(status='DONE').filter(due_date__lt=now).count(),
                'open_tickets': tickets.exclude(status='CLOSED').count(),
                'documents': documents.count(),
                'ready_documents': documents.filter(status='READY').count(),
                'team_members': company.members.filter(is_active=True).count(),
                'task_completion_rate': round((completed_tasks / total_tasks) * 100, 1) if total_tasks else 0,
                'lead_conversion_rate': round((won / closed_leads) * 100, 1) if closed_leads else 0,
            },
            'growth': {
                'customers': self._growth(current_customers, previous_customers),
                'leads': self._growth(current_leads, previous_leads),
                'tasks': self._growth(current_tasks, previous_tasks),
            },
            'lead_pipeline': lead_pipeline,
            'task_status': task_status,
            'ticket_status': ticket_status,
            'trend': trend,
            'recent_tasks': recent_tasks,
            'top_leads': top_leads,
            'recent_activity': recent_activity,
            'updated_at': now,
        })


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def export_csv(request):
    resource = request.query_params.get('resource', 'customers')
    output = StringIO()
    writer = csv.writer(output)
    company = request.user.company
    if resource == 'leads':
        writer.writerow(['Name','Email','Organization','Status','Estimated value','Probability'])
        for row in Lead.objects.filter(company=company):
            writer.writerow([row.name,row.email,row.organization,row.status,row.estimated_value,row.probability])
    elif resource == 'tasks':
        writer.writerow(['Title','Status','Priority','Progress','Assignee','Due date'])
        for row in Task.objects.filter(company=company).select_related('assigned_to'):
            writer.writerow([row.title,row.status,row.priority,row.progress,row.assigned_to.email if row.assigned_to else '',row.due_date or ''])
    elif resource == 'tickets':
        writer.writerow(['Subject','Status','Priority','Customer','Assignee','Created'])
        for row in Ticket.objects.filter(company=company).select_related('customer','assigned_to'):
            writer.writerow([row.subject,row.status,row.priority,row.customer.name if row.customer else '',row.assigned_to.email if row.assigned_to else '',row.created_at])
    elif resource == 'team':
        from apps.accounts.models import User
        writer.writerow(['First name','Last name','Email','Role','Job title','Active'])
        for row in User.objects.filter(company=company):
            writer.writerow([row.first_name,row.last_name,row.email,row.role,row.job_title,row.is_active])
    else:
        writer.writerow(['Name','Email','Phone','Organization','Active'])
        for row in Customer.objects.filter(company=company):
            writer.writerow([row.name,row.email,row.phone,row.organization,row.is_active])
    response = HttpResponse(output.getvalue(), content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="flowpilot-{resource}.csv"'
    return response


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def export_pdf(request):
    company = request.user.company
    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4
    pdf.setTitle(f'{company.name} Business Report')
    pdf.setFont('Helvetica-Bold', 18)
    pdf.drawString(50, height - 60, f'{company.name} — Business Summary')
    pdf.setFont('Helvetica', 11)
    metrics = [
        ('Customers', Customer.objects.filter(company=company).count()),
        ('Leads', Lead.objects.filter(company=company).count()),
        ('Open tasks', Task.objects.filter(company=company).exclude(status='DONE').count()),
        ('Open tickets', Ticket.objects.filter(company=company).exclude(status='CLOSED').count()),
        ('Documents', Document.objects.filter(company=company).count()),
    ]
    y = height - 105
    for label, value in metrics:
        pdf.drawString(60, y, f'{label}: {value}')
        y -= 24
    pdf.setFont('Helvetica-Bold', 13)
    pdf.drawString(50, y - 10, 'Recent Tasks')
    y -= 38
    pdf.setFont('Helvetica', 9)
    for task in Task.objects.filter(company=company)[:20]:
        pdf.drawString(60, y, f'{task.title[:65]} | {task.status} | {task.priority} | {task.progress}%')
        y -= 18
        if y < 60:
            pdf.showPage(); y = height - 60
    pdf.save()
    buffer.seek(0)
    response = HttpResponse(buffer.read(), content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="flowpilot-business-report.pdf"'
    return response
