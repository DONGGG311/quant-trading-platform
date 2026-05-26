from django.db import models
from apps.strategy.models import Strategy


class Backtest(models.Model):
    STATUS_CHOICES = [
        ('pending', '等待中'),
        ('running', '运行中'),
        ('completed', '已完成'),
        ('failed', '失败'),
    ]

    strategy = models.ForeignKey(Strategy, on_delete=models.CASCADE, related_name='backtests')
    start_date = models.DateField(verbose_name='开始日期')
    end_date = models.DateField(verbose_name='结束日期')
    initial_capital = models.DecimalField(max_digits=20, decimal_places=4, verbose_name='初始资金')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name='状态')
    total_return = models.DecimalField(max_digits=10, decimal_places=4, null=True, blank=True, verbose_name='总收益率')
    annual_return = models.DecimalField(max_digits=10, decimal_places=4, null=True, blank=True, verbose_name='年化收益率')
    max_drawdown = models.DecimalField(max_digits=10, decimal_places=4, null=True, blank=True, verbose_name='最大回撤')
    sharpe_ratio = models.DecimalField(max_digits=10, decimal_places=4, null=True, blank=True, verbose_name='夏普比率')
    win_rate = models.DecimalField(max_digits=10, decimal_places=4, null=True, blank=True, verbose_name='胜率')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    finished_at = models.DateTimeField(null=True, blank=True, verbose_name='完成时间')

    class Meta:
        db_table = 'backtest'
        verbose_name = '回测任务'
        verbose_name_plural = verbose_name
