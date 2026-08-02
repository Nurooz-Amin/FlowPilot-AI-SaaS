from rest_framework import mixins, viewsets
from apps.common.permissions import IsCompanyMember
from rest_framework.permissions import IsAuthenticated
from .models import ActivityLog
from .serializers import ActivityLogSerializer

class ActivityLogViewSet(mixins.ListModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    serializer_class = ActivityLogSerializer
    permission_classes = [IsAuthenticated, IsCompanyMember]
    search_fields = ['description','action','entity_type','actor__email']
    filterset_fields = ['action','entity_type','actor']
    ordering_fields = ['created_at']
    def get_queryset(self):
        return ActivityLog.objects.filter(company=self.request.user.company).select_related('actor')
