import pandas as pd
import logging 
logger = logging.getLogger(__name__)
class TaxisZonesMerge: 
    @staticmethod 
    def _criar_dim_taxis_zones(main_data: pd.DataFrame, merge_rules:dict[str,dict], merge_data:dict[str,pd.DataFrame]) -> pd.DataFrame: 
        errors = {}
        how = merge_rules.get('how' , None)
        left_on = merge_rules.get('left_on' , None)
        right_on = merge_rules.get('right_on', None)
        merge_data = merge_data['Taxis_zones']
        merge_data = merge_data.drop(columns=['Shape Geometry', 'Shape Length', 'Shape Area'])
        if not how or not left_on or not right_on:
            logger.error(f'Erro, verifique se os parâmetros (how, left_on, right_on) foram todos passados! ')
            errors['error'] ='not_all_parameters'
            return errors
        try :
            new_df = main_data.merge(merge_data , how=how, left_on=left_on, right_on=right_on)
        except KeyError as e:
            logger.error(f'Erro, a coluna {str(e)} não existe! ')
            errors['error'] = str(e)
            return errors
        return new_df