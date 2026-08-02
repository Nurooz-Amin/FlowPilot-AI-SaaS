from rest_framework import serializers
from .models import Task

class TaskSerializer(serializers.ModelSerializer):
    assigned_to_name = serializers.CharField(source='assigned_to.get_full_name', read_only=True)
    created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True)
    customer_name = serializers.CharField(source='related_customer.name', read_only=True)
    class Meta:
        model = Task
        exclude = ['company']
        read_only_fields = ['created_by','created_at','updated_at']

    def validate_progress(self, value):
        if value > 100:
            raise serializers.ValidationError('Progress cannot exceed 100.')
        return value

    def validate_assigned_to(self, value):
        user = self.context['request'].user
        if value and value.company_id != user.company_id:
            raise serializers.ValidationError('Assignee must belong to your company.')
        if user.role == 'EMPLOYEE' and value != user:
            raise serializers.ValidationError('Employees cannot reassign tasks.')
        return value

    def validate_related_customer(self, value):
        if value and value.company_id != self.context['request'].user.company_id:
            raise serializers.ValidationError('Customer must belong to your company.')
        return value
