from src.data_ingestion.interfaces.ingestion_interface import IngestionInterface
from config.return_contracts.ingestion_contract import IngestionInfo
from botocore.exceptions import ClientError, BotoCoreError, ParamValidationError
from config.interfaces_info.ingestion_info.ingestion_info import S3Ingestion
import pandas as pd
from io import BytesIO
from mypy_boto3_s3 import S3Client
import logging 
logger = logging.getLogger(__name__) 
class DimensionalIngestionErrors(Exception): 
    pass 
class DimensionalIngestion(IngestionInterface): 
    def __init__(self, s3_client:S3Client) -> None: 
        self.client = s3_client 
    def save(self, info:S3Ingestion) -> IngestionInfo:
        if not info.data: 
            logger.error("Erro, nenhum dado foi modelado! ")
            raise DimensionalIngestionErrors("Erro, nenhum dado foi modelado! ")
        logger.info("Iniciando o fluxo de ingestão na camada silver do S3...")
        ingested_data = {}
        errors = {}
        try :
            for tipo, data_info in info.data.items(): 
                logger.info(f'Injetando DataFrames do tipo {tipo}...')
                for nome, df in info.data.items():
                    ingested = False
                    try :
                        logger.info(f"Injentando o DataFrame {nome} no bucket S3! ")
                        buffer = BytesIO()
                        df.to_parquet(buffer)
                        buffer.seek(0)
                        logger.info(f'O DataFrame {nome} foi transformado em parquet com sucesso! ')
                        self.client.put_object(Bucket=info.bucket_name, Body=buffer.getvalue(), Key=f'{info.layer}/parquets/{nome}/{nome}.parquet')
                        logger.info(f'O Parquet {nome} foi enviado a camada silver so S3 com sucesso! ')
                        ingested = True
                    except ParamValidationError as e: 
                        logger.warning(f"Erro, verifique se o objeto {nome} é um parquet em Bytes! ")
                        errors[nome] = {'error': str(e)}
                    ingested_data[nome] = ingested
                logger.info(f'Finalizando a ingestão de DataFrames do tipo {tipo}...')
        except ClientError as e: 
            logger.warning(f"Erro de cliente ao realizar o processo de ingestão: {str(e)}! ")
            raise DimensionalIngestionErrors(f"Erro de cliente ao realizar o processo de ingestão: {str(e)}!  ")
        except BotoCoreError as e: 
            logger.warning(f'Erro botocre ao relizar o processo de ingestão: {str(e)}! ')
            raise DimensionalIngestionErrors(f'Erro botocore ao relizar o processo de ingestão: {str(e)}! ')
        IngestionInfo.ingested_data = ingested_data 
        IngestionInfo.errors = errors 
        logger.info("Finalizando o floxuo de ingestão na camada gold! ")
        return IngestionInfo