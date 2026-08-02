from django.http import FileResponse, Http404
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.common.permissions import DocumentRolePermission
from apps.common.viewsets import TenantModelViewSet
from .models import Document
from .serializers import DocumentSerializer
from .tasks import extract_document_text


class DocumentViewSet(TenantModelViewSet):
    permission_classes = [DocumentRolePermission]
    queryset = Document.objects.select_related('uploaded_by').all()
    serializer_class = DocumentSerializer
    search_fields = ['title','category','description']
    filterset_fields = ['status','category']
    ordering_fields = ['created_at','title','status']

    def _queue_processing(self, document):
        try:
            extract_document_text.delay(str(document.id))
        except Exception:
            extract_document_text.apply(args=[str(document.id)])

    def perform_create(self, serializer):
        instance = serializer.save(company=self.request.user.company, uploaded_by=self.request.user)
        self._audit('uploaded', instance)
        self._queue_processing(instance)

    @action(detail=True, methods=['post'])
    def reprocess(self, request, pk=None):
        document = self.get_object()
        document.status = Document.Status.PENDING
        document.processing_error = ''
        document.save(update_fields=['status','processing_error','updated_at'])
        self._queue_processing(document)
        return Response({'detail': 'Document queued for processing.'})

    @action(detail=True, methods=['get'])
    def preview(self, request, pk=None):
        document = self.get_object()
        return Response({
            'id': str(document.id),
            'title': document.title,
            'status': document.status,
            'text': document.extracted_text[:50000] if document.status == Document.Status.READY else '',
            'processing_error': document.processing_error,
        })

    @action(detail=True, methods=['get'])
    def download(self, request, pk=None):
        document = self.get_object()
        if not document.file:
            raise Http404('Document file not found.')
        try:
            return FileResponse(document.file.open('rb'), as_attachment=True, filename=document.file.name.rsplit('/',1)[-1])
        except (FileNotFoundError, OSError):
            raise Http404('Document file not found.')
