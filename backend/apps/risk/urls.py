from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import RiskRuleViewSet

router = DefaultRouter()
router.register(r'rules', RiskRuleViewSet, basename='risk_rule')

urlpatterns = [
    path('', include(router.urls)),
]
