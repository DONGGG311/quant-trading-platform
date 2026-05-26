from rest_framework import serializers
from .models import Stock, KLine


class StockSerializer(serializers.ModelSerializer):
    class Meta:
        model = Stock
        fields = '__all__'


class KLineSerializer(serializers.ModelSerializer):
    class Meta:
        model = KLine
        fields = '__all__'


class MarketPriceSerializer(serializers.Serializer):
    date = serializers.CharField(read_only=True)
    open = serializers.DecimalField(max_digits=12, decimal_places=4)
    high = serializers.DecimalField(max_digits=12, decimal_places=4)
    low = serializers.DecimalField(max_digits=12, decimal_places=4)
    close = serializers.DecimalField(max_digits=12, decimal_places=4)
    volume = serializers.IntegerField()
