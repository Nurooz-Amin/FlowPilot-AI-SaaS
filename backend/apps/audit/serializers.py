from rest_framework import serializers
from .models import ActivityLog


class ActivityLogSerializer(serializers.ModelSerializer):
    actor_name = serializers.SerializerMethodField()

    class Meta:
        model = ActivityLog
        fields = ['id','actor','actor_name','action','entity_type','entity_id','description','metadata','ip_address','created_at','updated_at']
        read_only_fields = fields

    def get_actor_name(self, obj):
        return (obj.actor.get_full_name() or obj.actor.email) if obj.actor else 'System'
