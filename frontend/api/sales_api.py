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


class SalesAPI:
    BASE_URL = f"{BACKEND_URL}/sales"

    @staticmethod
    def get_all(skip: int = 0, limit: int = 100) -> List[Dict]:
        response = session.get(f"{SalesAPI.BASE_URL}/", params={"skip": skip, "limit": limit}, timeout=10)
        response.raise_for_status()
        return response.json()

    @staticmethod
    def get_by_id(sale_id: int) -> Dict:
        response = session.get(f"{SalesAPI.BASE_URL}/{sale_id}", timeout=10)
        response.raise_for_status()
        return response.json()

    @staticmethod
    def create(sale_data: Dict) -> Dict:
        response = session.post(f"{SalesAPI.BASE_URL}/", json=sale_data, timeout=10)
        response.raise_for_status()
        return response.json()

    @staticmethod
    def delete(sale_id: int) -> Dict:
        response = session.delete(f"{SalesAPI.BASE_URL}/{sale_id}", timeout=10)
        response.raise_for_status()
        return response.json()

