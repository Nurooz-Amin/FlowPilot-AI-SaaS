from apps.common.permissions import IsCompanyMember, TicketRolePermission
from rest_framework.permissions import IsAuthenticated
from apps.common.viewsets import TenantModelViewSet
from .models import Ticket, TicketMessage
from .serializers import TicketMessageSerializer, TicketSerializer

class TicketViewSet(TenantModelViewSet):
    permission_classes = [TicketRolePermission]
    queryset = Ticket.objects.select_related('assigned_to','customer','created_by').prefetch_related('messages').all()
    serializer_class = TicketSerializer
    search_fields = ['subject','description','customer__name']
    filterset_fields = ['status','priority','assigned_to','customer']
    ordering_fields = ['created_at','priority','status']
    def perform_create(self, serializer):
        instance = serializer.save(company=self.request.user.company, created_by=self.request.user)
        self._audit('created', instance)

class TicketMessageViewSet(TenantModelViewSet):
    permission_classes = [IsAuthenticated, IsCompanyMember]
    queryset = TicketMessage.objects.select_related('ticket','author').all()
    serializer_class = TicketMessageSerializer
    filterset_fields = ['ticket','is_internal']
    def perform_create(self, serializer):
        instance = serializer.save(company=self.request.user.company, author=self.request.user)
        self._audit('commented', instance.ticket)
