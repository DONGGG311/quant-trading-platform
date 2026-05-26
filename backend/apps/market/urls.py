from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import StockViewSet, KLineViewSet, MarketDataView, StockListView

router = DefaultRouter()
router.register(r'stocks', StockViewSet, basename='stock')
router.register(r'klines', KLineViewSet, basename='kline')

urlpatterns = [
    path('stocks/', StockListView.as_view(), name='stock_list'),
    path('prices/', MarketDataView.as_view(), name='market_prices'),
    path('', include(router.urls)),
]
