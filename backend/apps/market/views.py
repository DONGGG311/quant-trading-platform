from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Stock, KLine
from .serializers import StockSerializer, KLineSerializer, MarketPriceSerializer
from apps.marketdata.models import DailyPrice


class StockViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Stock.objects.filter(is_active=True)
    serializer_class = StockSerializer
    permission_classes = [IsAuthenticated]


class KLineViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = KLine.objects.all()
    serializer_class = KLineSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['stock', 'freq', 'trade_date']


class StockListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        search = request.query_params.get('search', '').strip().upper()

        symbols = DailyPrice.objects.values_list('symbol', flat=True).distinct().order_by('symbol')

        if search:
            symbols = [s for s in symbols if search in s]

        results = [{'symbol': s, 'name': s} for s in symbols]

        return Response({
            'code': 200,
            'message': 'success',
            'data': {
                'count': len(results),
                'results': results,
            },
        })


class MarketDataView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        symbol = request.query_params.get('symbol', '').strip().upper()
        start_date = request.query_params.get('start_date')
        end_date = request.query_params.get('end_date')

        if not symbol:
            return Response({
                'code': 400,
                'message': '请提供股票代码(symbol)',
                'data': None,
            })

        queryset = DailyPrice.objects.filter(symbol=symbol)

        if start_date:
            queryset = queryset.filter(date__gte=start_date)
        if end_date:
            queryset = queryset.filter(date__lte=end_date)

        queryset = queryset.order_by('date')

        data = list(queryset.values('date', 'open', 'high', 'low', 'close', 'volume'))

        return Response({
            'code': 200,
            'message': 'success',
            'data': {
                'symbol': symbol,
                'count': len(data),
                'results': [
                    {
                        'date': item['date'].strftime('%Y-%m-%d') if hasattr(item['date'], 'strftime') else str(item['date']),
                        'open': float(item['open']),
                        'high': float(item['high']),
                        'low': float(item['low']),
                        'close': float(item['close']),
                        'volume': item['volume'],
                    }
                    for item in data
                ],
            },
        })
