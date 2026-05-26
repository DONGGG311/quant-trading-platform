from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Order, Position
from .serializers import OrderSerializer, PlaceOrderSerializer, PositionSerializer
from apps.marketdata.models import DailyPrice

INITIAL_CAPITAL = 100000


class OrderViewSet(viewsets.ModelViewSet):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user).order_by('-created_at')

    def get_serializer_class(self):
        if self.action == 'place':
            return PlaceOrderSerializer
        return super().get_serializer_class()

    @action(detail=False, methods=['post'])
    def place(self, request):
        serializer = self.get_serializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        order = serializer.save()
        output = OrderSerializer(order)
        return Response({
            'code': 201,
            'message': '订单已提交',
            'data': output.data,
        }, status=status.HTTP_201_CREATED)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class PositionListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        positions = Position.objects.filter(user=request.user)
        serializer = PositionSerializer(positions, many=True)
        return Response({
            'code': 200,
            'message': 'success',
            'data': {
                'count': positions.count(),
                'results': serializer.data,
            },
        })


class AccountSummaryView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        positions = Position.objects.filter(user=request.user)
        total_cost = 0
        total_market_value = 0
        position_details = []

        for pos in positions:
            latest = DailyPrice.objects.filter(symbol=pos.symbol).order_by('-date').first()
            latest_price = float(latest.close) if latest else float(pos.avg_cost)
            cost = float(pos.avg_cost) * pos.quantity
            market_val = latest_price * pos.quantity
            total_cost += cost
            total_market_value += market_val
            position_details.append({
                'symbol': pos.symbol,
                'quantity': pos.quantity,
                'avg_cost': float(pos.avg_cost),
                'latest_price': latest_price,
                'cost': round(cost, 2),
                'market_value': round(market_val, 2),
                'pnl': round(market_val - cost, 2),
            })

        available_cash = INITIAL_CAPITAL - total_cost
        total_assets = available_cash + total_market_value
        total_pnl = total_assets - INITIAL_CAPITAL

        return Response({
            'code': 200,
            'message': 'success',
            'data': {
                'initial_capital': INITIAL_CAPITAL,
                'total_cost': round(total_cost, 2),
                'total_market_value': round(total_market_value, 2),
                'available_cash': round(available_cash, 2),
                'total_assets': round(total_assets, 2),
                'total_pnl': round(total_pnl, 2),
                'total_return_pct': round(total_pnl / INITIAL_CAPITAL * 100, 2),
                'positions': position_details,
            },
        })
