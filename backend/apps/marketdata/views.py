from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated

from .models import DailyPrice
from .serializers import DailyPriceSerializer, PriceQuerySerializer


class PriceListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, symbol):
        query_serializer = PriceQuerySerializer(data=request.query_params)
        query_serializer.is_valid(raise_exception=True)

        queryset = DailyPrice.objects.filter(symbol=symbol.upper())

        start_date = query_serializer.validated_data.get('start_date')
        end_date = query_serializer.validated_data.get('end_date')
        if start_date:
            queryset = queryset.filter(date__gte=start_date)
        if end_date:
            queryset = queryset.filter(date__lte=end_date)

        page = query_serializer.validated_data.get('page')
        page_size = query_serializer.validated_data.get('page_size')
        offset = (page - 1) * page_size
        total = queryset.count()
        results = queryset[offset:offset + page_size]

        serializer = DailyPriceSerializer(results, many=True)
        return Response({
            'code': 200,
            'message': 'success',
            'data': {
                'symbol': symbol.upper(),
                'count': total,
                'page': page,
                'page_size': page_size,
                'results': serializer.data,
            },
        })
