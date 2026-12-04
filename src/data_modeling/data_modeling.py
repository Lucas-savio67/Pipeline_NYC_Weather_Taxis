from src.data_modeling.interfaces.modeling_interface import ModelingInterface
from utils.modeling_schema_validator import modeling_schema_validation
import pandas as pd
class DataModeling: 
    def __init__(self, interface:ModelingInterface) -> None: 
        self.interface = interface 
    def modelate_data(self, data:dict[str,pd.DataFrame], ) -> dict[str, dict[str,pd.DataFrame]]: 
        data = self.interface.modelate_data(data)
        return data.modelated_data