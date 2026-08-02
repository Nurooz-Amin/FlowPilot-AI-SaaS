from rest_framework import generics, permissions, viewsets
from rest_framework.exceptions import PermissionDenied
from apps.common.permissions import IsAdminOrAbove
from .models import User
from .serializers import RegisterSerializer, TeamMemberCreateSerializer, UserSerializer

class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]

class CurrentUserView(generics.RetrieveUpdateAPIView):
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]
    def get_object(self):
        return self.request.user

class TeamMemberViewSet(viewsets.ModelViewSet):
    permission_classes = [permissions.IsAuthenticated, IsAdminOrAbove]
    search_fields = ['email','first_name','last_name','job_title']
    ordering_fields = ['date_joined','first_name','role']

    def get_queryset(self):
        return User.objects.filter(company=self.request.user.company).order_by('-date_joined')

    def get_serializer_class(self):
        return TeamMemberCreateSerializer if self.action in {'create','update','partial_update'} else UserSerializer

    def perform_destroy(self, instance):
        if instance == self.request.user or instance.role == User.Roles.OWNER:
            raise PermissionDenied('The current user or company owner cannot be deleted.')
        instance.delete()
