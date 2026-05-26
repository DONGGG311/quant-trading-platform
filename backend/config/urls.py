from django.contrib import admin
from django.urls import path, include

from apps.users.views import GetUserProfileView, UpdateUserProfileView, ChangePasswordView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/user/profile/', GetUserProfileView.as_view(), name='user_profile'),
    path('api/user/profile/update/', UpdateUserProfileView.as_view(), name='user_profile_update'),
    path('api/user/change_password/', ChangePasswordView.as_view(), name='user_change_password'),
    path('api/users/', include('apps.users.urls')),
    path('api/market/', include('apps.market.urls')),
    path('api/strategies/', include('apps.strategy.urls')),
    path('api/backtest/', include('apps.backtest.urls')),
    path('api/trade/', include('apps.trade.urls')),
    path('api/risk/', include('apps.risk.urls')),
    path('api/', include('apps.marketdata.urls')),
]
