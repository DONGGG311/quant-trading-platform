from django.db import models
from apps.users.models import User


class Strategy(models.Model):
    TYPE_CHOICES = [
        ('MA_CROSS', '双均线交叉'),
        ('MACD', 'MACD'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='strategies')
    name = models.CharField(max_length=100, verbose_name='策略名称')
    strategy_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default='MA_CROSS', verbose_name='策略类型')
    params = models.JSONField(default=dict, verbose_name='参数')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        db_table = 'strategy'
        verbose_name = '策略'
        verbose_name_plural = verbose_name

    def __str__(self):
        return self.name
