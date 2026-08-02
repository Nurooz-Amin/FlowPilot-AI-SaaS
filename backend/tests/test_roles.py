import pytest
from rest_framework.test import APIClient
from apps.accounts.models import User
from apps.crm.models import Customer
from apps.work.models import Task


@pytest.mark.django_db
def test_employee_cannot_create_customer(company):
    employee = User.objects.create_user(email='employee-test@example.com', password='StrongPass123!', role='EMPLOYEE', company=company)
    client = APIClient()
    client.force_authenticate(user=employee)
    response = client.post('/api/customers/', {'name': 'Forbidden Customer'}, format='json')
    assert response.status_code == 403
    assert not Customer.objects.filter(name='Forbidden Customer').exists()


@pytest.mark.django_db
def test_employee_sees_only_assigned_tasks(company, user):
    employee = User.objects.create_user(email='employee2@example.com', password='StrongPass123!', role='EMPLOYEE', company=company)
    visible = Task.objects.create(company=company, title='Visible task', assigned_to=employee, created_by=user)
    Task.objects.create(company=company, title='Hidden task', assigned_to=user, created_by=user)
    client = APIClient()
    client.force_authenticate(user=employee)
    response = client.get('/api/tasks/')
    assert response.status_code == 200
    assert [row['id'] for row in response.data['results']] == [str(visible.id)]


@pytest.mark.django_db
def test_current_user_cannot_promote_self(company):
    employee = User.objects.create_user(email='employee3@example.com', password='StrongPass123!', role='EMPLOYEE', company=company)
    client = APIClient()
    client.force_authenticate(user=employee)
    response = client.patch('/api/auth/me/', {'role': 'OWNER'}, format='json')
    assert response.status_code == 200
    employee.refresh_from_db()
    assert employee.role == 'EMPLOYEE'
