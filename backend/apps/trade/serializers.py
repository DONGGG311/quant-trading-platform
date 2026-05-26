from rest_framework import serializers
from .models import Order, Position
from apps.risk.models import RiskRule
from apps.marketdata.models import DailyPrice

INITIAL_CAPITAL = 100000


class OrderSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)

    class Meta:
        model = Order
        fields = ['id', 'user', 'username', 'symbol', 'order_type', 'quantity', 'price', 'status', 'created_at']
        read_only_fields = ['id', 'user', 'username', 'status', 'created_at']


class PlaceOrderSerializer(serializers.Serializer):
    symbol = serializers.CharField(max_length=20)
    order_type = serializers.ChoiceField(choices=[('BUY', '买入'), ('SELL', '卖出')])
    quantity = serializers.IntegerField(min_value=1)
    price = serializers.DecimalField(max_digits=12, decimal_places=4, required=False, allow_null=True)

    def validate_quantity(self, value):
        if value <= 0:
            raise serializers.ValidationError('数量必须大于0')
        return value

    def validate(self, attrs):
        user = self.context['request'].user
        order_type = attrs.get('order_type')

        if order_type != 'BUY':
            return attrs

        try:
            rule = RiskRule.objects.get(user=user, rule_type='max_position_percent')
            max_pct = rule.value
        except RiskRule.DoesNotExist:
            return attrs

        symbol = attrs['symbol'].upper()
        quantity = attrs['quantity']
        price = attrs.get('price')

        if price is not None:
            order_price = float(price)
        else:
            latest = DailyPrice.objects.filter(symbol=symbol).order_by('-date').first()
            if not latest:
                return attrs
            order_price = float(latest.close)

        positions = Position.objects.filter(user=user)
        existing = positions.filter(symbol=symbol).first()
        existing_qty = existing.quantity if existing else 0
        new_qty = existing_qty + quantity
        projected_value = new_qty * order_price

        total_market_value = 0.0
        for pos in positions:
            if pos.symbol == symbol:
                total_market_value += projected_value
            else:
                latest = DailyPrice.objects.filter(symbol=pos.symbol).order_by('-date').first()
                p_price = float(latest.close) if latest else float(pos.avg_cost)
                total_market_value += p_price * pos.quantity

        if not positions.filter(symbol=symbol).exists():
            total_market_value += projected_value

        total_cost = sum(float(pos.avg_cost) * pos.quantity for pos in positions)
        total_assets = INITIAL_CAPITAL - total_cost + total_market_value

        if total_assets > 0 and (projected_value / total_assets) > max_pct:
            projected_pct = projected_value / total_assets * 100
            max_pct_val = max_pct * 100
            raise serializers.ValidationError(
                f'风控限制：{symbol} 买入后仓位占比将达 {projected_pct:.1f}%，'
                f'超过最大限制 {max_pct_val:.0f}%，订单已拒绝'
            )

        return attrs

    def create(self, validated_data):
        user = self.context['request'].user
        price = validated_data.get('price')

        order = Order.objects.create(
            user=user,
            symbol=validated_data['symbol'].upper(),
            order_type=validated_data['order_type'],
            quantity=validated_data['quantity'],
            price=price,
            status='PENDING',
        )

        if price is None:
            self._update_position(user, order)

        return order

    def _update_position(self, user, order):
        position, _ = Position.objects.get_or_create(user=user, symbol=order.symbol)
        if order.order_type == 'BUY':
            total_qty = position.quantity + order.quantity
            if order.price is not None and total_qty > 0:
                position.avg_cost = ((position.avg_cost * position.quantity) + order.price * order.quantity) / total_qty
            position.quantity = total_qty
        else:
            position.quantity = max(position.quantity - order.quantity, 0)
        position.save()


class PositionSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)

    class Meta:
        model = Position
        fields = ['id', 'user', 'username', 'symbol', 'quantity', 'avg_cost']
        read_only_fields = ['id', 'user', 'username']
