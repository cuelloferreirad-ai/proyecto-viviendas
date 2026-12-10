"""Tasks reutilizables por Airflow y ejecutables localmente."""
from pathlib import Path
import sys
import logging
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.extract import extract
from src.transform import transform
from src.load import load
from src.visualize import create_charts
from src.train_model import train
RAW=ROOT/'data'/'viviendas_original.csv'
STAGING=ROOT/'data'/'viviendas_extraido.csv'
CLEAN=ROOT/'data'/'viviendas_limpias.csv'
def run_task(task):
    if task=='extract':
        df=extract(RAW); df.to_csv(STAGING,index=False); print(f'Extraccion: {len(df)} filas -> {STAGING.name}')
    elif task=='transform':
        import pandas as pd
        raw=pd.read_csv(STAGING); clean,report=transform(raw); clean.to_csv(CLEAN,index=False)
        print(f'Transformacion: {report}')
    elif task=='load':
        import pandas as pd
        count=load(pd.read_csv(CLEAN),ROOT/'data'/'viviendas.db'); print(f'Carga SQLite: {count} filas')
    elif task=='visualize':
        import pandas as pd
        files=create_charts(pd.read_csv(CLEAN),ROOT/'visualizations'); print(f'Graficos: {files}')
    elif task=='train':
        import pandas as pd
        metrics,selected=train(pd.read_csv(CLEAN),ROOT/'models'); print(f'Modelos: {metrics}; seleccionado={selected}')
    else: raise ValueError(f'Tarea desconocida: {task}')
if __name__=='__main__':
    logging.basicConfig(level=logging.INFO,format='%(asctime)s %(levelname)s %(message)s')
    task=sys.argv[1] if len(sys.argv)>1 else 'all'
    for step in (['extract','transform','load','visualize','train'] if task=='all' else [task]): run_task(step)
