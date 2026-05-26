from rest_framework import serializers
from .models import RiskRule


class RiskRuleSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)
    rule_type_label = serializers.CharField(source='get_rule_type_display', read_only=True)

    class Meta:
        model = RiskRule
        fields = ['id', 'user', 'username', 'rule_type', 'rule_type_label', 'value', 'created_at']
        read_only_fields = ['id', 'user', 'username', 'rule_type_label', 'created_at']
