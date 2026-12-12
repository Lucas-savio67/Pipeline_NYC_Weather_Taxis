from abc import ABC, abstractmethod 
from config.return_contracts.modeling_contract import ModelingInfo
import pandas as pd
from utils.discover_parquets import discover_parquets
class ModelingInterface(ABC): 
    @abstractmethod 
    def modelate_data(self, data:dict[str,pd.DataFrame], complementar_data:discover_parquets = None) -> ModelingInfo: 
        pass
