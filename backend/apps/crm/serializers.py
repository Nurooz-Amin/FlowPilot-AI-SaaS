from rest_framework import serializers
from .models import Customer, Lead

class CustomerSerializer(serializers.ModelSerializer):
    created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True)
    class Meta:
        model = Customer
        exclude = ['company']
        read_only_fields = ['created_by','created_at','updated_at']

class LeadSerializer(serializers.ModelSerializer):
    owner_name = serializers.CharField(source='owner.get_full_name', read_only=True)
    class Meta:
        model = Lead
        exclude = ['company']
        read_only_fields = ['created_at','updated_at']

    def validate_probability(self, value):
        if value > 100:
            raise serializers.ValidationError('Probability cannot exceed 100.')
        return value

    def validate_owner(self, value):
        if value and value.company_id != self.context['request'].user.company_id:
            raise serializers.ValidationError('Owner must belong to your company.')
        return value
