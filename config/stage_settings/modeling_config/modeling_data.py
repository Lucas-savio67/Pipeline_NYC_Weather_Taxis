from config.stage_settings.modeling_config.modeling_model import ModelingModel
from utils.modeling_schema_validator import modeling_schema_validation
from src.data_modeling.implementations.df_modeling import DfModeling
from utils.name_cleaner import name_cleaner
import pandas as pd
def return_modeling_data(rules:dict[str,dict] , validator:modeling_schema_validation, data:dict[str, pd.DataFrame], name_cleaner:name_cleaner) -> dict[str, ModelingModel]: 
    data = data['silver_parquets']
    new_names = name_cleaner(list(data.keys()))
    data = dict(zip(new_names , data.values()))
    implementation = { 
        'data_modeling': ModelingModel(DfModeling(rules, validator), data)
    }
    return implementation