from typing import List, Optional, Any, Dict
from pydantic import BaseModel

class DisplayGraphs(BaseModel):
    name: str
    description: str
    expression: str
    xLabel: str
    xUoM: str
    yLabel: str
    yUoM: str
    fixedRowCount: bool