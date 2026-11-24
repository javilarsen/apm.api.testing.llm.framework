from typing import List, Optional, Any, Dict
from pydantic import BaseModel

class Kpi(BaseModel):
    name: str
    description: str
    expression: str
    uom: str
    convertUoM: bool