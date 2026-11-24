import requests
from config.settings import settings

class BaseClient:
    def __init__(self, base_url: str = settings.API_BASE_URL):
        self.base_url = base_url
        self.session = requests.Session()
        self.session.headers.update(settings.DEFAULT_HEADERS)

    def _request(self, method: str, endpoint: str, **kwargs) -> requests.Response:
        if endpoint.startswith("http://") or endpoint.startswith("https://"):
            url = endpoint
        else:
            url = f"{self.base_url}{endpoint}"
            
        return self.session.request(method, url, **kwargs)

    def get(self, endpoint: str, **kwargs) -> requests.Response:
        return self._request("GET", endpoint, **kwargs)

    def post(self, endpoint: str, **kwargs) -> requests.Response:
        return self._request("POST", endpoint, **kwargs)