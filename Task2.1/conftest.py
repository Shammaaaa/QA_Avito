import pytest
import requests
import random

@pytest.fixture(scope="session")
def BASE_URL():
    return "https://qa-internship.avito.com"

@pytest.fixture
def create_item(BASE_URL):
    def _create_item():
        seller_id = random.randint(100000, 999999)  # случайный sellerId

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

        response = requests.post(f"{BASE_URL}/api/1/item", json=payload)
        assert response.status_code == 200, f"Ошибка создания: {response.status_code} {response.text}"

        # извлекаем ID объявления из строки 'Сохранили объявление - <id>'
        ad_id = response.json()['status'].split(' - ')[1]

        return {
            "response": response,
            "ad_id": ad_id,
            "payload": payload
        }

    return _create_item
