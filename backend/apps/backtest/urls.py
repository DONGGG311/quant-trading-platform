from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import BacktestViewSet

router = DefaultRouter()
router.register(r'', BacktestViewSet, basename='backtest')

urlpatterns = [
    path('', include(router.urls)),
]
