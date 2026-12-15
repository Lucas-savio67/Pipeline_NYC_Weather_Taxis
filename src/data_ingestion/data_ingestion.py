from src.data_ingestion.interfaces.ingestion_interface import IngestionInterface
import logging 
from src.data_ingestion.bronze.implementations.api_s3_ingestion import APIIngestionErrors 
from src.data_ingestion.bronze.implementations.parquet_ingestion import ParquetIngestionErrors
from src.data_ingestion.silver.implementation.df_parquet_ingestion import DfParquetIngestionErrors
logger = logging.getLogger(__name__)
from typing import Any
class DataIngestion: 
    def __init__(self, data_ingestion:IngestionInterface) -> None: 
        self.data_ingestion = data_ingestion 
    def ingest_general_data(self, info:Any) -> str: 
        logger.info("Iniciando fluxo de ingestão dos dados...")
        try : 
            ingestion = self.data_ingestion.save(info)
            logger.info(f"Infomações de ingestão na camada {info.layer}: \nDados injetados: {ingestion.ingested_data} \nErros: {ingestion.errors}")
            return 'Ingestão dos dados no S3 finalizada!'
        except (ParquetIngestionErrors, APIIngestionErrors, DfParquetIngestionErrors) as e: 
            logger.warning(f"Erro crítico: {str(e)}")