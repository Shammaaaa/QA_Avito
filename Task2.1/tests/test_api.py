import pytest
import requests
import random


def test_create_item(BASE_URL, create_item):
    item = create_item()
    payload = item["payload"]
    ad_id = item["ad_id"]

    assert ad_id is not None
    assert payload["name"] == "Sh"
    assert payload["price"] == 777777
    assert "sellerID" in payload
    stats = payload["statistics"]
    assert stats["likes"] == 1
    assert stats["viewCount"] == 1
    assert stats["contacts"] == 1


def test_get_item_by_id(BASE_URL, create_item):
    item = create_item()
    ad_id = item["ad_id"]
    payload = item["payload"]

    resp = requests.get(f"{BASE_URL}/api/1/item/{ad_id}")
    assert resp.status_code == 200
    data = resp.json()

    # если ответ приходит как список
    if isinstance(data, list):
        data = data[0]

    assert data["id"] == ad_id
    assert data["name"] == payload["name"]
    assert data["price"] == payload["price"]

    assert data.get("sellerID", data.get("sellerId")) == payload["sellerID"]



def test_get_items_by_seller(BASE_URL):
    seller_id = random.randint(100000, 999999)

    # создаём 2 объявления для одного sellerID
    def create_item_with_fixed_seller():
        payload = {
            "sellerID": seller_id,
            "name": "Sh",
            "price": 777777,
            "statistics": {
                "likes": 1,
                "viewCount": 1,
                "contacts": 1
            }
        }
        resp = requests.post(f"{BASE_URL}/api/1/item", json=payload)
        assert resp.status_code == 200
        ad_id = resp.json()['status'].split(' - ')[1]
        return {"ad_id": ad_id, "payload": payload}

    create_item_with_fixed_seller()
    create_item_with_fixed_seller()

    resp = requests.get(f"{BASE_URL}/api/1/{seller_id}/item")
    assert resp.status_code == 200
    items = resp.json()
    assert len(items) >= 2


    for i in items:
        assert i.get("sellerID", i.get("sellerId")) == seller_id


def test_get_statistics_v1(BASE_URL, create_item):
    item = create_item()
    ad_id = item["ad_id"]

    resp = requests.get(f"{BASE_URL}/api/1/statistic/{ad_id}")
    assert resp.status_code == 200

    stats = resp.json()
    assert isinstance(stats, list)
    for stat in stats:
        assert "likes" in stat
        assert "viewCount" in stat
        assert "contacts" in stat


def test_get_statistics_v2(BASE_URL, create_item):
    item = create_item()
    ad_id = item["ad_id"]

    resp = requests.get(f"{BASE_URL}/api/2/statistic/{ad_id}")
    assert resp.status_code == 200

    stats = resp.json()
    assert isinstance(stats, list)
    for stat in stats:
        assert "likes" in stat
        assert "viewCount" in stat
        assert "contacts" in stat


def test_delete_item(BASE_URL, create_item):
    item = create_item()
    ad_id = item["ad_id"]

    resp = requests.delete(f"{BASE_URL}/api/2/item/{ad_id}")
    assert resp.status_code == 200

    # Проверка, что объявление удалено
    resp_get = requests.get(f"{BASE_URL}/api/1/item/{ad_id}")
    assert resp_get.status_code == 404