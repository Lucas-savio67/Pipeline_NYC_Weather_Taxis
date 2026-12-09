from dataclasses import dataclass 
from src.data_modeling.interfaces.modeling_interface import ModelingInterface
import pandas as pd
from utils.discover_parquets import discover_parquets
@dataclass(frozen=True)
class ModelingModel: 
    implementation:ModelingInterface 
    data: dict[str, pd.DataFrame]
    parquet_discovering:discover_parquets