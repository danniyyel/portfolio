from rest_framework import permissions

class IsGuardianObjectOwnerOrReadOnly(permissions.BasePermission):
    """
    Permite lectura pública (GET, HEAD, OPTIONS).
    Para escritura/edición/borrado exige autenticación JWT y permiso de objeto en Django Guardian (o superusuario).
    """
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        if not request.user or not request.user.is_authenticated:
            return False
        if request.user.is_superuser:
            return True
        perm = (
            'portfolio.delete_project'
            if request.method == 'DELETE'
            else 'portfolio.change_project'
        )
        return obj.owner == request.user or request.user.has_perm(perm, obj)
