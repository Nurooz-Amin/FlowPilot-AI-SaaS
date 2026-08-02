from rest_framework import permissions, viewsets
from .permissions import IsCompanyMember

class TenantModelViewSet(viewsets.ModelViewSet):
    permission_classes = [permissions.IsAuthenticated, IsCompanyMember]

    def get_queryset(self):
        qs = super().get_queryset()
        return qs.filter(company=self.request.user.company)

    def perform_create(self, serializer):
        instance = serializer.save(company=self.request.user.company)
        self._audit('created', instance)

    def perform_update(self, serializer):
        instance = serializer.save()
        self._audit('updated', instance)

    def perform_destroy(self, instance):
        self._audit('deleted', instance)
        instance.delete()

    def _audit(self, action, instance):
        from apps.audit.models import ActivityLog
        ActivityLog.objects.create(
            company=self.request.user.company,
            actor=self.request.user,
            action=action,
            entity_type=instance.__class__.__name__,
            entity_id=str(instance.pk),
            description=f'{self.request.user.get_full_name() or self.request.user.email} {action} {instance}',
            ip_address=self.request.META.get('REMOTE_ADDR'),
        )
