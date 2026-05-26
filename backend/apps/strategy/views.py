import pandas as pd
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from strategy_engine import run_ma_crossover_backtest

from .models import Strategy
from .serializers import StrategySerializer, BacktestInputSerializer


class StrategyViewSet(viewsets.ModelViewSet):
    serializer_class = StrategySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Strategy.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=False, methods=['post'], url_path='backtest')
    def run_backtest(self, request):
        input_serializer = BacktestInputSerializer(data=request.data)
        input_serializer.is_valid(raise_exception=True)

        validated = input_serializer.validated_data
        df = pd.DataFrame(validated['data'])
        initial_capital = float(validated['initial_capital'])
        commission_rate = float(validated['commission_rate'])
        short_period = validated['short_period']
        long_period = validated['long_period']

        try:
            result = run_ma_crossover_backtest(
                df=df,
                initial_capital=initial_capital,
                commission_rate=commission_rate,
                short_period=short_period,
                long_period=long_period,
            )
        except ValueError as e:
            return Response(
                {'code': 400, 'message': str(e), 'data': None},
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response({
            'code': 200,
            'message': 'success',
            'data': result,
        })
