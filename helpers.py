import uuid
import requests

BASE_URL = "https://stellarburgers.education-services.ru/api"


def generate_user():
    return {
        "email": f"qa-{uuid.uuid4().hex[:10]}@yandex.ru",
        "password": f"P@ssw0rd-{uuid.uuid4().hex[:8]}",
        "name": f"User{uuid.uuid4().hex[:5]}",
    }


def register_user(payload):
    return requests.post(f"{BASE_URL}/auth/register", json=payload)


def login_user(payload):
    return requests.post(f"{BASE_URL}/auth/login", json=payload)


def delete_user(token):
    return requests.delete(f"{BASE_URL}/auth/user", headers={"Authorization": token})


def get_ingredients():
    return requests.get(f"{BASE_URL}/ingredients")


def create_order(payload, token=None):
    headers = {}
    if token:
        if not token.startswith("Bearer "):
            token = f"Bearer {token}"
        headers["Authorization"] = token
    ingredients = payload["ingredients"] if isinstance(payload, dict) else payload
    return requests.post(f"{BASE_URL}/orders",
                         json={"ingredients": ingredients},
                         headers=headers, timeout=10)
