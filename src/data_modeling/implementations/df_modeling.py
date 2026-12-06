from config.return_contracts.modeling_contract import ModelingInfo
from src.data_modeling.interfaces.modeling_interface import ModelingInterface
from utils.modeling_schema_validator import modeling_schema_validation
import logging 
logger = logging.getLogger(__name__)
import pandas as pd 

class DfModelingErrors(Exception): 
    pass
class DfModeling(ModelingInterface): 
    def __init__(self, rules:dict[str,dict], validator:modeling_schema_validation) -> None: 
        self.rules = rules 
        self.validator = validator
        
    def modelate_data(self, data:dict[str,pd.DataFrame]) -> ModelingInfo:
        if not data: 
            logger.error("Erro, nenhum dado foi extraído! ")
            raise DfModelingErrors('Erro, nenhum dado foi extraído! ')
        logger.info("Iniciando o fluxo de modelagem dos dados...")
        modelated_data = {}
        all_errors = {}
        dims, dim_errors = self._create_dimensions(data)
        modelated_data['dims'] = dims 
        all_errors['dim_errors'] = dim_errors
        return ModelingInfo(modelated_data=modelated_data, errors=all_errors)
    def _create_dimensions(self, data:dict[str, pd.DataFrame]) -> tuple[dict[str,pd.DataFrame], dict[str,dict]]: 
        dimensões = self.rules.get('dimensions', {})
        errors = {}
        created_dims = {}
        if not dimensões: 
            logger.warning(f'Regras de criação de tabeas dimensão não foram passadas! ')
            return None
        logger.info(f"Iniciando o fluxo de criação de tabelas dimensão...")
        for base_table, base_info in dimensões.items(): 
            df = data[base_table] 
            for nome_dim, info_dim in base_info.items(): 
                columns = info_dim.get('columns', [])
                validation_rules = info_dim.get('validation' , {})
                if not columns: 
                    logger.warning(f"Erro, colunas requeridas para modelagem de {nome_dim} não foram passadas! ")
                    errors[nome_dim] = {'error': 'no_columns'}
                else: 
                    logger.info(f"Criando a tabela dimensão {nome_dim}...")
                    try :
                        validation = self.validator(df[columns].drop_duplicates().dropna().reset_index(drop=True) ,validation_rules, nome_dim)
                        if validation is True:
                            created_dims[nome_dim] = df[columns].drop_duplicates().dropna().reset_index(drop=True)
                        else: 
                            logger.warning(f'Erro, a dimensão {nome_dim} não passou na validação! ')
                            errors[nome_dim] = {'error': {'invalid': validation}}
                    except KeyError as e: 
                        logger.warning(f'Erro, verifique se as colunas {columns} pertencem ao DataFrame! ')
                        errors[nome_dim] = {'error': str(e)}
        return created_dims, errors
    def _create_facts(self, df:pd.DataFrame, rules:dict[str, dict], nome:str) ->  dict[str,dict]: 
        facts = rules.get('facts', {})
        if not facts: 
            logger.warning(f'A tabela {nome} não tem regras de criação de tabelas fato! ')
            return None 
        errors = {}
        created_facts = {}
        logger.info(f"Iniciando o fluxo de criação de tabelas fato referentes a {nome}...")
        for fact_name, info_fact in facts.items(): 
            columns = info_fact.get('columns', {}) 
            if not columns: 
                logger.warning(f'Erro, colunas essenciais referentes a {fact_name} não foram passadas! ')
                errors[fact_name] = {'error': 'no_columns'}
            else: 
                
                if columns == 'all': 
                        logger.info(f'A tabela fato {fact_name} foi criada com sucesso! ')
                        created_facts[fact_name] = df 
        logger.info(f"Finalizando o fluxo de criação de tabelas fato referentes a {nome}...")
        return created_facts, errors 

