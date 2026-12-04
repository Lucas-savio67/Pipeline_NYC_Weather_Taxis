from abc import ABC, abstractmethod 
from config.return_contracts.modeling_contract import ModelingInfo
import pandas as pd
class ModelingInterface(ABC): 
    @abstractmethod 
    def modelate_data(self, data:dict[str,pd.DataFrame]) -> ModelingInfo: 
        pass