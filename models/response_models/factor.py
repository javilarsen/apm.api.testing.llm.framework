from typing import List, Optional, Any, Dict
from pydantic import BaseModel

class Factor(BaseModel):
    sensorName: str
    contribution: str
    condition: str
    order: int
    sensorRowId: int
    referencedSensorRoles: List[Any]
