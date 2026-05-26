from django.db import models
from apps.users.models import User


class RiskRule(models.Model):
    RULE_TYPE_CHOICES = [
        ('max_position_percent', '单只股票最大仓位比例'),
        ('stop_loss_percent', '止损比例'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='risk_rules')
    rule_type = models.CharField(max_length=30, choices=RULE_TYPE_CHOICES, default='max_position_percent', verbose_name='规则类型')
    value = models.FloatField(default=0.2, verbose_name='阈值')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        db_table = 'risk_rule'
        verbose_name = '风控规则'
        verbose_name_plural = verbose_name

    def __str__(self):
        return f'{self.get_rule_type_display()} = {self.value}'
