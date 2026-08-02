from pathlib import Path
from rest_framework import serializers
from .models import Document


class DocumentSerializer(serializers.ModelSerializer):
    uploaded_by_name = serializers.CharField(source='uploaded_by.get_full_name', read_only=True)
    file_name = serializers.SerializerMethodField()
    file_url = serializers.SerializerMethodField()
    file_size = serializers.SerializerMethodField()
    extension = serializers.SerializerMethodField()
    extracted_preview = serializers.SerializerMethodField()

    class Meta:
        model = Document
        exclude = ['company','extracted_text']
        read_only_fields = ['status','processing_error','uploaded_by','created_at','updated_at']

    def get_file_name(self, obj):
        return Path(obj.file.name).name if obj.file else ''

    def get_file_url(self, obj):
        if not obj.file:
            return None
        request = self.context.get('request')
        return request.build_absolute_uri(obj.file.url) if request else obj.file.url

    def get_file_size(self, obj):
        try:
            return obj.file.size if obj.file else 0
        except (FileNotFoundError, OSError):
            return 0

    def get_extension(self, obj):
        return Path(obj.file.name).suffix.lower().lstrip('.') if obj.file else ''

    def get_extracted_preview(self, obj):
        return obj.extracted_text[:320] if obj.status == Document.Status.READY else ''

    def validate_file(self, value):
        if value.size > 10 * 1024 * 1024:
            raise serializers.ValidationError('Maximum file size is 10 MB.')
        allowed = {'.pdf','.txt','.md','.csv','.json'}
        if Path(value.name).suffix.lower() not in allowed:
            raise serializers.ValidationError('Supported files: PDF, TXT, MD, CSV and JSON.')
        return value
