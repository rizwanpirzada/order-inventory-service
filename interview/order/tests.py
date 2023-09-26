import pytest
from rest_framework.test import APIClient

from interview.inventory.models import Inventory, InventoryLanguage, InventoryType
from interview.order.models import Order, OrderTag


@pytest.fixture
def client():
    return APIClient()


@pytest.fixture
def inventory_type(db):
    return InventoryType.objects.create(name='Film')


@pytest.fixture
def inventory_language(db):
    return InventoryLanguage.objects.create(name='English')


@pytest.fixture
def inventory(db, inventory_type, inventory_language):
    return Inventory.objects.create(
        name='Inception',
        type=inventory_type,
        language=inventory_language,
        metadata={
            'year': 2010,
            'actors': ['Leonardo DiCaprio'],
            'imdb_rating': '8.8',
            'rotten_tomatoes_rating': 87,
        },
    )


@pytest.fixture
def order(db, inventory):
    return Order.objects.create(
        inventory=inventory,
        start_date='2023-01-01',
        embargo_date='2023-12-31',
    )


@pytest.mark.django_db
def test_order_list_returns_200(client, order):
    response = client.get('/orders/')
    assert response.status_code == 200


@pytest.mark.django_db
def test_deactivate_order(client, order):
    response = client.post(f'/orders/{order.id}/deactivate/')
    assert response.status_code == 200
    order.refresh_from_db()
    assert order.is_active is False


@pytest.mark.django_db
def test_date_range_returns_orders(client, order):
    response = client.get('/orders/date-range/?start_date=2023-01-01&embargo_date=2023-12-31')
    assert response.status_code == 200
    data = response.json()
    assert len(data['orders']) >= 1


@pytest.mark.django_db
def test_date_range_missing_params_returns_400(client):
    response = client.get('/orders/date-range/')
    assert response.status_code == 400


@pytest.mark.django_db
def test_order_tags_empty(client, order):
    response = client.get(f'/orders/{order.id}/tags/')
    assert response.status_code == 200
    assert response.json()['tags'] == []
