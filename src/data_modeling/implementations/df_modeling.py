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
        for nome, df in data.items(): 
            regras_tabela = self.rules.get(nome, {})
            if not regras_tabela: 
                logger.warning(f"Não há nenhuma regra de modelagem associada a {nome}! ")
            else:
                dims, dim_errors = self._create_dimensions(df, regras_tabela, nome)
                facts, fact_errors = self._create_facts(df, regras_tabela, nome)
                if not dims and not facts: 
                    continue
                else:
                    all_errors.update(dim_errors)
                    modelated_data.update(dims)
                    all_errors.update(fact_errors)
                    modelated_data.update(facts)
        return ModelingInfo(modelated_data=modelated_data , errors=all_errors)
    def _create_dimensions(self, df:pd.DataFrame, rules:dict[str, dict], nome:str) -> dict[str,dict]: 
        dimensões = rules.get('dimensions', {})
        errors = {}
        if not dimensões: 
            logger.warning(f'A tabela {nome} não possui regras de criação de tabelas dimensão! ')
            return None
        logger.info(f"Iniciando o fluxo de criação de tabelas dimensão referentes a {nome}...")
        for nome_dim, info_dim in dimensões.items(): 
            columns = info_dim.get('columns', {})
            validation = info_dim.get('validation', {})
            created_dims = {}
            if not columns: 
                logger.warning(f'Colunas essenciais referentes a {nome_dim} não foram passadas! ')
                errors[nome_dim] = {'error': 'no_essential_columns'}
            else:
                try:
                    validator = self.validator(df[columns].drop_duplicates().dropna().reset_index(drop=True), validation, nome_dim )
                    if validator is True: 
                        created_dims[nome_dim] = df[columns].drop_duplicates().dropna().reset_index(drop=True)
                        logger.info(f'A dimensão {nome_dim} foi criada com sucesso! ')
                    else: 
                        logger.warning(f'A tabela {nome_dim} não passou na validação, info: {validator}')
                        errors[nome_dim] = {'error': {'invalid': validator}}
                except KeyError as e: 
                    logger.warning(f'A coluna {str(e)} não existe em {nome}! ')
                    errors[nome_dim] = {'error': str(e)}
        logger.info(f"Finalizando o fluxo de criação de tabelas dimensão referentes a {nome}...")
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

