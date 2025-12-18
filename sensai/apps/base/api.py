from sensai.apps.base.models import User, Company, PaidSource
from sensai.apps.base.serializers import UserSerializer, CompanySerializer, PaidSourceSerializer
from rest_framework.decorators import action
from rest_framework import viewsets, permissions, renderers

class CompanyViewSet(viewsets.ModelViewSet):
    """
    This viewset automatically provides `list`, `create`, `retrieve`,
    `update` and `destroy` actions.
    """
    queryset = Company.objects.all()
    serializer_class = CompanySerializer
    permission_classes = (permissions.IsAdminUser,)

class UserViewSet(viewsets.ModelViewSet):
    """
    This viewset automatically provides `list`, `create`, `retrieve`,
    `update` and `destroy` actions.
    """
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = (permissions.IsAdminUser,)

    @action(detail=True, renderer_classes=[renderers.StaticHTMLRenderer])
    def perform_create(self, serializer):
        serializer.save(company=self.request.company)

class PaidSourceViewSet(viewsets.ModelViewSet):
    """
    This viewset automatically provides `list`, `create`, `retrieve`,
    `update` and `destroy` actions.
    """
    queryset = PaidSource.objects.all()
    serializer_class = PaidSourceSerializer
    #permission_classes = (permissions.IsAdminUser,)
