from src.data_transforming.interfaces.transformation_interface import TransformingInterface 
from src.data_transforming.implementations.jsons.nasa_power_transformation import NasaPowerErrors
from src.data_transforming.implementations.parquets.taxis_trips_nyc_transformer import TaxisTripsErrors

from typing import Any 
import logging 
import pandas as pd
logger = logging.getLogger(__name__)
class DataTransforming: 
    def __init__(self, interface:TransformingInterface[Any]) -> None: 
        self.interface = interface 
    def transform_general_data(self, data:Any, nome:str) -> Any:
        try :
            transforming = self.interface.transform(data)
            logger.info(f'Informações de Transformação: \nErros: {transforming.errors} \nDados transformados: {transforming.transformed_data} \nInfo dos dados: {transforming.info}')
            return transforming.real_transformed_data
        except (NasaPowerErrors, TaxisTripsErrors) as e: 
            logger.error(f"Erro crítico {e} impossibilitou {nome} de realizar transformações!  ")


