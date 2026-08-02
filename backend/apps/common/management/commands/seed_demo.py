from datetime import timedelta

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.accounts.models import User
from apps.audit.models import ActivityLog
from apps.billing.models import Plan, Subscription
from apps.companies.models import Company
from apps.crm.models import Customer, Lead
from apps.documents.models import Document
from apps.support.models import Ticket
from apps.work.models import Task


class Command(BaseCommand):
    help = 'Seed plans and a polished demo company without duplicating data.'

    def handle(self, *args, **options):
        plans = [
            ('Starter','starter',0,5,100,['CRM and tasks','Basic analytics','CSV exports']),
            ('Growth','growth',49,25,1000,['Everything in Starter','AI assistant','PDF reports','Priority support']),
            ('Scale','scale',149,200,10000,['Everything in Growth','Advanced roles','Audit retention','Dedicated support']),
        ]
        plan_objects = {}
        for order, (name, slug, price, users, docs, features) in enumerate(plans):
            plan, _ = Plan.objects.update_or_create(
                slug=slug,
                defaults={'name':name,'monthly_price':price,'max_users':users,'max_documents':docs,'features':features,'sort_order':order},
            )
            plan_objects[slug] = plan

        if User.objects.exists():
            self.stdout.write(self.style.SUCCESS('Plans ready; existing users detected, demo seed skipped.'))
            return

        now = timezone.now()
        owner = User.objects.create_superuser(
            email='owner@flowpilot.local', password='FlowPilot123!', first_name='Nurooz', last_name='Amin', role='OWNER'
        )
        company = Company.objects.create(name='FlowPilot Demo Company', slug='flowpilot-demo', owner=owner, industry='Technology')
        owner.company = company
        owner.save(update_fields=['company'])
        manager = User.objects.create_user(email='manager@flowpilot.local', password='FlowPilot123!', first_name='Sara', last_name='Khan', role='MANAGER', company=company, job_title='Operations Manager')
        employee = User.objects.create_user(email='employee@flowpilot.local', password='FlowPilot123!', first_name='Ali', last_name='Raza', role='EMPLOYEE', company=company, job_title='Customer Success Executive')
        User.objects.create_user(email='sales@flowpilot.local', password='FlowPilot123!', first_name='Maha', last_name='Ahmed', role='EMPLOYEE', company=company, job_title='Sales Executive')
        Subscription.objects.create(company=company, plan=plan_objects['growth'], status='trialing', current_period_end=now+timedelta(days=14))

        customer_data = [
            ('Northstar Retail','hello@northstar.example','Northstar Retail',1),
            ('Vertex Logistics','ops@vertex.example','Vertex Logistics',3),
            ('Apex Health','team@apex.example','Apex Health',5),
            ('Bluebird Studios','hello@bluebird.example','Bluebird Studios',8),
            ('Orbit Foods','admin@orbit.example','Orbit Foods',11),
            ('Summit Learning','contact@summit.example','Summit Learning',13),
        ]
        customers = []
        for name,email,organization,days in customer_data:
            item = Customer.objects.create(company=company,name=name,email=email,organization=organization,created_by=owner)
            Customer.objects.filter(pk=item.pk).update(created_at=now-timedelta(days=days))
            customers.append(item)

        lead_data = [
            ('Ayesha Malik','CloudPeak','QUALIFIED',18500,70,manager,1),
            ('Hamza Shah','NovaWorks','CONTACTED',9000,40,owner,2),
            ('Fatima Noor','Bright Labs','NEW',12500,20,manager,4),
            ('Usman Tariq','Delta Commerce','WON',24000,100,owner,6),
            ('Mariam Ali','Pixel Forge','QUALIFIED',32000,75,manager,8),
            ('Bilal Akram','Core Transit','LOST',7000,0,owner,10),
            ('Zoya Khan','Nexa Systems','CONTACTED',15000,45,manager,12),
        ]
        for name,org,status,value,probability,lead_owner,days in lead_data:
            item=Lead.objects.create(company=company,name=name,email=f'{name.split()[0].lower()}@example.com',organization=org,source='Website',status=status,estimated_value=value,probability=probability,owner=lead_owner)
            Lead.objects.filter(pk=item.pk).update(created_at=now-timedelta(days=days))

        task_data = [
            ('Prepare Q3 client success review','IN_PROGRESS','HIGH',55,3,manager,customers[0]),
            ('Follow up with CloudPeak','TODO','URGENT',0,1,employee,customers[1]),
            ('Review sales proposal','REVIEW','HIGH',85,2,manager,customers[2]),
            ('Update onboarding checklist','DONE','MEDIUM',100,-1,employee,customers[3]),
            ('Resolve billing integration blocker','BLOCKED','URGENT',30,-2,manager,customers[4]),
            ('Schedule Summit product demo','TODO','MEDIUM',10,5,employee,customers[5]),
        ]
        for index,(title,status,priority,progress,due_days,assignee,customer) in enumerate(task_data):
            item=Task.objects.create(company=company,title=title,status=status,priority=priority,progress=progress,due_date=now+timedelta(days=due_days),assigned_to=assignee,created_by=owner,related_customer=customer)
            Task.objects.filter(pk=item.pk).update(created_at=now-timedelta(days=index*2))

        ticket_data = [
            ('Invoice portal access','HIGH','OPEN',customers[0],employee),
            ('Unable to invite a teammate','URGENT','IN_PROGRESS',customers[2],manager),
            ('Export formatting question','LOW','WAITING',customers[3],employee),
            ('Subscription receipt required','MEDIUM','RESOLVED',customers[4],manager),
        ]
        for index,(subject,priority,status,customer,assignee) in enumerate(ticket_data):
            item=Ticket.objects.create(company=company,subject=subject,description=f'{customer.name} requested support regarding {subject.lower()}.',priority=priority,status=status,customer=customer,assigned_to=assignee,created_by=owner)
            Ticket.objects.filter(pk=item.pk).update(created_at=now-timedelta(days=index*3))

        handbook = Document.objects.create(company=company,title='Employee Onboarding Handbook',category='HR',status='READY',uploaded_by=owner,extracted_text='New employees complete account setup on day one, meet their manager, review security policies, and receive a 30-day onboarding plan. Managers schedule weekly check-ins during the first month.')
        handbook.file.save('employee-onboarding.txt', ContentFile(handbook.extracted_text), save=True)
        playbook = Document.objects.create(company=company,title='Sales Qualification Playbook',category='Sales',status='READY',uploaded_by=owner,extracted_text='Qualified leads have a confirmed business need, decision-maker access, budget range, and expected timeline. Every qualified opportunity should have a dated next action and a named owner.')
        playbook.file.save('sales-qualification.txt', ContentFile(playbook.extracted_text), save=True)

        for action,entity,description in [
            ('created','Customer','Nurooz Amin created Northstar Retail'),
            ('updated','Task','Sara Khan updated Prepare Q3 client success review'),
            ('uploaded','Document','Nurooz Amin uploaded Employee Onboarding Handbook'),
            ('created','Ticket','Ali Raza created Invoice portal access'),
        ]:
            ActivityLog.objects.create(company=company,actor=owner,action=action,entity_type=entity,description=description)

        self.stdout.write(self.style.SUCCESS('Demo company created: owner@flowpilot.local / FlowPilot123!'))
