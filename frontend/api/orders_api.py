import requests
from config import BACKEND_URL
from typing import List, Dict

# Create a session for better connection handling
session = requests.Session()
session.headers.update({
    'Connection': 'close',
    'User-Agent': 'PySide6-ERP-Client'
})

# Bypass proxy for localhost
session.trust_env = False
session.proxies = {
    'http': None,
    'https': None,
}


class OrdersAPI:
    BASE_URL = f"{BACKEND_URL}/orders"

    @staticmethod
    def get_all(skip: int = 0, limit: int = 100) -> List[Dict]:
        response = session.get(f"{OrdersAPI.BASE_URL}/", params={"skip": skip, "limit": limit}, timeout=10)
        response.raise_for_status()
        return response.json()

    @staticmethod
    def get_by_id(order_id: int) -> Dict:
        response = session.get(f"{OrdersAPI.BASE_URL}/{order_id}", timeout=10)
        response.raise_for_status()
        return response.json()

    @staticmethod
    def create(order_data: Dict) -> Dict:
        response = session.post(f"{OrdersAPI.BASE_URL}/", json=order_data, timeout=10)
        response.raise_for_status()
        return response.json()

    @staticmethod
    def update(order_id: int, order_data: Dict) -> Dict:
        response = session.put(f"{OrdersAPI.BASE_URL}/{order_id}", json=order_data, timeout=10)
        response.raise_for_status()
        return response.json()

    @staticmethod
    def delete(order_id: int) -> Dict:
        response = session.delete(f"{OrdersAPI.BASE_URL}/{order_id}", timeout=10)
        response.raise_for_status()
        return response.json()

