import pytest
from django.utils import timezone
from apps.work.models import Task

@pytest.mark.django_db
def test_task_creation_assigns_company_and_creator(api_client, company, user):
    response = api_client.post('/api/tasks/', {
        'title':'Ship onboarding flow','status':'TODO','priority':'HIGH','progress':10,
        'due_date': timezone.now().isoformat(), 'assigned_to': str(user.id)
    }, format='json')
    assert response.status_code == 201
    task = Task.objects.get(id=response.data['id'])
    assert task.company == company
    assert task.created_by == user
