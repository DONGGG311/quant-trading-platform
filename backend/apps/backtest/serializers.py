from rest_framework import serializers
from .models import Backtest


class BacktestSerializer(serializers.ModelSerializer):
    class Meta:
        model = Backtest
        fields = '__all__'
        read_only_fields = ['status', 'total_return', 'annual_return', 'max_drawdown',
                            'sharpe_ratio', 'win_rate', 'created_at', 'finished_at']
