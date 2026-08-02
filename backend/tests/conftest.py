import pytest
from rest_framework.test import APIClient
from apps.accounts.models import User
from apps.companies.models import Company

@pytest.fixture
def company(db):
    owner = User.objects.create_user(email='owner1@example.com', password='StrongPass123!', role='OWNER')
    company = Company.objects.create(name='Alpha Co', slug='alpha-co', owner=owner)
    owner.company = company; owner.save(update_fields=['company'])
    return company

@pytest.fixture
def user(company):
    return User.objects.create_user(email='manager@example.com', password='StrongPass123!', role='MANAGER', company=company)

@pytest.fixture
def api_client(user):
    client = APIClient(); client.force_authenticate(user=user); return client


@pytest.fixture
def owner_user(company):
    """Return the owner belonging to the test company."""
    return User.objects.get(pk=company.owner_id)
