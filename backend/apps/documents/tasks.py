import json
from pathlib import Path
from celery import shared_task
from pypdf import PdfReader
from .models import Document


@shared_task
def extract_document_text(document_id):
    doc = Document.objects.filter(id=document_id).first()
    if not doc:
        return 'Not found'
    doc.status = Document.Status.PROCESSING
    doc.save(update_fields=['status', 'updated_at'])
    try:
        suffix = Path(doc.file.name).suffix.lower()
        path = doc.file.path
        if suffix == '.pdf':
            reader = PdfReader(path)
            text = '\n'.join(page.extract_text() or '' for page in reader.pages)
        else:
            text = Path(path).read_text(encoding='utf-8', errors='ignore')
            if suffix == '.json':
                text = json.dumps(json.loads(text), indent=2)
        doc.extracted_text = text[:500000]
        doc.status = Document.Status.READY
        doc.processing_error = ''
        doc.save(update_fields=['extracted_text', 'status', 'processing_error', 'updated_at'])
        return f'Extracted {len(text)} characters'
    except Exception as exc:
        doc.status = Document.Status.FAILED
        doc.processing_error = str(exc)[:1000]
        doc.save(update_fields=['status', 'processing_error', 'updated_at'])
        raise
