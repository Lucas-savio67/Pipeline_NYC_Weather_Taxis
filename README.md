# Pipeline de Dados — NYC

Este é um projeto de Engenharia de Dados que desenvolve um pipeline para integrar dados de viagens de táxis amarelos de Nova York e dados climáticos.

## Fontes e fluxo de dados

1. **Viagens de táxi:** extração dos dados disponibilizados em arquivos Parquet.
2. **Dados climáticos:** extração pela API NASA POWER.
3. **Armazenamento intermediário:** os dados extraídos são armazenados no Amazon S3.
4. **Data Warehouse:** os dados são carregados no MySQL para apoiar consultas e análises.

O fluxo geral é:

**Parquet de viagens + API NASA POWER → Amazon S3 → MySQL**

## Teste rápido do pipeline

Para validar as etapas de leitura, ingestão, extração, transformação, modelagem e
gravação Gold sem acessar a API ou a AWS:

```bash
python -m pytest tests/integration_tests/test_full_pipeline_smoke.py -o log_cli=true -o log_cli_level=INFO
```

O teste usa viagens e zonas sintéticas, simula o S3 com Moto e substitui a resposta
da API por dados locais. Ele também faz parte da suíte executada no CI.