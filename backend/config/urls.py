from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView, TokenVerifyView

from apps.accounts.views import CurrentUserView, RegisterView, TeamMemberViewSet
from apps.assistant.views import AIChatView, AIConversationViewSet, AIStatusView
from apps.audit.views import ActivityLogViewSet
from apps.billing.views import PlanViewSet, SubscriptionViewSet, create_checkout_session, stripe_webhook
from apps.companies.views import CompanyViewSet
from apps.crm.views import CustomerViewSet, LeadViewSet
from apps.documents.views import DocumentViewSet
from apps.support.views import TicketMessageViewSet, TicketViewSet
from apps.work.views import DashboardView, TaskViewSet, export_csv, export_pdf

router = DefaultRouter()
router.register('companies', CompanyViewSet, basename='company')
router.register('team', TeamMemberViewSet, basename='team')
router.register('customers', CustomerViewSet, basename='customer')
router.register('leads', LeadViewSet, basename='lead')
router.register('tasks', TaskViewSet, basename='task')
router.register('tickets', TicketViewSet, basename='ticket')
router.register('ticket-messages', TicketMessageViewSet, basename='ticket-message')
router.register('documents', DocumentViewSet, basename='document')
router.register('activity', ActivityLogViewSet, basename='activity')
router.register('plans', PlanViewSet, basename='plan')
router.register('subscriptions', SubscriptionViewSet, basename='subscription')
router.register('ai/conversations', AIConversationViewSet, basename='ai-conversation')

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include(router.urls)),
    path('api/auth/register/', RegisterView.as_view(), name='register'),
    path('api/auth/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/auth/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('api/auth/token/verify/', TokenVerifyView.as_view(), name='token_verify'),
    path('api/auth/me/', CurrentUserView.as_view(), name='me'),
    path('api/dashboard/', DashboardView.as_view(), name='dashboard'),
    path('api/reports/csv/', export_csv, name='export_csv'),
    path('api/reports/pdf/', export_pdf, name='export_pdf'),
    path('api/ai/chat/', AIChatView.as_view(), name='ai_chat'),
    path('api/ai/status/', AIStatusView.as_view(), name='ai_status'),
    path('api/billing/checkout/', create_checkout_session, name='stripe_checkout'),
    path('api/billing/webhook/', stripe_webhook, name='stripe_webhook'),
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
