from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from .models import RiskRule
from .serializers import RiskRuleSerializer


class RiskRuleViewSet(viewsets.ModelViewSet):
    serializer_class = RiskRuleSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return RiskRule.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
