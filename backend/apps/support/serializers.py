from rest_framework import serializers
from .models import Ticket, TicketMessage

class TicketMessageSerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(source='author.get_full_name', read_only=True)
    class Meta:
        model = TicketMessage
        exclude = ['company']
        read_only_fields = ['author','created_at','updated_at']

    def validate_ticket(self, value):
        if value.company_id != self.context['request'].user.company_id:
            raise serializers.ValidationError('Invalid ticket.')
        return value

class TicketSerializer(serializers.ModelSerializer):
    assigned_to_name = serializers.CharField(source='assigned_to.get_full_name', read_only=True)
    customer_name = serializers.CharField(source='customer.name', read_only=True)
    messages = TicketMessageSerializer(many=True, read_only=True)
    class Meta:
        model = Ticket
        exclude = ['company']
        read_only_fields = ['created_by','created_at','updated_at']

    def validate(self, attrs):
        company_id = self.context['request'].user.company_id
        for field in ('assigned_to','customer'):
            value = attrs.get(field)
            if value and value.company_id != company_id:
                raise serializers.ValidationError({field: 'Must belong to your company.'})
        return attrs
