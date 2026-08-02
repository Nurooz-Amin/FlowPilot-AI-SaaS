import json
from datetime import datetime, timezone as dt_timezone
import stripe
from django.conf import settings
from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt
from rest_framework import mixins, permissions, status, viewsets
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from apps.common.permissions import IsCompanyMember
from .models import PaymentEvent, Plan, Subscription
from .serializers import PlanSerializer, SubscriptionSerializer

class PlanViewSet(mixins.ListModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    queryset = Plan.objects.filter(is_active=True)
    serializer_class = PlanSerializer
    permission_classes = [permissions.AllowAny]
    pagination_class = None

class SubscriptionViewSet(mixins.ListModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    serializer_class = SubscriptionSerializer
    permission_classes = [permissions.IsAuthenticated, IsCompanyMember]
    def get_queryset(self):
        return Subscription.objects.filter(company=self.request.user.company).select_related('plan')

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated, IsCompanyMember])
def create_checkout_session(request):
    if request.user.role not in {'OWNER','ADMIN'}:
        return Response({'detail': 'Only owners and admins can manage billing.'}, status=status.HTTP_403_FORBIDDEN)
    if not settings.STRIPE_SECRET_KEY:
        return Response({'detail': 'Stripe is not configured. Add STRIPE_SECRET_KEY to .env.'}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
    plan = Plan.objects.filter(id=request.data.get('plan_id'), is_active=True).first()
    if not plan or not plan.stripe_price_id:
        return Response({'detail': 'Selected plan has no Stripe price ID.'}, status=status.HTTP_400_BAD_REQUEST)
    stripe.api_key = settings.STRIPE_SECRET_KEY
    company = request.user.company
    session = stripe.checkout.Session.create(
        mode='subscription',
        line_items=[{'price': plan.stripe_price_id, 'quantity': 1}],
        customer_email=request.user.email,
        success_url=settings.STRIPE_SUCCESS_URL,
        cancel_url=settings.STRIPE_CANCEL_URL,
        metadata={'company_id': str(company.id), 'plan_id': str(plan.id)},
        subscription_data={'metadata': {'company_id': str(company.id), 'plan_id': str(plan.id)}},
    )
    return Response({'checkout_url': session.url, 'session_id': session.id})

@csrf_exempt
def stripe_webhook(request):
    if not settings.STRIPE_WEBHOOK_SECRET:
        return HttpResponse('Webhook secret not configured', status=503)
    try:
        event = stripe.Webhook.construct_event(request.body, request.META.get('HTTP_STRIPE_SIGNATURE',''), settings.STRIPE_WEBHOOK_SECRET)
    except (ValueError, stripe.error.SignatureVerificationError):
        return HttpResponse(status=400)
    event_id = event['id']
    if PaymentEvent.objects.filter(stripe_event_id=event_id).exists():
        return HttpResponse(status=200)
    record = PaymentEvent.objects.create(stripe_event_id=event_id, event_type=event['type'], payload=json.loads(request.body))
    obj = event['data']['object']
    metadata = obj.get('metadata', {})
    if event['type'] in {'customer.subscription.created','customer.subscription.updated','customer.subscription.deleted'}:
        from apps.companies.models import Company
        company = Company.objects.filter(id=metadata.get('company_id')).first()
        plan = Plan.objects.filter(id=metadata.get('plan_id')).first()
        if company and plan:
            period_end = obj.get('current_period_end')
            Subscription.objects.update_or_create(
                company=company,
                stripe_subscription_id=obj.get('id',''),
                defaults={
                    'plan': plan,
                    'status': obj.get('status','incomplete'),
                    'stripe_customer_id': obj.get('customer',''),
                    'current_period_end': datetime.fromtimestamp(period_end, tz=dt_timezone.utc) if period_end else None,
                    'cancel_at_period_end': obj.get('cancel_at_period_end', False),
                },
            )
    record.processed = True
    record.save(update_fields=['processed','updated_at'])
    return HttpResponse(status=200)
