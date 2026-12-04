from dataclasses import dataclass 
from src.data_modeling.interfaces.modeling_interface import ModelingInterface
import pandas as pd
@dataclass(frozen=True)
class ModelingModel: 
    implementation:ModelingInterface 
    data: dict[str, pd.DataFrame]