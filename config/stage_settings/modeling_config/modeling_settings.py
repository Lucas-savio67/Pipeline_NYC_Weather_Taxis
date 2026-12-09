from src.data_modeling.data_modeling import DataModeling
from config.stage_settings.modeling_config.modeling_model import ModelingModel
import pandas as pd
class ModelingOrchestration: 
    def __init__(self, data_modeling:DataModeling) -> None: 
        self.data_modeling = data_modeling 
    def orchestrate_data_modeling(self, implementations:dict[str, ModelingModel]) -> dict[str,pd.DataFrame]: 
        for model in implementations.values(): 
            data_modeling = self.data_modeling(model.implementation).modelate_data(model.data, model.parquet_discovering)
            return data_modeling