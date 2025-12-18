""" Auth middlewares """
import jwt
from django.http import JsonResponse
from sensai.apps.base.models import Company, User

class CompanySelectionMiddleware:
    """
    Middleware to allow a user to have more than one company.
    It changes the company based con the company_id property
    of the JWT token.
    """
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Code to be executed for each request before
        # the view (and later middleware) are called.
        token = request.META.get('HTTP_AUTHORIZATION', None)
        # if token:
        #     token = token.split(" ")[1]
        #     token_data = jwt.decode(token, None, None)
        #     company_id = token_data.get('company_id', None)
        #     user = User.objects.get(pk=token_data['user_id'])
        #     try:
        #         company = user.companies.get(pk=company_id)
        #     except Company.DoesNotExist:
        #         return JsonResponse({'message': 'Unauthorized request'}, status=401)
        #     user.company = company
        #     user.save()
        #     request.user = user

        response = self.get_response(request)
        return response
