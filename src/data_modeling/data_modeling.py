from src.data_modeling.interfaces.modeling_interface import ModelingInterface
from src.data_modeling.implementations.df_modeling import DfModelingErrors
import pandas as pd
import logging 
logger = logging.getLogger(__name__)
from utils.discover_parquets import discover_parquets
class DataModeling: 
    def __init__(self, interface:ModelingInterface) -> None: 
        self.interface = interface 
    def modelate_data(self, data:dict[str,pd.DataFrame], parquet_discovering:discover_parquets) -> dict[str, dict[str,pd.DataFrame]]: 
        try :
            data_modeling = self.interface.modelate_data(data, parquet_discovering)
            logger.info(f"Informações de modelagem: \nErros: {data_modeling.errors} \nStatus: {data_modeling.modeling_status}")
            return data_modeling.modelated_data
        except DfModelingErrors as e: 
            logger.error(f"Erro crítico {str(e)}! ")
            raise(e)