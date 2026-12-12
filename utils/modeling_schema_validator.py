import pandas as pd
import logging 
logger = logging.getLogger(__name__)

def modeling_schema_validation(df:pd.DataFrame, rules:dict[str,dict], nome:str) : 
    required_columns = rules.get('required_columns' , None)
    #important_columns = rules.get('important_columns', None)
    if not required_columns: 
        logger.warning(f"Verifique se a tabela {nome} possui colunas importantes ou colunas requeridas estabelecidas! ")
        return False 
    difference = {}

    for column_name, values in required_columns.items(): 
        if column_name in df.columns: 
            if values == 'all': 
                return True
            if set(values) == set(df[column_name]): 
                logger.info(f'A tabela {nome} passou na validação! ')
                return True 
            else: 
                difference['column_difference'] = {'expected': set(values), 'received': set(df[column_name])}
                logger.warning(f'A coluna {column_name} possui valores diferentes do esperado, diferença: {difference['column_difference']}')
        else: 
            logger.warning(f'A coluna {column_name} não existe em {nome}! ')
            difference['missing_column'] = {'expected': column_name, 'received': df.columns}
    return difference