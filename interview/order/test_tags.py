import pytest
from rest_framework.test import APIClient

from interview.inventory.models import Inventory, InventoryLanguage, InventoryType
from interview.order.models import Order, OrderTag


@pytest.fixture
def client():
    return APIClient()


@pytest.fixture
def inventory_type(db):
    return InventoryType.objects.create(name='Series')


@pytest.fixture
def inventory_language(db):
    return InventoryLanguage.objects.create(name='Spanish')


@pytest.fixture
def inventory(db, inventory_type, inventory_language):
    return Inventory.objects.create(
        name='Money Heist',
        type=inventory_type,
        language=inventory_language,
        metadata={
            'year': 2017,
            'actors': ['Álvaro Morte'],
            'imdb_rating': '8.2',
            'rotten_tomatoes_rating': 94,
        },
    )


@pytest.fixture
def order_tag(db):
    return OrderTag.objects.create(name='Thriller')


@pytest.fixture
def order_with_tag(db, inventory, order_tag):
    order = Order.objects.create(
        inventory=inventory,
        start_date='2023-03-01',
        embargo_date='2023-09-30',
    )
    order.tags.add(order_tag)
    return order


@pytest.mark.django_db
def test_order_tag_list_returns_200(client, order_tag):
    response = client.get('/orders/tags/')
    assert response.status_code == 200


@pytest.mark.django_db
def test_order_tags_returns_assigned_tags(client, order_with_tag, order_tag):
    response = client.get(f'/orders/{order_with_tag.id}/tags/')
    assert response.status_code == 200
    tags = response.json()['tags']
    assert any(t['name'] == 'Thriller' for t in tags)


@pytest.mark.django_db
def test_tag_orders_returns_assigned_orders(client, order_with_tag, order_tag):
    response = client.get(f'/orders/tags/{order_tag.id}/orders/')
    assert response.status_code == 200
    orders = response.json()['orders']
    assert len(orders) >= 1


@pytest.mark.django_db
def test_order_tags_not_found_returns_404(client):
    response = client.get('/orders/99999/tags/')
    assert response.status_code == 404


@pytest.mark.django_db
def test_tag_orders_not_found_returns_404(client):
    response = client.get('/orders/tags/99999/orders/')
    assert response.status_code == 404
