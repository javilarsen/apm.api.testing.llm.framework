import requests
from config.settings import settings

class ApiService:
    def __init__(self):
        self.settings = settings

    def submint_template(self, payload: dict) -> dict:
        response = request.post(
            self.settings.SUBMIT_URL,
            json = payload,
            headers = self.settings.DEFAULT_HEADERS,
            timeout = self.settings.REQUEST_TIMEOUT_SECONDS
        )
        response.raise_for_status()
        return response.json()