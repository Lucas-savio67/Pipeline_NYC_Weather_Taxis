from config.return_contracts.modeling_contract import ModelingInfo
from src.data_modeling.interfaces.modeling_interface import ModelingInterface
from utils.modeling_schema_validator import modeling_schema_validation
from src.data_modeling.implementations.merge_tables import MergeModeling
from utils.discover_parquets import discover_parquets
import logging 
from pathlib import Path

logger = logging.getLogger(__name__)
import pandas as pd 

class DfModelingErrors(Exception): 
    pass
class DfModeling(ModelingInterface): 
    def __init__(self, rules:dict[str,dict], validator:modeling_schema_validation, merge_modeling:MergeModeling) -> None: 
        self.rules = rules 
        self.validator = validator
        self.merge = merge_modeling
        
    def modelate_data(self, data:dict[str,pd.DataFrame], parquet_discovering:discover_parquets = None) -> ModelingInfo:
        if not data: 
            logger.error("Erro, nenhum dado foi extraído! ")
            raise DfModelingErrors('Erro, nenhum dado foi extraído! ')
        logger.info("Iniciando o fluxo de modelagem dos dados...")
        modelated_data = {}
        all_errors = {}
        status = {}
        try :
            dims, dim_errors, dim_status = self._create_dimensions(data)
            facts, fact_errors, fact_status = self._create_facts(data)
            merge_dims, merge_dim_errors, merge_dim_status = self._create_merge_dimensions(data, parquet_discovering)
            logger.info("Finalizando o fluxo de modelagem dos dados...")
            modelated_data['dims'] = dims 
            all_errors['dim_errors'] = dim_errors
            status['dim_status'] = dim_status 
            modelated_data['facts'] = facts 
            all_errors['fact_errors'] = fact_errors 
            status['fact_status'] = fact_status
            modelated_data['merge_dims'] = merge_dims
            all_errors['merge_dims_errors'] = merge_dim_errors 
            status['merge_dims_status']  = merge_dim_status
            return ModelingInfo(modelated_data=modelated_data, errors=all_errors, modeling_status=status)
        except DfModelingErrors as e: 
            raise(e)
    def _create_dimensions(self, data:dict[str, pd.DataFrame]) -> tuple[dict[str,pd.DataFrame], dict[str,dict], dict[str, bool]]: 
        dimensões = self.rules.get('dimensions', {})
        errors = {}
        created_dims = {}
        status = {}
        if not dimensões: 
            logger.warning('Regras de criação de tabelas dimensão não foram passadas! ')
            raise DfModelingErrors('Regras de criação de tabeas dimensão não foram passadas! ')
        logger.info(f"Iniciando o fluxo de criação de tabelas dimensão...")
        for base_table, base_info in dimensões.items(): 
            try :
                df = data[base_table] 
                for nome_dim, info_dim in base_info.items(): 
                    
                    status[nome_dim] = False
                    columns = info_dim.get('columns', [])
                    validation_rules = info_dim.get('validation' , {})
                    if not columns: 
                        logger.warning(f"Erro, colunas requeridas para modelagem de {nome_dim} não foram passadas! ")
                        errors[nome_dim] = {'error': 'no_columns'}
                    if not validation_rules: 
                        logger.warning(f'Erro, regras de validação para {nome_dim} não foram passadas! ')
                        errors[nome_dim] = {'error': 'no_validation_rules'}
                    else: 
                        logger.info(f"Criando a tabela dimensão {nome_dim}...")
                        try :
                            validation = self.validator(df[columns].drop_duplicates().dropna().reset_index(drop=True) ,validation_rules, nome_dim)
                            if validation is True:
                                created_dims[nome_dim] = df[columns].drop_duplicates().dropna().reset_index(drop=True)
                                status[nome_dim] = True
                                logger.info(f'A tabela dimensão {nome_dim} foi criada com sucesso! ')
                            else: 
                                logger.warning(f'Erro, a dimensão {nome_dim} não passou na validação! ')
                                errors[nome_dim] = {'error': {'invalid': validation}}
                        except KeyError as e: 
                            logger.warning(f'Erro, verifique se as colunas {columns} pertencem ao DataFrame! ')
                            errors[nome_dim] = {'error': str(e)}
            except KeyError as e: 
                logger.warning(f'Erro, a tabela {base_table} não existe! ')
                errors[base_table] = {"error": str(e)}
        return created_dims, errors, status
    def _create_facts(self, data:dict[str,pd.DataFrame]) ->  tuple[dict[str,pd.DataFrame],dict[str,dict], dict[str,bool]] : 
        facts = self.rules.get('facts', {})
        if not facts: 
            logger.warning('Regras de criação de tabelas fato não existem! ')
            raise DfModelingErrors('Regras de criação de tabelas fato não existem! ')
        errors = {}
        created_facts = {}
        status = {}
        logger.info(f"Iniciando o fluxo de criação de tabelas fato...")
        for base_data, base_info in facts.items(): 
            df = data[base_data]
            for fact_name, fact_info in base_info.items(): 
                status[fact_name] = False
                columns = fact_info.get('columns', [])
                if not columns: 
                    logger.warning(f'Erro, colunas requeridas para modelagem de {fact_name} não foram passadas! ')
                    errors[fact_name] = {'error': 'no_columns'}
                else: 
                    logger.info(f"Criando a tabela fato {fact_name}...") 
                    if columns == 'all':
                        created_facts[fact_name] = df
                        logger.info(f'A tabela fato {fact_name} foi criada com sucesso! ')
                        status[fact_name] = True
        logger.info("Finalizando o fluxo de criação de tabelas fato...")    
        return created_facts, errors, status 
    def _create_merge_dimensions(self, data:dict[str,pd.DataFrame], parquet_discovering) -> pd.DataFrame: 
        merge_dimensions = self.rules.get('merge_dimensions' , {})
        if not merge_dimensions: 
            logger.warning("Regras de criação de dimensões a partir de merge não existem! ")
            raise DfModelingErrors('Regras de criação de dimensões a partir de merge não existem! ')
        created_merge_dims = {}
        errors = {}
        status = {}
        logger.info("Iniciando o fluxo de criação de tabelas dimensão com merge...")
        for base_data, base_info in merge_dimensions.items(): 
            df = data[base_data]
            for nome_dim, info_dim in base_info.items(): 
                status[nome_dim] = False
                logger.info(f"Iniciando o fluxo de criação da dimensão {nome_dim}...")
                columns = info_dim.get('columns' , [])
                required_data = info_dim.get('required_data' , None)
                merge_rules = info_dim.get('merge_rules' , {})
                if not columns or not required_data or not merge_rules: 
                    logger.warning(f'Erro, verifique se os parâmetros de (coluna, regras de merge e dados complementares requeridos) foram passados! ')
                    errors[nome_dim] = {'error': 'no_parameters'}
                try :
                    required_data = parquet_discovering(required_data)
                    dim = self.merge.merge_tables(required_data, df[columns].drop_duplicates().dropna().reset_index(drop=True), merge_rules, nome_dim)
                    if type(dim) == dict: 
                        logger.warning(f"Erro, a dimensão {nome_dim} não foi criada, erro: {dim}! ")
                        errors[nome_dim] = dim
                    else:
                        created_merge_dims[nome_dim] = dim
                        logger.info(f'a dimensão {nome_dim} foi criada com sucesso! ')
                        status[nome_dim] = True 
                except KeyError as e: 
                    logger.warning(f'Erro, a coluna {str(e)} não existe no DataFrame! ')
                    errors[nome_dim] = {'error': str(e)}
        logger.info("Finalizando o fluxo de criação de tabelas dimensão com merge...")
        return created_merge_dims, errors, status
                

