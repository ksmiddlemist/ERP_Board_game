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


class ProductsAPI:
    BASE_URL = f"{BACKEND_URL}/products"

    @staticmethod
    def get_all(skip: int = 0, limit: int = 100) -> List[Dict]:
        response = session.get(f"{ProductsAPI.BASE_URL}/", params={"skip": skip, "limit": limit}, timeout=10)
        response.raise_for_status()
        return response.json()

    @staticmethod
    def get_by_category(category_id: int) -> List[Dict]:
        response = session.get(f"{ProductsAPI.BASE_URL}/category/{category_id}", timeout=10)
        response.raise_for_status()
        return response.json()

    @staticmethod
    def search(query: str) -> List[Dict]:
        response = session.get(f"{ProductsAPI.BASE_URL}/search", params={"q": query}, timeout=10)
        response.raise_for_status()
        return response.json()

    @staticmethod
    def get_by_id(product_id: int) -> Dict:
        response = session.get(f"{ProductsAPI.BASE_URL}/{product_id}", timeout=10)
        response.raise_for_status()
        return response.json()

    @staticmethod
    def create(product_data: Dict) -> Dict:
        response = session.post(f"{ProductsAPI.BASE_URL}/", json=product_data, timeout=10)
        response.raise_for_status()
        return response.json()

    @staticmethod
    def update(product_id: int, product_data: Dict) -> Dict:
        response = session.put(f"{ProductsAPI.BASE_URL}/{product_id}", json=product_data, timeout=10)
        response.raise_for_status()
        return response.json()

    @staticmethod
    def get_quantity(product_id: int) -> Dict:
        response = session.get(f"{ProductsAPI.BASE_URL}/{product_id}/quantity", timeout=10)
        response.raise_for_status()
        return response.json()

    @staticmethod
    def delete(product_id: int) -> Dict:
        response = session.delete(f"{ProductsAPI.BASE_URL}/{product_id}", timeout=10)
        response.raise_for_status()
        return response.json()

