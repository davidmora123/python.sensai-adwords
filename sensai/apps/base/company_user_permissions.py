from rest_framework import permissions
from .models import UserCompany

class CompanyAdminPermission(permissions.BasePermission):
    """
    Class that represents a company user and their admin role.
    """

    message = "Your user doesn't have permission to perform this action, contact your admin."

    def has_permission(self, request, view):
        """
        Check if user has admin role.
        """
        user_company_role = UserCompany.objects.get(user=request.user, company=request.user.company).role
        return user_company_role == 'admin'
