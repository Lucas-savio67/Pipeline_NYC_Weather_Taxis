from src.data_transforming.interfaces.transformation_interface import TransformingInterface 
from config.return_contracts.transforming_contract import TransformingInfo
from typing import Any
import logging 
logger = logging.getLogger(__name__)
import pandas as pd
class NasaPowerErrors(Exception): 
    pass
class NasaPowerTransformation(TransformingInterface[dict]): 
    def __init__(self, nasa_power_rules:dict[str,Any]) -> None: 
        self.rules = nasa_power_rules 
    def transform(self, data:dict) -> TransformingInfo:
        critical_error = {}
        
        if not data or data is None: 
            logger.error('Erro, não há nenhuma dado referente a NasaPower! ')
            raise NasaPowerErrors("Erro, não há nenhuma dado referente a NasaPower! ")
        if not self.rules: 
            
            logger.error('Erro, nenhuma regra para NasaPower foi definida! ')
            raise NasaPowerErrors('Erro, nenhuma regra para NasaPower foi definida! ')
        np_info = TransformingInfo()
        transformed = False 
        try :
            logger.info("Iniciando o fluxo de transformação do JSON NasaPower! ")
            
            df = self.structure_json(data)
            df, df_errors= self.create_datetime_column(df)
            df, datetime_df_errors = self.create_datetime_pk(df)
            if not df_errors and not datetime_df_errors: 
                transformed = True 
            np_info.errors['NasaPower'] = {'datetime_column_errors': df_errors, 'datetime_pk_errors': datetime_df_errors}
            np_info.real_transformed_data['NasaPower'] = df 
            np_info.transformed_data['NasaPower'] = {'specific': transformed}
            np_info.info['NasaPower'] = {'info': {'tamanho_df': len(df) , 'tipos_colunas': df.dtypes.astype(str).to_list()}}
            logger.info("Fluxo de transformação do JSON NasaPower finalizado! ")
            return np_info
        except NasaPowerErrors as e: 
            logger.error(f'Erro, crítico {str(e)} impossibilitou NasaPower de realizar transformações! ')
            raise NasaPowerErrors(critical_error)
    def structure_json(self, data:dict) -> pd.DataFrame : 
        logger.info('Estruturando o JSON NasaPower...')
        
        try :
            important_columns = self.rules.get('important_columns', [])
            if not important_columns: 
                raise NasaPowerErrors("Erro, parece que as colunas importantes para estruturação não foram passadas! ")
            df = pd.DataFrame(data[important_columns[0]][important_columns[1]])
            df.index.name = important_columns[2]
            df = df.reset_index()
            return df 
        except (KeyError,IndexError, ValueError, TypeError) as e: 
            logger.warning(f"Erro: {str(e)}! impossibilitou a estrutuação de NasaPower! ")
            raise NasaPowerErrors(f'O erro {str(e)} impossibilitou a estrutuação de NasaPower! ')
    def create_datetime_column(self, df:pd.DataFrame) -> tuple[pd.DataFrame, dict[str,dict]]: 
        errors = {} 
        coluna_datas = self.rules.get('datetime_columns', {})
        logger.info("Tratando colunas de data de NasaPower! ")
        if not coluna_datas: 
            logger.warning("Erro, as colunas de data não foram passadas, verifique as regras de NasaPower! ")
            raise NasaPowerErrors('Erro, as colunas de data não foram passadas, verifique as regras de NasaPower! ')
        for nome, format in coluna_datas.items(): 
            try :
                df[nome] = pd.to_datetime(df[nome], format=format['format'])
                logger.info(f"A coluna {nome} foi transformada em datetime com seu respectivo formato! ")
            except KeyError as e : 
                logger.warning(f"Parece que a coluna {nome} não está no DF! ")
                errors[nome] = {'error': str(e)}
            except ValueError as e: 
                logger.warning(f"Erro, a coluna {nome} não é compatível com o formato fornecido! ")
                errors[nome] = {'error': str(e)}
        logger.info("Fluxo de tratamento de colunas datetime terminando! ")
        return df, errors
    def create_datetime_pk(self , df:pd.DataFrame) -> tuple[pd.DataFrame, dict[str,dict]]:
        errors = {}
        new_column = self.rules.get('new_column' , {})
        if not new_column: 
            logger.error('Erro, verifique se a regra de criação de novas colunas foi estabelecida! ')
            raise NasaPowerErrors("Erro, verifique se a regra de criação de novas colunas foi estabelecida! ")
        logger.info("Iniciando o fluxo de criação da PK de NasaPower...")
        for nome, info in new_column.items():
            required_column = info.get('required_column', {})
            if not required_column: 
                logger.warning("Erro, verifique se a coluna requerida está no DataFrame! ")
                errors[nome] = {'error': 'no_required_column'}
            else:
                try :
                    df[nome] = df[required_column].dt.strftime('%Y%m%d%H')
                except KeyError as e: 
                    logger.warning(f"Erro, a coluna {required_column} não está no DataFrame!  ")
                    errors[nome] = {'error': str(e)}
                except AttributeError as e: 
                    logger.warning(f"Erro, a coluna {required_column} não é do tipo data! ")
                    errors[nome] = {'error': str(e)}
        logger.info("Finalizando o fluxo de criação da PK de NasaPower...")
        return df,errors



        