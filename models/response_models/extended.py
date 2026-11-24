from typing import List, Optional, Any, Dict
from pydantic import BaseModel

class Extended(BaseModel):
    ProblemCode: str
    SubSystem: str
    ProcessFunction: str
    Impact: str
    Priority: int
    Severity: int
    Detection: int
    Likelihood: int
    RPN: int
    contributionInfo: List[Any]
    libraryFailureModeId: str

