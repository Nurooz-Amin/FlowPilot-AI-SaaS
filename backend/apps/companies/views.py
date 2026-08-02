from django.utils.text import slugify
from rest_framework import permissions, viewsets
from rest_framework.exceptions import PermissionDenied
from .models import Company
from .serializers import CompanySerializer

class CompanyViewSet(viewsets.ModelViewSet):
    serializer_class = CompanySerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Company.objects.filter(id=self.request.user.company_id)

    def perform_create(self, serializer):
        raise PermissionDenied('Create a company through the registration endpoint.')

    def perform_update(self, serializer):
        if self.request.user.role not in {'OWNER','ADMIN'}:
            raise PermissionDenied('Only owners and admins can update company settings.')
        company = serializer.save()
        if not company.slug:
            company.slug = slugify(company.name)
            company.save(update_fields=['slug'])
