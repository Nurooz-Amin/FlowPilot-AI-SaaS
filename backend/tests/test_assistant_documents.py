import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from rest_framework.test import APIClient

from apps.assistant.models import AIConversation
from apps.documents.models import Document


@pytest.mark.django_db
def test_local_assistant_creates_conversation(owner_user):
    client = APIClient()
    client.force_authenticate(owner_user)
    response = client.post('/api/ai/chat/', {'message': 'Summarize our business health'}, format='json')
    assert response.status_code == 200
    assert response.data['message']['role'] == 'assistant'
    assert AIConversation.objects.filter(company=owner_user.company, created_by=owner_user).exists()


@pytest.mark.django_db
def test_document_upload_is_company_scoped(owner_user, settings):
    settings.CELERY_TASK_ALWAYS_EAGER = True
    client = APIClient()
    client.force_authenticate(owner_user)
    upload = SimpleUploadedFile('policy.txt', b'Company policy text', content_type='text/plain')
    response = client.post('/api/documents/', {'title': 'Policy', 'file': upload}, format='multipart')
    assert response.status_code == 201
    document = Document.objects.get(pk=response.data['id'])
    assert document.company == owner_user.company
