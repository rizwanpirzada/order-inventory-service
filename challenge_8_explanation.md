# Challenge 8 — Adding an Inventory Item via the API

Hey! Here's a walkthrough of how to add an item to Inventory through the API. By the end you should have functional code.

---

## What the endpoint expects

The `POST /inventory/` endpoint accepts JSON with these fields:

```json
{
  "name": "The Dark Knight",
  "type": 1,
  "language": 1,
  "tags": [1, 2],
  "metadata": {
    "year": 2008,
    "actors": ["Christian Bale", "Heath Ledger"],
    "imdb_rating": "9.0",
    "rotten_tomatoes_rating": 94,
    "film_locations": ["Chicago", "Hong Kong"]
  }
}
```

- `type` and `language` are foreign key IDs — create an `InventoryType` and `InventoryLanguage` first if they don't exist yet.
- `tags` is a list of `InventoryTag` IDs.
- `metadata` must match the `InventoryMetaData` pydantic schema (see `interview/inventory/schemas.py`).

---

## Step 1 — Add `film_locations` to the schema

Open `interview/inventory/schemas.py`. The current schema is missing `film_locations`. Add it:

```python
from decimal import Decimal
from typing import List

from pydantic import BaseModel


class InventoryMetaData(BaseModel):
    year: int
    actors: List[str]
    imdb_rating: Decimal
    rotten_tomatoes_rating: int
    film_locations: List[str]
```

The view validates `metadata` through this schema before saving, so the field must be declared here or the request will be rejected with a validation error.

---

## Step 2 — Make sure the serializer handles nested writes

Open `interview/inventory/serializers.py`. The current `InventorySerializer` uses nested read-only serializers for `type`, `language`, and `tags`. For a POST you need to accept IDs instead.

Add a `create` method (or switch the nested fields to `PrimaryKeyRelatedField`):

```python
from rest_framework import serializers
from interview.inventory.models import Inventory, InventoryLanguage, InventoryTag, InventoryType


class InventoryTagSerializer(serializers.ModelSerializer):
    class Meta:
        model = InventoryTag
        fields = ['id', 'name', 'is_active']


class InventoryLanguageSerializer(serializers.ModelSerializer):
    class Meta:
        model = InventoryLanguage
        fields = ['id', 'name']


class InventoryTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = InventoryType
        fields = ['id', 'name']


class InventorySerializer(serializers.ModelSerializer):
    type = serializers.PrimaryKeyRelatedField(queryset=InventoryType.objects.all())
    language = serializers.PrimaryKeyRelatedField(queryset=InventoryLanguage.objects.all())
    tags = serializers.PrimaryKeyRelatedField(many=True, queryset=InventoryTag.objects.all())
    metadata = serializers.JSONField()

    class Meta:
        model = Inventory
        fields = ['id', 'name', 'type', 'language', 'tags', 'metadata']
```

---

## Step 3 — Make the POST request

With a running server, use curl or any HTTP client:

```bash
curl -X POST http://127.0.0.1:8000/inventory/ \
  -H "Content-Type: application/json" \
  -d '{
    "name": "The Dark Knight",
    "type": 1,
    "language": 1,
    "tags": [1],
    "metadata": {
      "year": 2008,
      "actors": ["Christian Bale", "Heath Ledger"],
      "imdb_rating": "9.0",
      "rotten_tomatoes_rating": 94,
      "film_locations": ["Chicago", "Hong Kong"]
    }
  }'
```

A successful response returns HTTP `201 Created` with the saved object.

---

## Common mistakes

| Problem | Fix |
|---------|-----|
| `type`/`language`/`tags` return "Invalid pk" | The IDs don't exist — create the related objects first |
| `film_locations` causes a pydantic validation error | You haven't added it to `InventoryMetaData` yet (Step 1) |
| `metadata` field rejected | Make sure you're sending it as a nested JSON object, not a string |
