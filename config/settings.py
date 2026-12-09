import os
from pydantic import BaseModel


class Settings(BaseModel):
    API_BASE_URL: str = os.getenv("API_BASE_URL", "http://10.201.14.90:8000")
    REQUEST_TIMEOUT_SECONDS: int = 6000
    POLL_INTERVAL_SECONDS: int = 2

    AVA_BACKEND_URL: str = os.getenv("AVA_BACKEND_URL", "http://localhost:5160")
    MCP_OUTPUT_ROOT: str = os.getenv(
        "MCP_OUTPUT_ROOT",
        r"C:\Users\E2827625\Innovation_project\APM.DataScience.InnovationProjects\Sabbir\AVA\mcp-servers\asset-template-output\output",
    )

    MCP_LOGS_ROOT: str = r"C:\Users\E2827625\git\APM.DataScience.InnovationProjects\Sabbir\AVA\mcp-servers\asset-template-mcp\logs"
    
    @property
    def HEALTH_URL(self) -> str:
        return f"{self.API_BASE_URL}/api/v1/health"

    @property
    def SUBMIT_URL(self) -> str:
        return f"{self.API_BASE_URL}/api/v1/templates"

    @property
    def DEFAULT_HEADERS(self) -> dict:
        return {
            "Accept": "application/json",
            "Content-Type": "application/json",
        }


settings = Settings()