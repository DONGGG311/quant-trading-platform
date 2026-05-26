from django.db import models


class DailyPrice(models.Model):
    symbol = models.CharField(max_length=20, verbose_name='股票代码')
    date = models.DateField(verbose_name='交易日期')
    open = models.DecimalField(max_digits=12, decimal_places=4, verbose_name='开盘价')
    high = models.DecimalField(max_digits=12, decimal_places=4, verbose_name='最高价')
    low = models.DecimalField(max_digits=12, decimal_places=4, verbose_name='最低价')
    close = models.DecimalField(max_digits=12, decimal_places=4, verbose_name='收盘价')
    adj_close = models.DecimalField(max_digits=12, decimal_places=4, verbose_name='复权收盘价')
    volume = models.BigIntegerField(default=0, verbose_name='成交量')

    class Meta:
        db_table = 'marketdata_daily_price'
        verbose_name = '日线数据'
        verbose_name_plural = verbose_name
        ordering = ['-date']
        indexes = [
            models.Index(fields=['symbol', 'date']),
        ]
        unique_together = ['symbol', 'date']

    def __str__(self):
        return f'{self.symbol} {self.date}'
