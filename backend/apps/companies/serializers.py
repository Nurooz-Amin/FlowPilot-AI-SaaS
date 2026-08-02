from rest_framework import serializers
from .models import Company

class CompanySerializer(serializers.ModelSerializer):
    owner_name = serializers.CharField(source='owner.get_full_name', read_only=True)
    class Meta:
        model = Company
        fields = ['id','name','slug','owner','owner_name','logo','industry','phone','website','address','is_active','created_at','updated_at']
        read_only_fields = ['owner','slug','created_at','updated_at']
