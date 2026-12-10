from pathlib import Path
import sys, logging, json
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT))
from src.extract import extract
from src.transform import transform
from src.load import load
from src.visualize import create_charts
from src.train_model import train

def main():
    logdir=ROOT/'logs'; logdir.mkdir(exist_ok=True); logging.basicConfig(filename=logdir/'pipeline.log',level=logging.INFO,format='%(asctime)s %(levelname)s %(message)s')
    try:
        raw=extract(ROOT/'data'/'viviendas_original.csv'); clean,report=transform(raw)
        clean.to_csv(ROOT/'data'/'viviendas_limpias.csv',index=False)
        total=load(clean,ROOT/'data'/'viviendas.db'); charts=create_charts(clean,ROOT/'visualizations'); metrics,chosen=train(clean,ROOT/'models')
        report.update({'registros_sqlite':total,'graficos':charts,'metricas':metrics,'modelo_seleccionado':chosen})
        (ROOT/'logs'/'resumen_ejecucion.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
        logging.info('Pipeline completado: %s',report); print(json.dumps(report,indent=2,ensure_ascii=False))
    except Exception:
        logging.exception('Fallo en pipeline'); raise
if __name__=='__main__': main()
