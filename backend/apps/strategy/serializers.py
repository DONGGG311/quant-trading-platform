from rest_framework import serializers
from .models import Strategy


class StrategySerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)

    class Meta:
        model = Strategy
        fields = ['id', 'user', 'username', 'name', 'strategy_type', 'params', 'created_at', 'updated_at']
        read_only_fields = ['id', 'user', 'username', 'created_at', 'updated_at']


class OHLCRecordSerializer(serializers.Serializer):
    date = serializers.CharField(max_length=20)
    open = serializers.FloatField()
    high = serializers.FloatField()
    low = serializers.FloatField()
    close = serializers.FloatField()
    volume = serializers.IntegerField(default=0)


class BacktestInputSerializer(serializers.Serializer):
    data = OHLCRecordSerializer(many=True)
    initial_capital = serializers.DecimalField(max_digits=20, decimal_places=4)
    commission_rate = serializers.DecimalField(max_digits=6, decimal_places=5)
    short_period = serializers.IntegerField(default=5, min_value=2)
    long_period = serializers.IntegerField(default=20, min_value=3)

    def validate(self, attrs):
        short_period = attrs.get('short_period', 5)
        long_period = attrs.get('long_period', 20)
        if short_period >= long_period:
            raise serializers.ValidationError('short_period 必须小于 long_period')
        return attrs
