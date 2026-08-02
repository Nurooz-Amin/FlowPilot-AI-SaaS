import pytest
from apps.accounts.models import User
from apps.companies.models import Company
from apps.crm.models import Customer

@pytest.mark.django_db
def test_customer_list_is_tenant_scoped(api_client, company, user):
    Customer.objects.create(company=company, name='Visible Customer', email='visible@example.com', created_by=user)
    other_owner = User.objects.create_user(email='other@example.com', password='StrongPass123!', role='OWNER')
    other = Company.objects.create(name='Other Co', slug='other-co', owner=other_owner)
    other_owner.company = other; other_owner.save(update_fields=['company'])
    Customer.objects.create(company=other, name='Hidden Customer', email='hidden@example.com', created_by=other_owner)
    response = api_client.get('/api/customers/')
    assert response.status_code == 200
    names = [item['name'] for item in response.data['results']]
    assert names == ['Visible Customer']
