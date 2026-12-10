"""DAG diario: extracción, limpieza y tareas de salida en paralelo."""
from datetime import datetime
import os
from pathlib import Path
from airflow import DAG
from airflow.operators.bash import BashOperator

PROJECT_ROOT=os.environ.get('VIVIENDAS_PROJECT_ROOT', str(Path(__file__).resolve().parents[2]))
BASE_ENV={'VIVIENDAS_PROJECT_ROOT':PROJECT_ROOT}
def task(task_id, step):
    return BashOperator(task_id=task_id, bash_command=f'cd "$VIVIENDAS_PROJECT_ROOT" && python -m src.airflow_tasks {step}', env=BASE_ENV)

with DAG(dag_id='etl_viviendas', start_date=datetime(2024,1,1), schedule='@daily', catchup=False, tags=['ciencia-datos']) as dag:
    extraer=task('extraer_csv','extract')
    transformar=task('limpiar_y_validar','transform')
    cargar=task('cargar_sqlite','load')
    graficos=task('graficar_datos','visualize')
    modelo=task('entrenar_modelos','train')
    extraer >> transformar
    transformar >> [cargar,graficos,modelo]
