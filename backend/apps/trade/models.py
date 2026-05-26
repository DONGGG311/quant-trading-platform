from django.db import models
from apps.users.models import User


class Order(models.Model):
    ORDER_TYPE_CHOICES = [
        ('BUY', '买入'),
        ('SELL', '卖出'),
    ]
    STATUS_CHOICES = [
        ('PENDING', '待成交'),
        ('FILLED', '已成交'),
        ('CANCELLED', '已撤销'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='orders')
    symbol = models.CharField(max_length=20, verbose_name='股票代码')
    order_type = models.CharField(max_length=10, choices=ORDER_TYPE_CHOICES, verbose_name='买卖方向')
    quantity = models.IntegerField(default=1, verbose_name='数量')
    price = models.DecimalField(max_digits=12, decimal_places=4, null=True, blank=True, verbose_name='限价单价')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING', verbose_name='状态')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        db_table = 'trade_order'
        verbose_name = '订单'
        verbose_name_plural = verbose_name

    def __str__(self):
        return f'{self.symbol} {self.order_type} {self.quantity}'

    @property
    def is_market_order(self):
        return self.price is None


class Position(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='positions')
    symbol = models.CharField(max_length=20, verbose_name='股票代码')
    quantity = models.IntegerField(default=0, verbose_name='持仓数量')
    avg_cost = models.DecimalField(max_digits=12, decimal_places=4, default=0, verbose_name='平均成本')

    class Meta:
        db_table = 'trade_position'
        verbose_name = '持仓'
        verbose_name_plural = verbose_name
        unique_together = ['user', 'symbol']

    def __str__(self):
        return f'{self.symbol} x{self.quantity}@{self.avg_cost}'
