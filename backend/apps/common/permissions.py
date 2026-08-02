from rest_framework.permissions import BasePermission

ROLE_LEVEL = {'EMPLOYEE': 1, 'MANAGER': 2, 'ADMIN': 3, 'OWNER': 4}

class IsCompanyMember(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.company_id)

class MinimumRole(BasePermission):
    minimum_role = 'EMPLOYEE'
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        return ROLE_LEVEL.get(request.user.role, 0) >= ROLE_LEVEL[self.minimum_role]

class IsManagerOrAbove(MinimumRole):
    minimum_role = 'MANAGER'

class IsAdminOrAbove(MinimumRole):
    minimum_role = 'ADMIN'

class IsOwner(MinimumRole):
    minimum_role = 'OWNER'

class IsManagerWriteOrReadOnly(BasePermission):
    """All company members can read; managers and above can create or modify."""
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated or not request.user.company_id:
            return False
        if request.method in {'GET', 'HEAD', 'OPTIONS'}:
            return True
        return ROLE_LEVEL.get(request.user.role, 0) >= ROLE_LEVEL['MANAGER']


class TaskRolePermission(BasePermission):
    """Managers assign/delete tasks; employees may update only tasks assigned to them."""
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated or not request.user.company_id:
            return False
        if request.method in {'GET', 'HEAD', 'OPTIONS'}:
            return True
        if view.action in {'create', 'destroy'}:
            return ROLE_LEVEL.get(request.user.role, 0) >= ROLE_LEVEL['MANAGER']
        return True

    def has_object_permission(self, request, view, obj):
        if request.method in {'GET', 'HEAD', 'OPTIONS'}:
            return True
        if ROLE_LEVEL.get(request.user.role, 0) >= ROLE_LEVEL['MANAGER']:
            return True
        return view.action in {'update', 'partial_update'} and obj.assigned_to_id == request.user.id


class TicketRolePermission(BasePermission):
    """Members can create/update tickets; managers and above can delete them."""
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated or not request.user.company_id:
            return False
        if view.action == 'destroy':
            return ROLE_LEVEL.get(request.user.role, 0) >= ROLE_LEVEL['MANAGER']
        return True

    def has_object_permission(self, request, view, obj):
        if view.action == 'destroy':
            return ROLE_LEVEL.get(request.user.role, 0) >= ROLE_LEVEL['MANAGER']
        return True


class DocumentRolePermission(BasePermission):
    """Members may upload/read; managers and above may delete documents."""
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated or not request.user.company_id:
            return False
        if view.action == 'destroy':
            return ROLE_LEVEL.get(request.user.role, 0) >= ROLE_LEVEL['MANAGER']
        return True
