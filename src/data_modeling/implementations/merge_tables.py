
from pathlib import Path

import pandas as pd
import logging 
logger = logging.getLogger(__name__)
class MergeModeling: 
    def _load_complementar_data(self , required_data:dict[str, list[Path]]) -> dict[str, pd.DataFrame]: 
        complementar_data = {}
                
        for name, file in required_data.items(): 
            df = pd.read_parquet(file, engine='pyarrow')
            complementar_data[name] = df
        return complementar_data
    def merge_tables(self, data_key:dict[str,Path], main_data:pd.DataFrame, merge_rules:dict[str,dict], nome_dim:str) -> dict | pd.DataFrame: 
        complementar_data = self._load_complementar_data(data_key)
        metodo = merge_rules.get('method', None)
        new_df = metodo(main_data, merge_rules, complementar_data)
        if type(new_df) == dict : 
            logger.warning(f"Erro, não foi possível criar a dimensão {nome_dim}! ")
            return new_df
        return new_df
