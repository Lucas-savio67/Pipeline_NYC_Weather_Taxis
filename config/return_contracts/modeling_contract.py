from dataclasses import dataclass, field 
import pandas as pd
from typing import Any
@dataclass(frozen=True)
class ModelingInfo: 
    modelated_data:dict[str,pd.DataFrame] = field(default_factory=dict)
    modeling_status:dict[str, Any] = field(default_factory=dict)
    errors:dict[str, dict] = field(default_factory=dict)
    info:dict[str, Any] = field(default_factory=dict)