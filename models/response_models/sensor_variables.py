from typing import List, Optional, Any, Dict
from pydantic import BaseModel

class SensorVariable(BaseModel):
    name: str
    description: str
    uom : str
    convertUoM: Optional[str] = None
    expression: Optional[str] = None
    floor: Optional[float] = None
    lolo: Optional[float] = None
    lo: Optional[float] = None
    hi: Optional[float] = None
    hihi: Optional[float] = None
    ceiling: Optional[float] = None   
    