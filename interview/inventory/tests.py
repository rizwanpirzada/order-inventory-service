import pytest
from django.urls import reverse
from rest_framework.test import APIClient

from interview.inventory.models import Inventory, InventoryLanguage, InventoryTag, InventoryType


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
def inventory_tag(db):
    return InventoryTag.objects.create(name='Action')


@pytest.fixture
def inventory(db, inventory_type, inventory_language, inventory_tag):
    item = Inventory.objects.create(
        name='The Dark Knight',
        type=inventory_type,
        language=inventory_language,
        metadata={
            'year': 2008,
            'actors': ['Christian Bale'],
            'imdb_rating': '9.0',
            'rotten_tomatoes_rating': 94,
        },
    )
    item.tags.add(inventory_tag)
    return item


@pytest.mark.django_db
def test_inventory_list_returns_200(client, inventory):
    response = client.get('/inventory/')
    assert response.status_code == 200


@pytest.mark.django_db
def test_inventory_list_pagination(client, inventory):
    response = client.get('/inventory/?limit=3&offset=0')
    assert response.status_code == 200
    data = response.json()
    assert 'results' in data
    assert 'count' in data


@pytest.mark.django_db
def test_inventory_detail_returns_200(client, inventory):
    response = client.get(f'/inventory/{inventory.id}/')
    assert response.status_code == 200
    assert response.json()['name'] == 'The Dark Knight'


@pytest.mark.django_db
def test_inventory_after_date_returns_items(client, inventory):
    response = client.get('/inventory/after/2020-01-01/')
    assert response.status_code == 200


@pytest.mark.django_db
def test_inventory_tag_list_returns_200(client, inventory_tag):
    response = client.get('/inventory/tags/')
    assert response.status_code == 200


@pytest.mark.django_db
def test_inventory_type_list_returns_200(client, inventory_type):
    response = client.get('/inventory/types/')
    assert response.status_code == 200


@pytest.mark.django_db
def test_inventory_language_list_returns_200(client, inventory_language):
    response = client.get('/inventory/languages/')
    assert response.status_code == 200
