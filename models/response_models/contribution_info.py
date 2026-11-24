from typing import List, Optional, Any, Dict
from pydantic import BaseModel

class ContributionInfo(BaseModel):
    threshold: int
    MADInterval: int
    factors: List[Any]