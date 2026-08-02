import pytest
from rest_framework.test import APIClient
from apps.accounts.models import User
from apps.companies.models import Company

@pytest.mark.django_db
def test_company_registration_returns_tokens():
    response = APIClient().post('/api/auth/register/', {
        'company_name':'Acme Operations','first_name':'Nurooz','last_name':'Amin','email':'nurooz@example.com','password':'SecurePass123!'
    }, format='json')
    assert response.status_code == 201
    assert response.data['access']
    assert User.objects.get(email='nurooz@example.com').role == 'OWNER'
    assert Company.objects.get(name='Acme Operations').owner.email == 'nurooz@example.com'
