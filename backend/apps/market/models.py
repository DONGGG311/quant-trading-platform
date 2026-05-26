from django.db import models


class Stock(models.Model):
    code = models.CharField(max_length=20, unique=True, verbose_name='股票代码')
    name = models.CharField(max_length=50, verbose_name='股票名称')
    exchange = models.CharField(max_length=10, verbose_name='交易所')
    is_active = models.BooleanField(default=True, verbose_name='是否活跃')

    class Meta:
        db_table = 'market_stock'
        verbose_name = '股票'
        verbose_name_plural = verbose_name

    def __str__(self):
        return f'{self.code} {self.name}'


class KLine(models.Model):
    FREQ_CHOICES = [
        ('1m', '1分钟'),
        ('5m', '5分钟'),
        ('15m', '15分钟'),
        ('30m', '30分钟'),
        ('60m', '60分钟'),
        ('1d', '日线'),
        ('1w', '周线'),
        ('1M', '月线'),
    ]

    stock = models.ForeignKey(Stock, on_delete=models.CASCADE, related_name='klines')
    freq = models.CharField(max_length=10, choices=FREQ_CHOICES, verbose_name='周期')
    trade_date = models.DateField(verbose_name='交易日期')
    open_price = models.DecimalField(max_digits=12, decimal_places=4, verbose_name='开盘价')
    high_price = models.DecimalField(max_digits=12, decimal_places=4, verbose_name='最高价')
    low_price = models.DecimalField(max_digits=12, decimal_places=4, verbose_name='最低价')
    close_price = models.DecimalField(max_digits=12, decimal_places=4, verbose_name='收盘价')
    volume = models.BigIntegerField(default=0, verbose_name='成交量')
    amount = models.DecimalField(max_digits=20, decimal_places=4, default=0, verbose_name='成交额')

    class Meta:
        db_table = 'market_kline'
        verbose_name = 'K线数据'
        verbose_name_plural = verbose_name
        indexes = [
            models.Index(fields=['stock', 'freq', 'trade_date']),
        ]
        unique_together = ['stock', 'freq', 'trade_date']
