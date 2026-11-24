from typing import List, Optional, Any, Dict
from pydantic import BaseModel

class OfflineCondition(BaseModel):
    name: str
    description: Optional[Any] = None
    expression: Optional[str]
    extendHours: Optional[Any] = None
