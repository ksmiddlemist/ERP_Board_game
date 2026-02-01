import requests
from config import BACKEND_URL
from typing import List, Dict

# Create a session for better connection handling
session = requests.Session()
session.headers.update({
    'Connection': 'close',
    'User-Agent': 'PySide6-ERP-Client'
})

# Bypass proxy for localhost to avoid 502 errors
session.trust_env = False
session.proxies = {
    'http': None,
    'https': None,
}


class CategoriesAPI:
    BASE_URL = f"{BACKEND_URL}/categories"

    @staticmethod
    def get_all(skip: int = 0, limit: int = 100) -> List[Dict]:
        url = f"{CategoriesAPI.BASE_URL}/"
        print(f"Fetching categories from: {url}")
        try:
            response = session.get(url, params={"skip": skip, "limit": limit}, timeout=10)
            print(f"Response status: {response.status_code}")
            if response.status_code == 200:
                print(f"Response content: {response.text[:200]}")
            response.raise_for_status()
            return response.json()
        except requests.exceptions.ConnectionError as e:
            print(f"Connection error: {e}")
            raise
        except Exception as e:
            print(f"Request error: {e}")
            raise

    @staticmethod
    def search(query: str) -> List[Dict]:
        url = f"{CategoriesAPI.BASE_URL}/search"
        print(f"Searching categories from: {url} with query: {query}")
        try:
            response = session.get(url, params={"q": query}, timeout=10)
            print(f"Response status: {response.status_code}")
            if response.status_code == 200:
                print(f"Response content: {response.text[:200]}")
            response.raise_for_status()
            return response.json()
        except requests.exceptions.ConnectionError as e:
            print(f"Connection error: {e}")
            raise
        except Exception as e:
            print(f"Request error: {e}")
            raise

    @staticmethod
    def get_by_id(category_id: int) -> Dict:
        response = session.get(f"{CategoriesAPI.BASE_URL}/{category_id}", timeout=10)
        response.raise_for_status()
        return response.json()

    @staticmethod
    def create(category_data: Dict) -> Dict:
        response = session.post(f"{CategoriesAPI.BASE_URL}/", json=category_data, timeout=10)
        response.raise_for_status()
        return response.json()

    @staticmethod
    def update(category_id: int, category_data: Dict) -> Dict:
        response = session.put(f"{CategoriesAPI.BASE_URL}/{category_id}", json=category_data, timeout=10)
        response.raise_for_status()
        return response.json()

    @staticmethod
    def delete(category_id: int) -> Dict:
        response = session.delete(f"{CategoriesAPI.BASE_URL}/{category_id}", timeout=10)
        response.raise_for_status()
        return response.json()

