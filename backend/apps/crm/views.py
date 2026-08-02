from apps.common.permissions import IsManagerWriteOrReadOnly
from apps.common.viewsets import TenantModelViewSet
from .models import Customer, Lead
from .serializers import CustomerSerializer, LeadSerializer

class CustomerViewSet(TenantModelViewSet):
    permission_classes = [IsManagerWriteOrReadOnly]
    queryset = Customer.objects.select_related('created_by').all()
    serializer_class = CustomerSerializer
    search_fields = ['name','email','phone','organization']
    filterset_fields = ['is_active']
    ordering_fields = ['name','created_at']
    def perform_create(self, serializer):
        instance = serializer.save(company=self.request.user.company, created_by=self.request.user)
        self._audit('created', instance)

class LeadViewSet(TenantModelViewSet):
    permission_classes = [IsManagerWriteOrReadOnly]
    queryset = Lead.objects.select_related('owner').all()
    serializer_class = LeadSerializer
    search_fields = ['name','email','phone','organization','source']
    filterset_fields = ['status','source','owner']
    ordering_fields = ['created_at','estimated_value','probability']
