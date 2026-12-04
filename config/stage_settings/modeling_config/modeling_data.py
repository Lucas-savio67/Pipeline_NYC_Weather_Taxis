from config.stage_settings.modeling_config.modeling_model import ModelingModel
from utils.modeling_schema_validator import modeling_schema_validation
from src.data_modeling.implementations.df_modeling import DfModeling
import pandas as pd
def return_modeling_data(rules:dict[str,dict] , validator:modeling_schema_validation, data:dict[str, pd.DataFrame]) -> dict[str, ModelingModel]: 
    data = data['silver_parquets']
    implementation = { 
        'data_modeling': ModelingModel(DfModeling(rules, validator), data)
    }
    return implementation