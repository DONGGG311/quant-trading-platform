from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import OrderViewSet, PositionListView, AccountSummaryView

router = DefaultRouter()
router.register(r'orders', OrderViewSet, basename='order')

urlpatterns = [
    path('positions/', PositionListView.as_view(), name='position_list'),
    path('account/', AccountSummaryView.as_view(), name='account_summary'),
    path('', include(router.urls)),
]
