from typing import List, Optional, Any, Dict
from pydantic import BaseModel

class Cause(BaseModel):
    causeId: str
    name: str
    description: str
    advice: list[Any]